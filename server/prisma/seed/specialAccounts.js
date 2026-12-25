// The special accounts (seed/data/specialAccounts.js; 3 Dec 2026, the user's wish): each a
// verified login with a new random password, its free membership (plan, for life or some
// months, extra maps) and its maps exactly as written, whatever the site's own limits. The
// passwords are printed, as nothing else keeps them.
import { prisma } from '../../src/prisma.js';
import { auth } from '../../src/auth.js';
import { createMapInDB } from '../../src/domain/maps.js';
import { ensureDefaultMap, newUniqueShareCode } from '../../src/services/travel/maps.js';
import { addMonths } from '../../src/utils/plans.js';
import { FOR_LIFE_ENDS_AT } from '../../src/utils/promoCodes.js';
import { planOf } from '../../src/utils/constants/plans.js';
import { SPECIAL_ACCOUNTS } from './data/specialAccounts.js';
import { seedPassword, specialAccountProblem, travellerFields } from './specialAccountRules.js';
import { plural } from '../../src/utils/plural.js';

const membershipWords = (m) =>
  m ? `${planOf(m.plan).name} ${m.forLife ? 'for life' : `for ${m.months} months`}, ${plural(m.extraMaps ?? 0, 'extra map')}` : 'no membership';

/** "First Class for life, 2 extra maps, 2 maps", for the seed's messages. */
export const accountWords = ({ membership, maps }) =>
  `${membershipWords(membership)}, ${maps ? plural(maps.length, 'map') : 'a new map to set up'}`;

/**
 * The main map, set up as the first map written. The sign-up hook makes it, but a failure there
 * never stops a sign-up (15 Dec 2026: on the live database the hook's connection timed out, and
 * Maya was left with no map), so it's made here when it isn't there.
 */
async function setUpMainMap(user, mapSetup) {
  const { id } = await ensureDefaultMap(user);
  const map = await prisma.travelMap.findUniqueOrThrow({
    where: { id },
    select: { id: true, travellers: { select: { id: true }, orderBy: { position: 'asc' } } },
  });
  await prisma.travelMap.update({ where: { id: map.id }, data: { name: mapSetup.name, groupType: mapSetup.groupType } });
  const [me, ...others] = mapSetup.travellers.map(travellerFields);
  await prisma.traveller.update({ where: { id: map.travellers[0].id }, data: me });
  for (const [index, traveller] of others.entries()) {
    await prisma.traveller.create({ data: { mapId: map.id, position: index + 1, ...traveller } });
  }
}

/**
 * Makes one account as written (checked first by `specialAccountProblem`), with the password
 * given: a verified login with its `role` (a user unless written), its membership and its maps.
 * The owner's account (owner.js) is made this way too, with its own password.
 */
export async function createSpecialAccount(account, password) {
  const { email, name, role, membership, maps } = account;
  try {
    await auth.api.signUpEmail({ body: { email, password, name } });
  } catch (err) {
    throw new Error(`Sign-up failed for ${email}: ${err.message}`);
  }
  const user = await prisma.user.update({
    where: { email },
    data: { emailVerified: true, ...(role ? { role } : {}) },
    select: { id: true },
  });

  if (membership) {
    const now = new Date();
    await prisma.planGrant.create({
      data: {
        userId: user.id,
        plan: membership.plan,
        startsAt: now,
        endsAt: membership.forLife ? FOR_LIFE_ENDS_AT : addMonths(now, membership.months),
        extraMaps: membership.extraMaps ?? 0,
        reason: membership.reason ?? null,
      },
    });
  }

  // No maps written: just the account, its main map as a new sign-up's, left for them to set up
  if (!maps) {
    await ensureDefaultMap({ id: user.id, name });
    return;
  }
  const [main, ...more] = maps;
  await setUpMainMap({ id: user.id, name }, main);
  // One after another, so they keep the order written (map slots go oldest first)
  for (const mapSetup of more) {
    const [me, ...others] = mapSetup.travellers.map(travellerFields);
    await createMapInDB({
      ownerId: user.id,
      name: mapSetup.name,
      groupType: mapSetup.groupType,
      shareCode: await newUniqueShareCode(),
      travellers: [{ ...me, userId: user.id }, ...others],
    });
  }
}

async function seedAccount(account) {
  const password = seedPassword();
  await createSpecialAccount(account, password);
  console.log(`✅ Seeded ${account.email}: ${accountWords(account)}. Password: ${password}`);
  return { email: account.email, password };
}

/**
 * Seeds each account (all checked first, so a mistake in one seeds none).
 * -> `[{ email, password }]`, for the seed to print again at its end
 */
export async function seedSpecialAccounts(accounts = SPECIAL_ACCOUNTS) {
  for (const account of accounts) {
    const problem = specialAccountProblem(account);
    if (problem) throw new Error(`Special account not seeded: ${problem}`);
  }
  const logins = [];
  for (const account of accounts) logins.push(await seedAccount(account));
  return logins;
}

/** The logins, printed at the end of the seed so they aren't lost in its output. */
export function printSpecialLogins(logins) {
  if (!logins?.length) return;
  console.log('🔑 Special accounts (a new password every seed):');
  for (const { email, password } of logins) console.log(`   ${email}  ${password}`);
}
