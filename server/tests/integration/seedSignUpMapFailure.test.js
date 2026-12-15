// When the sign-up's own map step fails (15 Dec 2026, on the live database: its connection timed
// out, and a sign-up carries on without the map, auth.js), the seed's accounts still come out
// whole: createSpecialAccount makes the main map itself (specialAccounts.js setUpMainMap), so
// Maya, the owner's account and the special accounts are never left with no map.
import { afterAll, describe, expect, it, vi } from 'vitest';
import { cleanUp, prisma, testEmail, trackUser } from './helpers.js';
import { addTestTraveller, TEST_TRAVELLER_ACCOUNT } from '../../prisma/seed/liveTestTraveller.js';
import { createSpecialAccount } from '../../prisma/seed/specialAccounts.js';

// The sign-up hook's map maker, made to fail as many times as asked
const hook = vi.hoisted(() => ({ fails: 0 }));
vi.mock('../../src/services/travel/maps.js', async (importOriginal) => {
  const real = await importOriginal();
  return {
    ...real,
    ensureDefaultMap: async (user) => {
      if (hook.fails > 0) {
        hook.fails -= 1;
        throw new Error('timeout exceeded when trying to connect');
      }
      return real.ensureDefaultMap(user);
    },
  };
});

afterAll(cleanUp);

const mapsOf = async (email) => {
  const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
  trackUser(user.id);
  const maps = await prisma.travelMap.findMany({
    where: { ownerId: user.id },
    orderBy: { createdAt: 'asc' },
    include: { travellers: { orderBy: { position: 'asc' } } },
  });
  return maps.map((m) => [m.name, m.groupType, m.isDefault, m.travellers.map((t) => [t.name, t.userId === user.id])]);
};

describe('when the sign-up couldn’t make the first map', () => {
  it('Maya still gets her one map, set up, and her history is filled in', async () => {
    const email = testEmail('MayaNoSignUpMap');
    const seeded = [];
    hook.fails = 1;
    const result = await addTestTraveller({
      account: { ...TEST_TRAVELLER_ACCOUNT, email },
      seed: async ({ email: to }) => {
        seeded.push(to);
        return {};
      },
      hasBucket: true,
    });

    expect(hook.fails).toBe(0); // the sign-up's try failed
    expect(result).toMatchObject({ created: true, email });
    expect(seeded).toEqual([email]);
    expect(await mapsOf(email)).toEqual([["Maya's world", 'SOLO', true, [['Maya', true]]]]);
  });

  it('a special account with several maps still gets them all, the main one first', async () => {
    const email = testEmail('SpecialNoSignUpMap');
    hook.fails = 1;
    await createSpecialAccount(
      {
        email,
        name: 'Sam',
        membership: { plan: 'PREMIUM', forLife: true, extraMaps: 1 },
        maps: [
          { name: 'Sam’s travels', groupType: 'SOLO', travellers: ['Sam'] },
          { name: 'Sam and Alex', groupType: 'COUPLE', travellers: ['Sam', 'Alex'] },
        ],
      },
      'Seeded-pass-1'
    );

    expect(hook.fails).toBe(0);
    expect(await mapsOf(email)).toEqual([
      ['Sam’s travels', 'SOLO', true, [['Sam', true]]],
      ['Sam and Alex', 'COUPLE', false, [['Sam', true], ['Alex', false]]],
    ]);
  });
});
