// Handing a map over and the main map (docs/API.md "Transferring a map", "Map limits"): the grace
// a map gets on arrival, the main map never in grace, and a main map handed over replaced by one
// of the owner's other maps (2 Jan 2027, the browser test run's findings 41 and 42).
import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../src/domain/billing.js', async (importOriginal) => ({
  ...(await importOriginal()),
  findPlanInputsForMap: vi.fn(),
  findPlanInputsForUser: vi.fn(),
}));
vi.mock('../src/domain/maps.js', async (importOriginal) => ({
  ...(await importOriginal()),
  createMapInDB: vi.fn(async (data) => ({ id: 'made', ...data })),
  findDefaultMap: vi.fn(async () => null),
  isShareCodeTaken: vi.fn(async () => false),
  promoteDefaultMapInDB: vi.fn(async () => null),
  transferMapInDB: vi.fn(),
}));

const { findPlanInputsForMap, findPlanInputsForUser } = await import('../src/domain/billing.js');
const { createMapInDB, findDefaultMap, promoteDefaultMapInDB, transferMapInDB } = await import('../src/domain/maps.js');
const { graceForNewOwner, loadMapPlan } = await import('../src/services/travel/plans.js');
const { DEFAULT_MAP_NAME, ensureDefaultMap, transferMap } = await import('../src/services/travel/maps.js');

const NOW = new Date('2027-01-01T12:00:00.000Z');
const days = (n) => new Date(NOW.getTime() + n * 24 * 60 * 60 * 1000);
const map = (id, createdAt, extra = {}) => ({ id, isDefault: false, createdAt: new Date(createdAt), graceUntil: null, upgradedAt: null, ...extra });
const inputsWith = (maps) => ({ subscription: null, grants: [], maps });
const home = map('home', '2026-01-01', { isDefault: true });
const full = inputsWith([home, map('a', '2026-02-01'), map('b', '2026-03-01')]);
const roomy = inputsWith([map('work', '2026-02-01', { isDefault: true }), map('dream', '2026-03-01')]);

beforeEach(() => vi.clearAllMocks());

describe('graceForNewOwner', () => {
  const none = { graceUntil: null, shownUntil: null };

  it('gives 60 days when the new owner has no free map slot', () => {
    expect(graceForNewOwner({ mapId: 'given', inputs: full, now: NOW })).toEqual({ graceUntil: days(60), shownUntil: days(60) });
  });

  it('gives none when they have room, the map itself not counted', () => {
    expect(graceForNewOwner({ mapId: 'given', inputs: roomy, now: NOW })).toEqual(none);
    // Read with the map already theirs: still room for it
    expect(graceForNewOwner({ mapId: 'a', inputs: full, now: NOW })).toEqual(none);
  });

  // Once per map (17 Nov 2026, the audit): with no room, the date it had stays, even one passed
  // (then it's locked at once, and nobody is told of a grace)
  it('keeps the date from an earlier transfer when they have no room', () => {
    expect(graceForNewOwner({ mapId: 'given', earlier: days(12), inputs: full, now: NOW })).toEqual({ graceUntil: days(12), shownUntil: days(12) });
    expect(graceForNewOwner({ mapId: 'given', earlier: days(-3), inputs: full, now: NOW })).toEqual({ graceUntil: days(-3), shownUntil: null });
  });

  // Finding 41: handed back to an owner with room, the map was said to need paying for. Its date
  // stays on it, so passing it through an owner with room never gives it 60 fresh days
  it('keeps an earlier date when they have room, but tells nobody of a grace', () => {
    expect(graceForNewOwner({ mapId: 'given', earlier: days(12), inputs: roomy, now: NOW })).toEqual({ graceUntil: days(12), shownUntil: null });
    expect(graceForNewOwner({ mapId: 'given', earlier: days(-3), inputs: roomy, now: NOW })).toEqual({ graceUntil: days(-3), shownUntil: null });
  });

  it('counts the extra maps paid for and given', () => {
    const paid = { ...full, subscription: { plan: 'REGULAR', status: 'active', extraMaps: 1 } };
    expect(graceForNewOwner({ mapId: 'given', inputs: paid, now: NOW })).toEqual(none);
    const given = { ...full, grants: [{ plan: 'REGULAR', startsAt: days(-1), endsAt: days(30), extraMaps: 1 }] };
    expect(graceForNewOwner({ mapId: 'given', inputs: given, now: NOW })).toEqual(none);
  });
});

