// Adds the test account Maya, the heavy traveller (traveller@gmail.com: a First Class map with
// 36 trips, hundreds of photos and everything else), to the live site, without the rest of the
// dev seed (15 Dec 2026, the user's wish). It never wipes or changes anything already there:
// if her address has an account, nothing is done. Her photos go to the private bucket from the
// repo's assets/media/ (postcardPhotos/ and landmarkPhotos/). Her password is new and random,
// printed once at the end: nothing else keeps it. Run `npm run seed:live` first, so the
// countries and landmarks are there. The user runs it, with the live env file:
//   DOTENV_CONFIG_PATH=<the live env file> npm run seed:traveller
// and, if a run stopped part way with her account made, again with `-- --again`. With
// `-- --remove` she's taken off instead (26 Dec 2026), her maps and photos' files with her.
// Env (DOTENV_CONFIG_PATH's file), then the seed's own connection (the direct URL, not
// PgBouncer, and longer transactions)
import 'dotenv/config';
import '../prisma/seed/connection.js';
import { prisma } from '../src/prisma.js';
import { addTestTraveller, removeTestTraveller, TEST_TRAVELLER_ACCOUNT } from '../prisma/seed/liveTestTraveller.js';

// `npm run seed:traveller -- --again`: an earlier run's Maya (one that stopped part way) is
// removed and made afresh; never an account this script didn't make
const again = process.argv.includes('--again');
const remove = process.argv.includes('--remove');
let login = null;

if (remove) {
  try {
    const result = await removeTestTraveller();
    if (result.removed) console.log(`✅ Maya (${result.email}) removed: ${result.maps} map${result.maps === 1 ? '' : 's'} and ${result.photos} photos, their files gone from the bucket`);
    else if (result.reason === 'none') console.log(`   ${result.email} has no account here: nothing to remove.`);
    else console.log(`   ${result.email} has an account this script didn't make: left as it is.`);
  } catch (err) {
    console.error('Removing Maya failed:', err);
    process.exitCode = 1;
  } finally {
    await prisma.$disconnect();
  }
  process.exit();
}

try {
  console.log(`Adding Maya (${TEST_TRAVELLER_ACCOUNT.email}) and her map: a few minutes, as her photos upload`);
  const result = await addTestTraveller({
    again,
    onCreated: (made) => {
      login = made;
      console.log(`   Account made: ${made.email}. Password: ${made.password}`);
    },
  });
  if (!result.created) {
    console.log(`   ${result.email} has an account already: left as it is. If it's Maya from a run that stopped part way, npm run seed:traveller -- --again makes her afresh.`);
  }
  if (result.replaced) console.log('   The earlier run’s Maya was removed first, with her map and photos.');
} catch (err) {
  console.error('Adding Maya failed:', err);
  console.error(
    `   If her account was made before it stopped, run npm run seed:traveller -- --again: it removes that Maya and makes her afresh.`
  );
  process.exitCode = 1;
} finally {
  await prisma.$disconnect();
  if (login) console.log(`🔑 Maya's login (nothing else keeps it): ${login.email}  ${login.password}`);
}
