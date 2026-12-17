// The map you last had open (src/utils/map/lastMap.js), and the map the pages with no map in
// their address open (hooks/useDefaultMap.js pickYourMap; 16 Dec 2026, the user's wish: "Once a
// map is selected we need to make sure its the one used site wide")
import { beforeEach, describe, expect, it } from 'vitest';
import { LAST_MAP_KEY, forgetLastMap, lastMapOf, rememberLastMap } from '@/utils/map/lastMap';
import { pickDefaultMap, pickYourMap } from '@/hooks/useDefaultMap';

const MAIN = { id: 'map-1', role: 'OWNER', isDefault: true };
const THIRD = { id: 'map-3', role: 'OWNER' };
const SHARED = { id: 'map-9', role: 'VIEWER' };

beforeEach(() => {
  localStorage.clear();
});

describe('the map last open', () => {
  it('is remembered per user, and never another user’s', () => {
    rememberLastMap('user-1', 'map-3');
    expect(JSON.parse(localStorage.getItem(LAST_MAP_KEY))).toEqual({ userId: 'user-1', mapId: 'map-3' });
    expect(lastMapOf('user-1')).toBe('map-3');
    expect(lastMapOf('user-2')).toBeNull();
    expect(lastMapOf(null)).toBeNull();
  });

  it('notes nothing without a user or a map', () => {
    rememberLastMap(null, 'map-3');
    rememberLastMap('user-1', '');
    rememberLastMap('user-1', null);
    expect(localStorage.getItem(LAST_MAP_KEY)).toBeNull();
  });

  it('reads nothing from a broken copy', () => {
    localStorage.setItem(LAST_MAP_KEY, '{not json');
    expect(lastMapOf('user-1')).toBeNull();
  });

  it('is forgotten when that map goes, and only that map', () => {
    rememberLastMap('user-1', 'map-3');
    forgetLastMap('map-2');
    expect(lastMapOf('user-1')).toBe('map-3');
    forgetLastMap('map-3');
    expect(lastMapOf('user-1')).toBeNull();
    expect(localStorage.getItem(LAST_MAP_KEY)).toBeNull();
  });
});

describe('pickYourMap', () => {
  it('is the map last open while the list still has it, a map shared with you too', () => {
    rememberLastMap('user-1', 'map-3');
    expect(pickYourMap([MAIN, THIRD, SHARED], 'user-1')).toBe(THIRD);
    rememberLastMap('user-1', 'map-9');
    expect(pickYourMap([MAIN, THIRD, SHARED], 'user-1')).toBe(SHARED);
  });

  it('is your main map with no map last open, one the list no longer has, or another user’s', () => {
    expect(pickYourMap([THIRD, MAIN], 'user-1')).toBe(MAIN);
    rememberLastMap('user-1', 'gone');
    expect(pickYourMap([THIRD, MAIN], 'user-1')).toBe(MAIN);
    rememberLastMap('user-2', 'map-3');
    expect(pickYourMap([THIRD, MAIN], 'user-1')).toBe(MAIN);
    expect(pickYourMap([], 'user-1')).toBeNull();
  });

  it('leaves your main map as it was', () => {
    rememberLastMap('user-1', 'map-3');
    expect(pickDefaultMap([THIRD, MAIN, SHARED])).toBe(MAIN);
    expect(pickDefaultMap([SHARED, THIRD])).toBe(THIRD);
    expect(pickDefaultMap([SHARED])).toBe(SHARED);
  });
});
