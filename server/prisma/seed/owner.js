// The site owner's own account (17 Nov 2026, the user's wish; 3 Dec 2026: the developer role,
// the site's highest): First Class free for life on every map, its address already verified.
// Just the account (25 Dec 2026, the user's wish): no maps written, so its main map is a new
// sign-up's, left to set up. Made as the
// special accounts are (specialAccounts.js), but its password is never in the repo or printed:
// it comes from SEED_OWNER_PASSWORD in the env file the seed runs with, and without one this
// step is skipped with a message.
import { accountWords, createSpecialAccount } from './specialAccounts.js';
import { specialAccountProblem } from './specialAccountRules.js';

export const OWNER_ACCOUNT = {
  email: 'xtombrock1989@gmail.com',
  name: 'Tom',
  role: 'DEVELOPER',
  membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0, reason: 'Owner account, free for life' },
};

// better-auth's own minimum; the site's rule (utils/passwordRules.js) only applies over HTTP
export const MIN_PASSWORD = 8;

/** Whether SEED_OWNER_PASSWORD (or `password`) can be the owner's password. */
export const usableOwnerPassword = (password) => typeof password === 'string' && password.length >= MIN_PASSWORD;

export async function seedOwnerAccount() {
  const password = process.env.SEED_OWNER_PASSWORD;
  if (!usableOwnerPassword(password)) {
    console.log(`⏭️  Owner account skipped: set SEED_OWNER_PASSWORD (${MIN_PASSWORD}+ characters) to seed ${OWNER_ACCOUNT.email}`);
    return;
  }
  const problem = specialAccountProblem(OWNER_ACCOUNT);
  if (problem) throw new Error(`Owner account not seeded: ${problem}`);
  await createSpecialAccount(OWNER_ACCOUNT, password);
  console.log(`✅ Seeded owner account: ${OWNER_ACCOUNT.email} (developer; ${accountWords(OWNER_ACCOUNT)})`);
}
