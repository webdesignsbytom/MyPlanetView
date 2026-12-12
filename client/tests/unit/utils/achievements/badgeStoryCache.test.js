// @vitest-environment node
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { getBadgeStories, getBadgeStory } from '@/api/travelApi';
import { clearPanelCache } from '@/utils/data/panelCache';
import {
  earnedBadgeKeys,
  ensureBadgeStories,
  keptBadgeStory,
  loadBadgeStory,
  preloadBadgeStories,
  refreshBadgeStories,
} from '@/utils/achievements/badgeStoryCache';

vi.mock('@/api/travelApi', () => ({ getBadgeStory: vi.fn(), getBadgeStories: vi.fn() }));

// Every earned badge's story, kept for the visit (8 Dec 2026, the user's wish: a badge's card
// loaded its story every time it opened)
const MAP = { mapId: 'map-1' };
const SHARED = { shareCode: 'ABCD-EFGH-JKMN' };
const story = (key, extra = {}) => ({ key, kind: 'places', items: [], earnedWith: null, ...extra });
const ALL = {
  stories: { 'countries-1': story('countries-1'), 'landmarks-1': story('landmarks-1', { kind: 'stamps' }) },
  travellers: { 'trav-1': { 'countries-1': story('countries-1', { items: [{ code: 'PT' }] }) } },
};

beforeEach(() => {
  vi.resetAllMocks();
  clearPanelCache();
});

describe('preloadBadgeStories', () => {
  it('keeps each story of the one reply under its own badge, the travellers’ apart', async () => {
    getBadgeStories.mockResolvedValue(ALL);
    await preloadBadgeStories(MAP);
    expect(getBadgeStories).toHaveBeenCalledWith(MAP);
    expect(keptBadgeStory(MAP, 'countries-1')).toEqual(ALL.stories['countries-1']);
    expect(keptBadgeStory(MAP, 'landmarks-1')).toEqual(ALL.stories['landmarks-1']);
    expect(keptBadgeStory(MAP, 'countries-1', 'trav-1').items).toEqual([{ code: 'PT' }]);
    expect(keptBadgeStory(MAP, 'countries-5')).toBeNull();
    // Another map's, or the same map's through a link, are their own
    expect(keptBadgeStory({ mapId: 'map-2' }, 'countries-1')).toBeNull();
    expect(keptBadgeStory(SHARED, 'countries-1')).toBeNull();
  });

  it('asks once while they’re fresh, and settles even when the request fails', async () => {
    getBadgeStories.mockResolvedValue(ALL);
    await Promise.all([preloadBadgeStories(MAP), preloadBadgeStories(MAP)]);
    await preloadBadgeStories(MAP);
    expect(getBadgeStories).toHaveBeenCalledTimes(1);

    getBadgeStories.mockRejectedValue(new Error('offline'));
    await expect(preloadBadgeStories(SHARED)).resolves.toBeUndefined();
    expect(keptBadgeStory(SHARED, 'countries-1')).toBeNull();
  });

  it('asks afresh when refreshed, the newer reply kept', async () => {
    getBadgeStories.mockResolvedValue(ALL);
    await preloadBadgeStories(MAP);
    const changed = { stories: { 'countries-1': story('countries-1', { items: [{ code: 'FR' }] }) }, travellers: {} };
    getBadgeStories.mockResolvedValue(changed);
    await refreshBadgeStories(MAP);
    expect(getBadgeStories).toHaveBeenCalledTimes(2);
    expect(keptBadgeStory(MAP, 'countries-1').items).toEqual([{ code: 'FR' }]);
  });

  it('never lets an older reply replace a newer one', async () => {
    let answerOld;
    getBadgeStories.mockReturnValueOnce(new Promise((resolve) => (answerOld = resolve)));
    const old = preloadBadgeStories(MAP);
    getBadgeStories.mockResolvedValueOnce({ stories: { 'countries-1': story('countries-1', { items: [{ code: 'NEW' }] }) }, travellers: {} });
    await refreshBadgeStories(MAP);
    answerOld({ stories: { 'countries-1': story('countries-1', { items: [{ code: 'OLD' }] }) }, travellers: {} });
    await old;
    expect(keptBadgeStory(MAP, 'countries-1').items).toEqual([{ code: 'NEW' }]);
  });
});