describe('loadMapPlan', () => {
  const planFor = async (maps, mapId) => {
    findPlanInputsForMap.mockResolvedValue({ ownerId: 'u1', ...inputsWith(maps) });
    return loadMapPlan(mapId, NOW);
  };

  // Finding 42: made the main map, its page still said it would need paying for
  it('gives the main map no grace date, though it keeps one', async () => {
    expect(await planFor([{ ...home, graceUntil: days(60) }, map('a', '2026-02-01')], 'home')).toMatchObject({ tier: 'PLAN', locked: false, graceUntil: null });
  });

  it('gives a map its grace date while the grace is what keeps it on the plan', async () => {
    const given = map('given', '2020-01-01', { graceUntil: days(30) });
    expect(await planFor([home, map('a', '2026-02-01'), map('b', '2026-03-01'), given], 'given')).toMatchObject({ tier: 'PLAN', locked: false, graceUntil: days(30) });
  });

  // Finding 41, and a slot freed up since (one of the owner's maps deleted)
  it('gives none to a map in grace that has room on the plan anyway', async () => {
    const given = map('given', '2020-01-01', { graceUntil: days(30) });
    expect(await planFor([home, map('a', '2026-02-01'), given], 'given')).toMatchObject({ tier: 'PLAN', locked: false, graceUntil: null });
  });
});

describe('ensureDefaultMap', () => {
  const user = { id: 'u1', name: 'Riley' };

  it('keeps the default map there is', async () => {
    findDefaultMap.mockResolvedValueOnce({ id: 'home' });
    expect(await ensureDefaultMap(user)).toEqual({ id: 'home' });
    expect(promoteDefaultMapInDB).not.toHaveBeenCalled();
    expect(createMapInDB).not.toHaveBeenCalled();
  });

  // Finding 41: a blank "My map" took one of the 3 free slots
  it('makes one of the owner’s other maps the main one, making none', async () => {
    promoteDefaultMapInDB.mockResolvedValueOnce({ id: 'work' });
    expect(await ensureDefaultMap(user)).toEqual({ id: 'work' });
    expect(promoteDefaultMapInDB).toHaveBeenCalledWith('u1');
    expect(createMapInDB).not.toHaveBeenCalled();
  });

  it('makes a new "My map" only when they have no map left', async () => {
    const made = await ensureDefaultMap(user);
    expect(made).toMatchObject({ id: 'made', name: DEFAULT_MAP_NAME, isDefault: true, ownerId: 'u1' });
    expect(createMapInDB).toHaveBeenCalledWith(
      expect.objectContaining({
        ownerId: 'u1',
        groupType: 'SOLO',
        isDefault: true,
        travellers: [{ name: 'Riley', lastName: null, userId: 'u1' }],
      }),
    );
  });

  it('splits a full name into the traveller’s first and last name', async () => {
    await ensureDefaultMap({ id: 'u1', name: 'Riley Morgan' });
    expect(createMapInDB).toHaveBeenCalledWith(
      expect.objectContaining({ travellers: [{ name: 'Riley', lastName: 'Morgan', userId: 'u1' }] }),
    );
  });
});

describe('transferMap', () => {
  // The grace is decided in the transfer's transaction, from the new owner's maps read in it
  it('counts the new owner’s slots in the transfer’s transaction', async () => {
    const tx = { name: 'tx' };
    let stored;
    transferMapInDB.mockImplementation(async ({ graceFor }) => {
      const grace = await graceFor(tx, { graceUntil: days(5) });
      stored = grace.graceUntil;
      return { fromUserId: 'u1', wasDefault: true, grace };
    });
    findPlanInputsForUser.mockResolvedValueOnce(roomy);
    const result = await transferMap({ mapId: 'given', toUserId: 'u2', keepOldOwnerAsEditor: true, now: NOW });
    // Room for it: no grace told of, the map's own date kept
    expect(result).toEqual({ fromUserId: 'u1', wasDefault: true, graceUntil: null });
    expect(stored).toEqual(days(5));
    expect(findPlanInputsForUser).toHaveBeenCalledWith('u2', NOW, tx);
    expect(transferMapInDB).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'given', toUserId: 'u2', keepOldOwnerAsEditor: true }));

    // No room: the date it had
    findPlanInputsForUser.mockResolvedValueOnce(full);
    expect((await transferMap({ mapId: 'given', toUserId: 'u2', now: NOW })).graceUntil).toEqual(days(5));
  });

  it('is null for a map that doesn’t exist', async () => {
    transferMapInDB.mockResolvedValueOnce(null);
    expect(await transferMap({ mapId: 'gone', toUserId: 'u2', now: NOW })).toBeNull();
  });
});
