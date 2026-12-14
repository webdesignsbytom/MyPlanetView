// @vitest-environment node
// The bin for deleted maps (src/utils/map/mapBin.js; 14 Dec 2026, the user's wish: "30 days is
// fine"): its words, and mock mode's copy of the server's rules (dev/mock/mapBin.js).
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/mapBin.js';
import * as mock from '@/dev/mock/mapBin';
import { DELETE_MAP_WORDS, MAP_BIN_DAYS, binDaysWords, coOwnersOf, deleteMapWords, namesWords, typedDeleteWords } from '@/utils/map/mapBin';

const DAY = 24 * 60 * 60 * 1000;
const NOW = new Date('2026-12-14T12:00:00Z');

describe('the server’s rules', () => {
  it('keep a map the same 30 days, here and in mock mode', () => {
    expect(MAP_BIN_DAYS).toBe(server.MAP_BIN_DAYS);
    expect(mock.MAP_BIN_DAYS).toBe(server.MAP_BIN_DAYS);
  });

  it('are mock mode’s too: the days, the cut-off and each person’s view', () => {
    for (const days of [0, 0.5, 3, 29.9, 30, 45]) {
      const deletedAt = new Date(NOW.getTime() - days * DAY);
      expect(mock.binDaysLeft(deletedAt, NOW)).toBe(server.binDaysLeft(deletedAt, NOW));
      expect(mock.binPurgeAt(deletedAt)).toEqual(server.binPurgeAt(deletedAt));
    }
    expect(mock.binCutoff(NOW)).toEqual(server.binCutoff(NOW));
    const map = { id: 'm', name: 'Ours', groupType: 'COUPLE', ownerId: 'o', deletedAt: NOW, owner: { name: 'Sam' } };
    for (const [userId, members] of [
      ['o', []],
      ['p', [{ role: 'CO_OWNER' }]],
      ['e', [{ role: 'EDITOR' }]],
    ]) {
      expect(mock.binnedMapView({ ...map, members }, userId, NOW)).toEqual(server.binnedMapView({ ...map, members }, userId, NOW));
    }
  });
});

describe('the words', () => {
  it('say the days left', () => {
    expect(binDaysWords(12)).toBe('12 days left');
    expect(binDaysWords(1)).toBe('1 day left');
    expect(binDaysWords(0)).toBe('Its last day');
  });

  it('name the co-owners', () => {
    expect(coOwnersOf({ members: [{ name: 'Jo', role: 'EDITOR' }, { name: 'Sam', role: 'CO_OWNER' }] })).toEqual([{ name: 'Sam', role: 'CO_OWNER' }]);
    expect(coOwnersOf(null)).toEqual([]);
    expect(namesWords([])).toBe('');
    expect(namesWords(['Sam'])).toBe('Sam');
    expect(namesWords(['Sam', 'Alex'])).toBe('Sam and Alex');
    expect(namesWords(['Sam', 'Alex', 'Jo'])).toBe('Sam, Alex and Jo');
  });

  it('say what deleting does, and that co-owners are emailed', () => {
    expect(deleteMapWords('Our trips')).toEqual([
      '“Our trips” goes in the bin for 30 days, out of sight of everyone it’s shared with. You can restore it from Your maps until then; after that its trips, photos and visited countries are deleted for good.',
    ]);
    expect(deleteMapWords('Our trips', ['Sam'])[1]).toBe('We’ll email Sam, and they can keep the map as their own.');
    expect(deleteMapWords('Our trips', ['Sam', 'Alex'])[1]).toBe('We’ll email Sam and Alex, and any of them can keep the map as their own.');
  });

  // 14 Dec 2026, the user's wish: DELETE MAP typed before a map is deleted
  it('take DELETE MAP typed in any case, with stray spaces, and nothing less', () => {
    expect(DELETE_MAP_WORDS).toBe('DELETE MAP');
    expect(typedDeleteWords('DELETE MAP')).toBe(true);
    expect(typedDeleteWords('Delete map')).toBe(true);
    expect(typedDeleteWords('  delete   MAP ')).toBe(true);
    expect(typedDeleteWords('DELETE')).toBe(false);
    expect(typedDeleteWords('DELETEMAP')).toBe(false);
    expect(typedDeleteWords('DELETE MAPS')).toBe(false);
    expect(typedDeleteWords('')).toBe(false);
    expect(typedDeleteWords(undefined)).toBe(false);
  });
});
