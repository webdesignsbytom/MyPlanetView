// Fills the live site without the dev seed's demo data (4 Dec 2026, the user's wish). Safe on
// a database with real people on it, production too: it never wipes or deletes anything (but the
// owner's own account with `--reset-owner`, below). In order:
//   1. countries and landmarks, created or updated (as `npm run db:reference`);
//   2. the owner's account and the special accounts (prisma/seed/owner.js,
//      data/specialAccounts.js), each only if its address has no account yet: one already
//      there keeps its password, membership and maps. The owner's needs SEED_OWNER_PASSWORD;
//      each new special account's password is printed, as nothing else keeps it (as it's made
//      and again at the end, whatever fails after it);
//   3. the site's images in assets/media/ (posters, landmark, festival, One Shots' and postcard
//      photos) sent to the public bucket, only what it lacks (as `npm run media:upload`).
// With `-- --reset-owner` (2 Jan 2027, the user's wish: "a full reset... nothing done on the
// site"), step 2 first wipes the owner's account and makes it again, as new: every map it owns
// deleted for good, then the account itself, as the site deletes one (sessions, two-step sign-in,
// settings, everything of its own), then made again as the seed makes it (its role, verified,
// First Class for life, one new solo map), signing in with SEED_OWNER_PASSWORD, which it needs:
// without it nothing is changed (resetOwnerAccount, prisma/seed/liveAccounts.js). Only ever on
// that flag.
// The user runs it, with the live env file:
//   DOTENV_CONFIG_PATH=<the live env file> npm run seed:live
// Env (DOTENV_CONFIG_PATH's file), then the seed's own connection (the direct URL, not
// PgBouncer, and longer transactions)
import 'dotenv/config';
import '../prisma/seed/connection.js';
import { prisma } from '../src/prisma.js';
import { upsertCountries, upsertLandmarks } from '../prisma/seed/reference.js';
import { addMissingAccounts, resetOwnerAccount } from '../prisma/seed/liveAccounts.js';
import { OWNER_ACCOUNT } from '../prisma/seed/owner.js';
import { uploadPublicMedia } from './upload-public-media.mjs';

const RESET_OWNER = process.argv.includes('--reset-owner');

// The new special accounts' logins, `{ email, password }`
const logins = [];

function printLogins() {
  if (!logins.length) return;
  console.log('🔑 The new accounts’ passwords (nothing else keeps them):');
  for (const { email, password } of logins) console.log(`   ${email}  ${password}`);
}

async function main() {
  console.log('1. Countries and landmarks');
  console.log(`   Countries: ${await upsertCountries()} created or updated`);
  console.log(`   Landmarks: ${await upsertLandmarks()} created or updated`);

  console.log('2. Your accounts');
  // The reset first: an owner with no account is then added below, as new
  if (RESET_OWNER) {
    const reset = await resetOwnerAccount();
    if (!reset) console.log(`   ${OWNER_ACCOUNT.email} has no account: nothing to reset`);
    else {
      console.log(`   ${reset.email} wiped and made again, as new: ${reset.mapsDeleted} map(s) deleted for good, taken off ${reset.sharesLeft} shared map(s) and trip(s)${reset.photosLeft ? `, its ${reset.photosLeft} photo(s) on other people's maps left there as theirs` : ''}.`);
      console.log('   It has its role, a verified email, First Class for life and one new map, and signs in with SEED_OWNER_PASSWORD. Signed out everywhere; two-step sign-in is off until you set it up again.');
    }
  }
  const { existing, ownerSkipped } = await addMissingAccounts({
    onCreated: (login) => {
      console.log(`   Added ${login.email}${login.password ? `. Password: ${login.password}` : ''}`);
      if (login.password) logins.push(login);
    },
  });
  for (const email of existing) {
    if (!(RESET_OWNER && email === OWNER_ACCOUNT.email)) console.log(`   ${email} has an account already: left as it is`);
  }
  if (ownerSkipped) console.log(`   ${OWNER_ACCOUNT.email} skipped: set SEED_OWNER_PASSWORD (8+ characters) to add it`);

  console.log('3. The site’s images');
  const { failed } = await uploadPublicMedia();
  if (failed) process.exitCode = 1;
}

try {
  await main();
} catch (err) {
  console.error('Seeding the live site failed:', err);
  process.exitCode = 1;
} finally {
  await prisma.$disconnect();
  printLogins();
}
