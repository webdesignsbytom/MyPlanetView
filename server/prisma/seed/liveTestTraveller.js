// The heavy traveller, Maya (seed/heavyTraveller.js), added to the live site (15 Dec 2026, the
// user's wish: "i need the new test seeded member maya on there, but i dont want to effect any
// of the current live accounts"). As the live site's own accounts are (liveAccounts.js): never
// wiping anything, never touching another account, and only while her address has no account
// (one already there is left exactly as it is). Unlike the dev seed's Maya:
// - a new random password, printed, instead of 12345678 (her address is a real Gmail address,
//   so a password anyone could guess would hand a First Class account to anyone);
// - First Class for life as a membership (a PlanGrant), never a made-up Stripe subscription,
//   which would count as a paying member and confuse billing;
// - her "On this day" and "Welcome home" emails off: that address isn't ours to email.
// Everything is checked first (the landmarks her history names, somewhere to put her photos),
// so a database or settings that can't take her get no account at all.
// Run by `npm run seed:traveller` (scripts/seed-test-traveller.mjs). With `--again` (`again`),
// an earlier run's Maya is removed first and made afresh (15 Dec 2026: on the live database a
// run stopped with her account made and no map, and the user has no admin login to delete it):
// only an account carrying this script's own membership for her, so never anyone else's, and
// only once everything else checks out. She goes as the admin's delete takes an account: her
// maps with their photos' files, then the account.
import { prisma } from '../../src/prisma.js';
import { deleteUserMedia, disableAuthEmails } from '../../src/auth.js';
import { deleteUserById } from '../../src/domain/users.js';
import { createSpecialAccount } from './specialAccounts.js';
import { seedPassword, specialAccountProblem } from './specialAccountRules.js';
import { heavyLandmarkSlugs, seedHeavyTraveller } from './heavyTraveller.js';
import { HEAVY_TRAVELLER } from './data/heavyTraveller.js';
import { seedAccounts } from './users.js';

const { name, lastName, birthDate } = HEAVY_TRAVELLER.traveller;

/** Maya as the live site gets her: the dev seed's account, its plan as a membership. */
export const TEST_TRAVELLER_ACCOUNT = {
  email: HEAVY_TRAVELLER.email,
  name: seedAccounts.find((a) => a.email === HEAVY_TRAVELLER.email)?.name ?? `${name} ${lastName}`,
  membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0, reason: 'Test account: Maya, the heavy traveller' },
  maps: [{ name: HEAVY_TRAVELLER.mapName, groupType: 'SOLO', travellers: [{ name, lastName, birthDate }] }],
};

/**
 * What stops Maya being added here, in words, or [] when nothing does: the landmarks her
 * history names that the database has no row for (run `npm run seed:live` or
 * `npm run db:reference` first), and no private bucket for her photos.
 */
export async function testTravellerProblems({ hasBucket = Boolean(process.env.STORAGE_PRIVATE_BUCKET) } = {}) {
  const problems = [];
  const slugs = [...heavyLandmarkSlugs()];
  const found = await prisma.landmark.findMany({ where: { slug: { in: slugs } }, select: { slug: true } });
  const have = new Set(found.map((row) => row.slug));
  const missing = slugs.filter((slug) => !have.has(slug));
  if (missing.length) {
    problems.push(`${missing.length} of the landmarks her trips name aren't in the database (${missing.slice(0, 5).join(', ')}${missing.length > 5 ? ', …' : ''}): run npm run seed:live or npm run db:reference first`);
  }
  if (!hasBucket) problems.push('STORAGE_PRIVATE_BUCKET isn’t set, so there is nowhere to put her photos');
  return problems;
}

/** Whether an account is one this script made for Maya: it carries her membership. */
async function madeForMaya(userId, account) {
  const grant = await prisma.planGrant.findFirst({
    where: { userId, plan: account.membership.plan, reason: account.membership.reason },
    select: { id: true },
  });
  return Boolean(grant);
}

/** An earlier run's Maya, gone as the admin's delete takes an account (controllers/users.js). */
async function removeEarlierMaya(userId) {
  const user = await prisma.user.findUniqueOrThrow({ where: { id: userId } });
  await deleteUserMedia(user);
  await deleteUserById(user.id);
}

/**
 * Takes Maya off (26 Dec 2026, the user's wish: "get rid of her from the live site", "and any
 * images attached to the account"; Hannah, the showcase, is the live site's test account now):
 * only an account this script made for her, as the admin's delete takes one, her maps going
 * with every photo's files. `npm run seed:traveller -- --remove`.
 * -> `{ removed: false, email, reason }` ('none': no account there; 'not ours': one this script
 *    didn't make, left as it is), else `{ removed: true, email, maps, photos }`
 */
export async function removeTestTraveller({ account = TEST_TRAVELLER_ACCOUNT } = {}) {
  const user = await prisma.user.findUnique({ where: { email: account.email }, select: { id: true } });
  if (!user) return { removed: false, email: account.email, reason: 'none' };
  if (!(await madeForMaya(user.id, account))) return { removed: false, email: account.email, reason: 'not ours' };
  const maps = await prisma.travelMap.findMany({ where: { ownerId: user.id }, select: { id: true } });
  const photos = maps.length ? await prisma.photo.count({ where: { mapId: { in: maps.map((m) => m.id) } } }) : 0;
  await removeEarlierMaya(user.id);
  return { removed: true, email: account.email, maps: maps.length, photos };
}

/**
 * Adds Maya and fills her map, only if her address has no account, or with `again` when the
 * account there is an earlier run's Maya (removed first). `seed` fills the map (the heavy
 * traveller's history; the tests pass their own), `onCreated({ email, password })` is called
 * once the login exists, so its password isn't lost if filling the map fails.
 * -> `{ created: false, email }` when she's there already and `again` isn't asked, else
 *    `{ created: true, email, password, counts }`, with `replaced: true` when an earlier one went
 */
export async function addTestTraveller({
  account = TEST_TRAVELLER_ACCOUNT,
  seed = seedHeavyTraveller,
  hasBucket,
  again = false,
  onCreated = () => {},
} = {}) {
  const problem = specialAccountProblem(account);
  if (problem) throw new Error(`Maya not added: ${problem}`);
  const existing = await prisma.user.findUnique({ where: { email: account.email }, select: { id: true } });
  if (existing && !again) return { created: false, email: account.email };
  if (existing && !(await madeForMaya(existing.id, account))) {
    throw new Error(`Maya not added: ${account.email} has an account this script didn't make, so it's left as it is`);
  }
  const problems = await testTravellerProblems(hasBucket === undefined ? {} : { hasBucket });
  if (problems.length) throw new Error(`Maya not added: ${problems.join('; ')}`);
  if (existing) await removeEarlierMaya(existing.id);

  disableAuthEmails();
  const password = seedPassword();
  await createSpecialAccount(account, password);
  onCreated({ email: account.email, password });
  const user = await prisma.user.findUniqueOrThrow({ where: { email: account.email }, select: { id: true } });
  await prisma.profile.upsert({
    where: { userId: user.id },
    create: { userId: user.id, onThisDayEmails: false, tripShareEmails: false },
    update: { onThisDayEmails: false, tripShareEmails: false },
  });

  const counts = await seed({ email: account.email });
  return { created: true, email: account.email, password, counts, ...(existing ? { replaced: true } : {}) };
}