describe('loadBadgeStory', () => {
  it('gives the kept one, asking for nothing', async () => {
    getBadgeStories.mockResolvedValue(ALL);
    await preloadBadgeStories(MAP);
    expect(await loadBadgeStory(MAP, 'countries-1', 'trav-1')).toEqual(ALL.travellers['trav-1']['countries-1']);
    expect(getBadgeStory).not.toHaveBeenCalled();
  });

  it('waits for the stories on their way rather than asking twice', async () => {
    let answer;
    getBadgeStories.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    preloadBadgeStories(MAP);
    const loading = loadBadgeStory(MAP, 'landmarks-1');
    answer(ALL);
    expect(await loading).toEqual(ALL.stories['landmarks-1']);
    expect(getBadgeStory).not.toHaveBeenCalled();
  });

  it('asks for one not kept alone, and keeps it', async () => {
    getBadgeStory.mockResolvedValue({ story: story('countries-5') });
    expect(await loadBadgeStory(SHARED, 'countries-5', 'trav-2')).toEqual(story('countries-5'));
    expect(getBadgeStory).toHaveBeenCalledWith(SHARED, 'countries-5', { travellerId: 'trav-2' });
    expect(keptBadgeStory(SHARED, 'countries-5', 'trav-2')).toEqual(story('countries-5'));
    await loadBadgeStory(SHARED, 'countries-5', 'trav-2');
    expect(getBadgeStory).toHaveBeenCalledTimes(1);
  });

  it('fails as the request does', async () => {
    getBadgeStory.mockRejectedValue(Object.assign(new Error('no'), { friendlyMessage: 'Not found.' }));
    await expect(loadBadgeStory(MAP, 'countries-7')).rejects.toMatchObject({ friendlyMessage: 'Not found.' });
  });
});

describe('ensureBadgeStories', () => {
  it('asks again only when an earned badge has no story kept', async () => {
    getBadgeStories.mockResolvedValue(ALL);
    await preloadBadgeStories(MAP);
    await ensureBadgeStories(MAP, [{ key: 'countries-1' }, { key: 'countries-1', travellerId: 'trav-1' }]);
    expect(getBadgeStories).toHaveBeenCalledTimes(1);
    // A badge the same read awarded
    getBadgeStories.mockResolvedValue({ ...ALL, stories: { ...ALL.stories, 'countries-5': story('countries-5') } });
    await ensureBadgeStories(MAP, [{ key: 'countries-1' }, { key: 'countries-5' }]);
    expect(getBadgeStories).toHaveBeenCalledTimes(2);
    expect(keptBadgeStory(MAP, 'countries-5')).toEqual(story('countries-5'));
  });

  it('waits for the stories on their way before deciding', async () => {
    let answer;
    getBadgeStories.mockReturnValue(new Promise((resolve) => (answer = resolve)));
    preloadBadgeStories(MAP);
    const ensuring = ensureBadgeStories(MAP, [{ key: 'landmarks-1' }]);
    answer(ALL);
    await ensuring;
    expect(getBadgeStories).toHaveBeenCalledTimes(1);
  });
});

describe('earnedBadgeKeys', () => {
  it('lists the map’s earned badges and each traveller’s', () => {
    expect(
      earnedBadgeKeys({
        badges: [
          { key: 'countries-1', earnedAt: '2026-01-01' },
          { key: 'countries-5', earnedAt: null },
        ],
        travellers: [
          { id: 'trav-1', badges: [{ key: 'countries-1', earned: true }, { key: 'countries-5', earned: false }] },
          { id: 'trav-2', badges: [] },
        ],
      }),
    ).toEqual([{ key: 'countries-1' }, { key: 'countries-1', travellerId: 'trav-1' }]);
    expect(earnedBadgeKeys({ badges: null, travellers: undefined })).toEqual([]);
    expect(earnedBadgeKeys()).toEqual([]);
  });
});
