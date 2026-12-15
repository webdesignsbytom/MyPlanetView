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
// Run by `npm run seed:traveller` (scripts/seed-test-traveller.mjs).
import { prisma } from '../../src/prisma.js';
import { disableAuthEmails } from '../../src/auth.js';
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

/**
 * Adds Maya and fills her map, only if her address has no account. `seed` fills the map (the
 * heavy traveller's history; the tests pass their own), `onCreated({ email, password })` is
 * called once the login exists, so its password isn't lost if filling the map fails.
 * -> `{ created: false, email }` when she's there already, else
 *    `{ created: true, email, password, counts }`
 */
export async function addTestTraveller({
  account = TEST_TRAVELLER_ACCOUNT,
  seed = seedHeavyTraveller,
  hasBucket,
  onCreated = () => {},
} = {}) {
  const problem = specialAccountProblem(account);
  if (problem) throw new Error(`Maya not added: ${problem}`);
  const existing = await prisma.user.findUnique({ where: { email: account.email }, select: { id: true } });
  if (existing) return { created: false, email: account.email };
  const problems = await testTravellerProblems(hasBucket === undefined ? {} : { hasBucket });
  if (problems.length) throw new Error(`Maya not added: ${problems.join('; ')}`);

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
  return { created: true, email: account.email, password, counts };
}
