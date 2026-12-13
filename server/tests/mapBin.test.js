// The bin for deleted maps (src/utils/mapBin.js; 14 Dec 2026, the user's wish: "30 days is fine"), pure.
import { describe, expect, it } from 'vitest';
import { MAP_BIN_DAYS, binCutoff, binDaysLeft, binKeeperOf, binPurgeAt, binnedMapView } from '../src/utils/mapBin.js';
import { cleanupProblems } from '../src/utils/cronRuns.js';

const DAY = 24 * 60 * 60 * 1000;
const NOW = new Date('2026-12-14T12:00:00Z');
const daysAgo = (days) => new Date(NOW.getTime() - days * DAY);

describe('the bin’s days', () => {
  it('keeps a map 30 days', () => {
    expect(MAP_BIN_DAYS).toBe(30);
    expect(binPurgeAt(NOW).toISOString()).toBe('2027-01-13T12:00:00.000Z');
    expect(binCutoff(NOW).toISOString()).toBe('2026-11-14T12:00:00.000Z');
  });

  it('counts the days left up, never below none', () => {
    expect(binDaysLeft(NOW, NOW)).toBe(30);
    expect(binDaysLeft(daysAgo(0.5), NOW)).toBe(30);
    expect(binDaysLeft(daysAgo(10), NOW)).toBe(20);
    expect(binDaysLeft(daysAgo(29.9), NOW)).toBe(1);
    expect(binDaysLeft(daysAgo(30), NOW)).toBe(0);
    expect(binDaysLeft(daysAgo(45), NOW)).toBe(0);
  });
});

describe('who keeps a map its owner gives up', () => {
  const member = (userId, role, isActive = true) => ({ userId, role, user: { isActive } });

  it('is the longest-standing active co-owner, never an editor or viewer', () => {
    expect(binKeeperOf([member('ed', 'EDITOR'), member('co1', 'CO_OWNER'), member('co2', 'CO_OWNER')])).toBe('co1');
    expect(binKeeperOf([member('co1', 'CO_OWNER', false), member('co2', 'CO_OWNER')])).toBe('co2');
    // A deactivated co-owner rather than nobody (an admin can reactivate them)
    expect(binKeeperOf([member('co1', 'CO_OWNER', false)])).toBe('co1');
    expect(binKeeperOf([member('ed', 'EDITOR'), member('v', 'VIEWER')])).toBeNull();
    expect(binKeeperOf([])).toBeNull();
    expect(binKeeperOf()).toBeNull();
  });
});

describe('a binned map as each person sees it', () => {
  const map = {
    id: 'map-1',
    name: 'Our travels',
    groupType: 'COUPLE',
    ownerId: 'owner',
    deletedAt: daysAgo(3),
    owner: { name: 'Sam' },
    members: [],
  };

  it('its owner restores it', () => {
    expect(binnedMapView(map, 'owner', NOW)).toEqual({
      id: 'map-1',
      name: 'Our travels',
      groupType: 'COUPLE',
      deletedAt: daysAgo(3).toISOString(),
      purgeAt: binPurgeAt(daysAgo(3)).toISOString(),
      daysLeft: 27,
      ownerName: null,
      canRestore: true,
      canKeep: false,
    });
  });

  it('a co-owner keeps it, seeing whose it was', () => {
    expect(binnedMapView({ ...map, members: [{ role: 'CO_OWNER' }] }, 'partner', NOW)).toMatchObject({
      ownerName: 'Sam',
      canRestore: false,
      canKeep: true,
    });
    expect(binnedMapView({ ...map, members: [{ role: 'EDITOR' }] }, 'editor', NOW)).toMatchObject({ canRestore: false, canKeep: false });
  });
});

describe('the daily clean-up', () => {
  it('names the bin’s purge when it fails', () => {
    expect(cleanupProblems({ binnedMapsDeleted: 2 })).toEqual([]);
    expect(cleanupProblems({ binnedMapsDeleted: null })).toEqual(['Maps deleted over 30 days ago: not cleaned up']);
  });
});
