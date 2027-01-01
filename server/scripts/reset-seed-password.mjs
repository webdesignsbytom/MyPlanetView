// A new password for one of the special accounts on the live site (26 Dec 2026, the user's
// wish: the password seed:live printed for Gigie wasn't kept). Only the special accounts in
// prisma/seed/data/specialAccounts.js, never anyone else's (prisma/seed/liveAccounts.js
// resetSeedPassword); every session that account had is signed out. The new password is
// printed once and kept nowhere else. The user runs it, from server/, with the live env file:
//   DOTENV_CONFIG_PATH=.env.production node scripts/reset-seed-password.mjs gigie@myplanetview.me
// Env (DOTENV_CONFIG_PATH's file), then the seed's own connection (the direct URL)
import 'dotenv/config';
import '../prisma/seed/connection.js';
import { prisma } from '../src/prisma.js';
import { resetSeedPassword } from '../prisma/seed/liveAccounts.js';

const [email] = process.argv.slice(2);

try {
  if (!email) throw new Error('give the account’s address: node scripts/reset-seed-password.mjs <address>');
  const login = await resetSeedPassword(email);
  console.log(`🔑 ${login.email}  ${login.password}`);
  console.log('   Its new password (nothing else keeps it). Every session it had is signed out.');
} catch (err) {
  console.error(`No password changed: ${err.message}`);
  process.exitCode = 1;
} finally {
  await prisma.$disconnect();
}
