// Adds the test account Maya, the heavy traveller (traveller@gmail.com: a First Class map with
// 36 trips, hundreds of photos and everything else), to the live site, without the rest of the
// dev seed (15 Dec 2026, the user's wish). It never wipes or changes anything already there:
// if her address has an account, nothing is done. Her photos go to the private bucket from the
// repo's assets/media/ (postcardPhotos/ and landmarkPhotos/). Her password is new and random,
// printed once at the end: nothing else keeps it. Run `npm run seed:live` first, so the
// countries and landmarks are there. The user runs it, with the live env file:
//   DOTENV_CONFIG_PATH=<the live env file> npm run seed:traveller
// Env (DOTENV_CONFIG_PATH's file), then the seed's own connection (the direct URL, not
// PgBouncer, and longer transactions)
import 'dotenv/config';
import '../prisma/seed/connection.js';
import { prisma } from '../src/prisma.js';
import { addTestTraveller, TEST_TRAVELLER_ACCOUNT } from '../prisma/seed/liveTestTraveller.js';

let login = null;

try {
  console.log(`Adding Maya (${TEST_TRAVELLER_ACCOUNT.email}) and her map: a few minutes, as her photos upload`);
  const result = await addTestTraveller({
    onCreated: (made) => {
      login = made;
      console.log(`   Account made: ${made.email}. Password: ${made.password}`);
    },
  });
  if (!result.created) console.log(`   ${result.email} has an account already: left as it is`);
} catch (err) {
  console.error('Adding Maya failed:', err);
  if (login) {
    console.error(`   Her account was made, but her map isn't filled in. Delete ${login.email} on the admin users page, then run this again.`);
  }
  process.exitCode = 1;
} finally {
  await prisma.$disconnect();
  if (login) console.log(`🔑 Maya's login (nothing else keeps it): ${login.email}  ${login.password}`);
}
