// The owner's account and the special accounts (owner.js, data/specialAccounts.js) added to a
// database that already has people on it, the live site's (4 Dec 2026, the user's wish: their
// own accounts without the dev seed's demo data). Unlike the seed it never wipes anything and
// never changes an account that's already there (its password, membership and maps stay as
// they are): an address with an account is skipped. Run by `npm run seed:live`
// (scripts/seed-live.mjs). No email goes out: the sign-ups' verification emails are off.
import { Prisma } from '@prisma/client';
import { prisma } from '../../src/prisma.js';
import { auth, disableAuthEmails } from '../../src/auth.js';
import { LIVE_MAP } from '../../src/domain/maps.js';
import { deleteMapWithFiles, ensureDefaultMap } from '../../src/services/travel/maps.js';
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
 * The owner's account set back to a new one's (2 Jan 2027, the user's wish: the live site's
 * still had the two maps the seed wrote before 25 Dec, "Tom & Gigie's travels" and "Tom's
 * travels"). Only with `npm run seed:live -- --reset-owner`, as it wipes what's on the account:
 * every map it owns goes for good, the bin's too, with their photos' files and videos
 * (deleteMapWithFiles), and it leaves every map and trip shared with it. Then it's as `owner`
 * writes it (its role, verified, active, its for-life plan) with one new solo map, as a
 * sign-up's, and no saved map settings, so the map opens with the defaults and greets it as a
 * new account (the same day, the user's report: the welcome it had seen kept it from showing,
 * and "Where have you been?" came instead). Its password, sessions and two-step sign-in stay as
 * they are.
 * -> `{ email, mapsDeleted, sharesLeft }`, or null when the address has no account
 */
export async function resetOwnerAccount({ owner = OWNER_ACCOUNT } = {}) {
  const problem = specialAccountProblem(owner);
  if (problem) throw new Error(`Owner account not reset: ${problem}`);
  const user = await prisma.user.findUnique({ where: { email: owner.email }, select: { id: true, name: true } });
  if (!user) return null;

  // Every map it owns, the bin's included (no LIVE_MAP): they all go for good
  const maps = await prisma.travelMap.findMany({ where: { ownerId: user.id }, select: { id: true } });
  for (const { id } of maps) await deleteMapWithFiles(id);
  const [tripShares, mapShares] = await prisma.$transaction([
    prisma.tripMember.deleteMany({ where: { userId: user.id } }),
    prisma.mapMember.deleteMany({ where: { userId: user.id } }),
  ]);

  await prisma.user.update({
    where: { id: user.id },
    data: { emailVerified: true, isActive: true, ...(owner.role ? { role: owner.role } : {}) },
  });
  await prisma.profile.updateMany({ where: { userId: user.id }, data: { mapSettings: Prisma.DbNull } });
  const { membership } = owner;
  if (membership?.forLife) {
    const kept = await prisma.planGrant.findFirst({
      where: { userId: user.id, plan: membership.plan, endsAt: FOR_LIFE_ENDS_AT },
      select: { id: true },
    });
    if (!kept) {
      await prisma.planGrant.create({
        data: {
          userId: user.id,
          plan: membership.plan,
          startsAt: new Date(),
          endsAt: FOR_LIFE_ENDS_AT,
          extraMaps: membership.extraMaps ?? 0,
          reason: membership.reason ?? null,
        },
      });
    }
  }
  await ensureDefaultMap({ id: user.id, name: user.name || owner.name });
  return { email: owner.email, mapsDeleted: maps.length, sharesLeft: mapShares.count + tripShares.count };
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
