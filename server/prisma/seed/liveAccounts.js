// The owner's account and the special accounts (owner.js, data/specialAccounts.js) added to a
// database that already has people on it, the live site's (4 Dec 2026, the user's wish: their
// own accounts without the dev seed's demo data). Unlike the seed it never wipes anything and
// never changes an account that's already there (its password, membership and maps stay as
// they are): an address with an account is skipped. Run by `npm run seed:live`
// (scripts/seed-live.mjs). No email goes out: the sign-ups' verification emails are off.
import { prisma } from '../../src/prisma.js';
import { auth, disableAuthEmails } from '../../src/auth.js';
import { LIVE_MAP } from '../../src/domain/maps.js';
import { FOR_LIFE_ENDS_AT } from '../../src/utils/promoCodes.js';
import { OWNER_ACCOUNT, usableOwnerPassword } from './owner.js';
import { createSpecialAccount } from './specialAccounts.js';
import { SPECIAL_ACCOUNTS } from './data/specialAccounts.js';
import { seedPassword, specialAccountProblem } from './specialAccountRules.js';
import { tidyEmail } from '../../src/utils/email.js';

const hasAccount = async (email) => Boolean(await prisma.user.findUnique({ where: { email }, select: { id: true } }));

/**
 * Adds each account that has no login yet. The owner's needs `ownerPassword`
 * (SEED_OWNER_PASSWORD): without one it's skipped, unless it's there already. Every account is
 * checked first, so one written wrong adds none. `onCreated({ email, password })` is called as
 * each is made, so a password isn't lost if a later one fails.
 * -> `{ created: [{ email, password }], existing: [email], ownerSkipped }`, `password` null for
 *    the owner's (never printed)
 */
export async function addMissingAccounts({
  owner = OWNER_ACCOUNT,
  ownerPassword = process.env.SEED_OWNER_PASSWORD,
  accounts = SPECIAL_ACCOUNTS,
  onCreated = () => {},
} = {}) {
  for (const account of [owner, ...accounts]) {
    const problem = specialAccountProblem(account);
    if (problem) throw new Error(`No accounts added: ${problem}`);
  }
  disableAuthEmails();

  const created = [];
  const existing = [];
  let ownerSkipped = false;
  const made = (login) => {
    created.push(login);
    onCreated(login);
  };

  if (await hasAccount(owner.email)) existing.push(owner.email);
  else if (!usableOwnerPassword(ownerPassword)) ownerSkipped = true;
  else {
    await createSpecialAccount(owner, ownerPassword);
    made({ email: owner.email, password: null });
  }

  for (const account of accounts) {
    if (await hasAccount(account.email)) {
      existing.push(account.email);
      continue;
    }
    const password = seedPassword();
    await createSpecialAccount(account, password);
    made({ email: account.email, password });
  }
  return { created, existing, ownerSkipped };
}

/**
 * Brings the for-life memberships the seed gave on the owner's and the special accounts'
 * addresses down to the extra maps the seed gives now (26 Dec 2026, the user's wish: since all
 * 3 free maps are on the plan, the 2 extra maps that once put the other two on it would make
 * room for 5). Only a seed's grant: for life, on the account's plan, no admin as its giver, not
 * a gift's or a friend's reward. Only ever lowers. Changes nothing unless `apply`.
 * -> `[{ email, plan, from, to, ownedMaps }]`, each grant over the seed's number
 */
export async function trimSeededExtraMaps({ owner = OWNER_ACCOUNT, accounts = SPECIAL_ACCOUNTS, apply = false } = {}) {
  const seeded = new Map([owner, ...accounts].filter((a) => a.membership?.forLife).map((a) => [a.email, a]));
  const users = await prisma.user.findMany({ where: { email: { in: [...seeded.keys()] } }, select: { id: true, email: true } });
  const ids = users.map((u) => u.id);
  const [grants, maps] = await Promise.all([
    prisma.planGrant.findMany({
      where: { userId: { in: ids }, endsAt: FOR_LIFE_ENDS_AT, grantedById: null, gift: { is: null }, referralReward: { is: null } },
      select: { id: true, userId: true, plan: true, extraMaps: true },
      orderBy: { createdAt: 'asc' },
    }),
    prisma.travelMap.groupBy({ by: ['ownerId'], where: { ownerId: { in: ids }, ...LIVE_MAP }, _count: { _all: true } }),
  ]);
  const emailOf = new Map(users.map((u) => [u.id, u.email]));
  const mapsOf = new Map(maps.map((row) => [row.ownerId, row._count._all]));
  const over = grants.flatMap((grant) => {
    const email = emailOf.get(grant.userId);
    const { membership } = seeded.get(email);
    const to = membership.extraMaps ?? 0;
    if (grant.plan !== membership.plan || grant.extraMaps <= to) return [];
    return [{ id: grant.id, email, plan: grant.plan, from: grant.extraMaps, to, ownedMaps: mapsOf.get(grant.userId) ?? 0 }];
  });
  if (apply) {
    await prisma.$transaction(over.map(({ id, to }) => prisma.planGrant.updateMany({ where: { id, extraMaps: { gt: to } }, data: { extraMaps: to } })));
  }
  return over.map(({ id: _id, ...grant }) => grant);
}

/**
 * A new password for one of the special accounts already there (26 Dec 2026, the user's wish:
 * the one seed:live printed for Gigie wasn't kept). Only an address in `accounts`, so no one
 * else's can be changed this way. Saved as better-auth's own reset saves it, every session
 * signed out. -> `{ email, password }`, the password shown once and kept nowhere
 */
export async function resetSeedPassword(rawEmail, { accounts = SPECIAL_ACCOUNTS, password = seedPassword() } = {}) {
  const email = tidyEmail(rawEmail);
  if (!accounts.some((a) => a.email.toLowerCase() === email)) throw new Error(`${email || 'No address'} isn’t one of the special accounts (prisma/seed/data/specialAccounts.js)`);
  const user = await prisma.user.findUnique({ where: { email }, select: { id: true } });
  if (!user) throw new Error(`${email} has no account yet: npm run seed:live adds it`);
  const ctx = await auth.$context;
  if (!(await ctx.internalAdapter.findCredentialAccount(user.id))) throw new Error(`${email} has no password login`);
  await ctx.internalAdapter.updatePassword(user.id, await ctx.password.hash(password));
  await ctx.internalAdapter.deleteUserSessions(user.id);
  return { email, password };
}
