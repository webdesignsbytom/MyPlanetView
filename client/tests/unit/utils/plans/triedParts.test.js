// The parts of the site this browser has opened, for the gallery's house cards to try (26 Dec
// 2026, the user's wish): src/utils/plans/triedParts.js
import { beforeEach, describe, expect, it } from 'vitest';
import { TRIED_PARTS, TRIED_PARTS_KEY, markTriedPart, markTriedPath, partForPath, readTriedParts } from '@/utils/plans/triedParts';

beforeEach(() => localStorage.clear());

describe('partForPath', () => {
  it('knows each part’s pages, a map’s own or the member’s', () => {
    expect(partForPath('/passport')).toBe('passport');
    expect(partForPath('/maps/m1/passport')).toBe('passport');
    expect(partForPath('/bucket-list')).toBe('bucketList');
    expect(partForPath('/maps/m1/bucket-list/')).toBe('bucketList');
    expect(partForPath('/scrapbook')).toBe('scrapbook');
    expect(partForPath('/maps/m1/scrapbook')).toBe('scrapbook');
    expect(partForPath('/trips')).toBe('trips');
    expect(partForPath('/maps/m1/trips')).toBe('trips');
    expect(partForPath('/trips/t1')).toBe('trips');
    expect(partForPath('/import')).toBe('import');
  });

  it('counts no other page, and never someone else’s through a share link', () => {
    expect(partForPath('/shared/ABCD-EFGH-JKLM/passport')).toBeNull();
    expect(partForPath('/map')).toBeNull();
    expect(partForPath('/pricing')).toBeNull();
    expect(partForPath('/maps/m1')).toBeNull();
    expect(partForPath('')).toBeNull();
    expect(partForPath(undefined)).toBeNull();
  });
});

describe('the record in this browser', () => {
  it('starts empty, and keeps each part once', () => {
    expect(readTriedParts()).toEqual(new Set());
    markTriedPart('passport');
    markTriedPart('passport');
    markTriedPath('/maps/m1/scrapbook');
    markTriedPath('/pricing');
    expect(readTriedParts()).toEqual(new Set(['passport', 'scrapbook']));
    expect(JSON.parse(localStorage.getItem(TRIED_PARTS_KEY))).toEqual(['passport', 'scrapbook']);
  });

  it('keeps only the parts it knows, and reads a broken record as empty', () => {
    markTriedPart('shop');
    expect(localStorage.getItem(TRIED_PARTS_KEY)).toBeNull();
    localStorage.setItem(TRIED_PARTS_KEY, JSON.stringify(['import', 'nonsense']));
    expect(readTriedParts()).toEqual(new Set(['import']));
    localStorage.setItem(TRIED_PARTS_KEY, '{not json');
    expect(readTriedParts()).toEqual(new Set());
    localStorage.setItem(TRIED_PARTS_KEY, '"passport"');
    expect(readTriedParts()).toEqual(new Set());
  });

  it('lists the five parts the house cards offer to try', () => {
    expect(TRIED_PARTS).toEqual(['passport', 'bucketList', 'scrapbook', 'trips', 'import']);
  });
});
