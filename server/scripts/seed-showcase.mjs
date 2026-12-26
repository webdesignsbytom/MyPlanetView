// Adds the showcase account (prisma/seed/showcase.js; 20 Dec 2026, the user's wish): Hannah
// Taylor, hannah@example.com, a First Class member with three well-used maps, and five
// friends, for photos of every page. It refuses a database marked IS_PRODUCTION_DATABASE=true
// unless given `-- --live` (26 Dec 2026: Hannah's main map is the live site's demo map), and
// then its accounts get a new random password, printed once, as the live site's other accounts
// do. It never wipes anything, and while Hannah's address has an account it does nothing.
// Every password is 12345678 otherwise. The user runs it, after the seed:
//   npm run seed:showcase
// with the showcase's photos folder if it isn't in Design Files beside the projects:
//   npm run seed:showcase -- --photos "<showcase-photos folder>"
// and, to make it afresh (after adding the passport photos, say), with `-- --again`. On the live
// site, from server/ with the live settings and the password:
//   DOTENV_CONFIG_PATH=<live settings> npm run seed:showcase -- --live
// It prints the demo map's share link at the end.
// Env, then the seed's own connection (the direct URL, not PgBouncer, and longer transactions)
import 'dotenv/config';
import '../prisma/seed/connection.js';
import { prisma } from '../src/prisma.js';
import { DEFAULT_SHOWCASE_PHOTOS, seedShowcase } from '../prisma/seed/showcase.js';

const args = process.argv.slice(2);
const again = args.includes('--again');
const live = args.includes('--live');
const at = args.indexOf('--photos');
const photosFolder = at >= 0 && args[at + 1] ? args[at + 1] : DEFAULT_SHOWCASE_PHOTOS;

try {
  console.log(`Making the showcase (photos of people from ${photosFolder}): a few minutes, as the photos upload`);
  const result = await seedShowcase({ photosFolder, again, live });
  if (!result.created) {
    console.log(`   ${result.email} has an account already: left as it is. npm run seed:showcase -- ${live ? '--live ' : ''}--again makes the showcase afresh.`);
  } else {
    if (result.replaced) console.log('   The earlier showcase was removed first, with its maps and photos.');
    console.log(live ? `🔑 Hannah's login (nothing else keeps it; her friends' is the same): ${result.email}  ${result.password}` : `🔑 Sign in as ${result.email}, password 12345678`);
  }
} catch (err) {
  console.error('Making the showcase failed:', err);
  console.error(`   Once the problem is fixed, npm run seed:showcase -- ${live ? '--live ' : ''}--again removes what was made and starts afresh.`);
  process.exitCode = 1;
} finally {
  await prisma.$disconnect();
}
