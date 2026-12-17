// What's fetched in the background once someone is signed in (14 Dec 2026, the user's wish: the
// challenges and bucket list pages open with their lists, no spinner): src/utils/data/signedInPreloads.js
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { preloadSignedIn } from '@/utils/data/signedInPreloads';
import { getMyChallenges } from '@/api/challengesApi';
import { getBucketList, getMyMaps } from '@/api/travelApi';
import { FOR_THE_VISIT, clearPanelCache, recall } from '@/utils/data/panelCache';
import { myMaps } from '@/utils/map/mapListCache';

vi.mock('@/api/challengesApi', () => ({ getMyChallenges: vi.fn() }));
vi.mock('@/api/travelApi', () => ({
  getMyMaps: vi.fn(),
  getTripsSharedWithMe: vi.fn(),
  getDeletedMaps: vi.fn(),
  getBucketList: vi.fn(),
  addBucketItem: vi.fn(),
  updateBucketItem: vi.fn(),
  deleteBucketItem: vi.fn(),
  reorderBucketList: vi.fn(),
  createMoment: vi.fn(),
  deleteMoment: vi.fn(),
}));

const MAPS = [
  { id: 'm-shared', name: 'Their map', role: 'EDITOR' },
  { id: 'm-other', name: 'Spare', role: 'OWNER' },
  { id: 'm-main', name: 'My map', role: 'OWNER', isDefault: true },
];
const LIST = { map: { id: 'm-main', name: 'My map', canEdit: true }, items: [{ id: 'b1', title: 'Swim with dolphins', done: false }], progress: { items: 1, done: 0 } };
const remembered = () => JSON.parse(localStorage.getItem('mpv:defaultMap') || 'null');

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  myMaps.forget();
  localStorage.clear();
  getMyChallenges.mockResolvedValue({ challenges: [{ id: 'ch-1', title: 'Two years on the road' }] });
  getMyMaps.mockResolvedValue({ maps: MAPS });
  getBucketList.mockResolvedValue(LIST);
});

describe('preloadSignedIn', () => {
  it('keeps your challenges, and your own map’s bucket list, noting which map is yours', async () => {
    await preloadSignedIn('u1');
    expect(recall('my-challenges', FOR_THE_VISIT)).toEqual([{ id: 'ch-1', title: 'Two years on the road' }]);
    // Your default map, as /bucket-list picks it
    expect(getBucketList).toHaveBeenCalledWith('m-main');
    expect(recall('bucket-list:m-main', FOR_THE_VISIT).items).toHaveLength(1);
    expect(remembered()).toEqual({ userId: 'u1', mapId: 'm-main' });
    // The map switcher's copy of the list too
    expect(myMaps.peek('u1')).toEqual(MAPS);
  });

  // 16 Dec 2026, the user's wish: one map site wide
  it('keeps the bucket list of the map last open, while the list has it, noting your main map', async () => {
    localStorage.setItem('mpv:lastMap', JSON.stringify({ userId: 'u1', mapId: 'm-other' }));
    await preloadSignedIn('u1');
    expect(getBucketList).toHaveBeenCalledWith('m-other');
    expect(getBucketList).not.toHaveBeenCalledWith('m-main');
    expect(remembered()).toEqual({ userId: 'u1', mapId: 'm-main' });
  });

  it('uses the map list kept for the visit instead of asking again', async () => {
    await myMaps.load('u1');
    getMyMaps.mockClear();
    await preloadSignedIn('u1');
    expect(getMyMaps).not.toHaveBeenCalled();
    expect(getBucketList).toHaveBeenCalledWith('m-main');
  });

  it('with no map of your own, the first you can open; with none at all, no bucket list', async () => {
    getMyMaps.mockResolvedValue({ maps: [MAPS[0]] });
    await preloadSignedIn('u1');
    expect(getBucketList).toHaveBeenCalledWith('m-shared');
    vi.clearAllMocks();
    myMaps.forget();
    getMyMaps.mockResolvedValue({ maps: [] });
    await preloadSignedIn('u2');
    expect(getBucketList).not.toHaveBeenCalled();
  });

  it('never rejects: a map list that fails still keeps the challenges', async () => {
    getMyMaps.mockRejectedValue(new Error('down'));
    await expect(preloadSignedIn('u1')).resolves.toBeUndefined();
    expect(recall('my-challenges', FOR_THE_VISIT)).toHaveLength(1);
    expect(getBucketList).not.toHaveBeenCalled();
    getMyChallenges.mockRejectedValue(new Error('down'));
    clearPanelCache();
    await expect(preloadSignedIn('u1')).resolves.toBeUndefined();
  });

  it('fetches nothing with no one signed in, or once no longer wanted (signed out meanwhile)', async () => {
    await preloadSignedIn(null);
    await preloadSignedIn('u1', () => false);
    expect(getMyChallenges).not.toHaveBeenCalled();
    expect(getMyMaps).not.toHaveBeenCalled();
    // Signed out while the map list was on its way: no bucket list, and nothing noted
    let wanted = true;
    getMyMaps.mockImplementation(async () => {
      wanted = false;
      return { maps: MAPS };
    });
    await preloadSignedIn('u1', () => wanted);
    expect(getBucketList).not.toHaveBeenCalled();
    expect(remembered()).toBeNull();
  });
});
