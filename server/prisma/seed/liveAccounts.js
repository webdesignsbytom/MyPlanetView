// The owner's account and the special accounts (owner.js, data/specialAccounts.js) added to a
// database that already has people on it, the live site's (4 Dec 2026, the user's wish: their
// own accounts without the dev seed's demo data). Unlike the seed it never wipes anything and
// never changes an account that's already there (its password, membership and maps stay as
// they are): an address with an account is skipped. Run by `npm run seed:live`
// (scripts/seed-live.mjs). No email goes out: the sign-ups' verification emails are off.
import { prisma } from '../../src/prisma.js';
import { disableAuthEmails } from '../../src/auth.js';
import { OWNER_ACCOUNT, usableOwnerPassword } from './owner.js';
import { createSpecialAccount } from './specialAccounts.js';
import { SPECIAL_ACCOUNTS } from './data/specialAccounts.js';
import { seedPassword, specialAccountProblem } from './specialAccountRules.js';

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
