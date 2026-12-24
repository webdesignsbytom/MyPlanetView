// The Wonders page's rules (src/utils/wonders/wonders.js; 15 Dec 2026, the user's wish: a page of
// the wonders seen, a scrapbook card each, and the rest in a grey grid).
// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  DEFAULT_WONDER_SORT,
  WONDER_SORTS,
  isWonderSort,
  momentNoteWords,
  printTilt,
  seenCountWords,
  seenWhen,
  seenWonders,
  sheetSpot,
  sortSeen,
  stillToSee,
  wonderSheet,
} from '@/utils/wonders/wonders';
import { WONDER_SPOTS, WONDER_TILE } from '@/utils/wonders/wonderSheets';

const stamp = (landmarkId, name, stampedOn, extra = {}) => ({ landmarkId, name, isUnesco: false, stampedOn, photoCount: 1, ticked: false, photo: null, moments: [], ...extra });

const PASSPORT = {
  pages: [
    { countryCode: 'FR', stamps: [stamp('eiffel', 'Eiffel Tower', '2019-04-12'), stamp('mont', 'Mont-Saint-Michel', null, { photoCount: 0, ticked: true })] },
    { countryCode: 'IT', stamps: [stamp('colosseum', 'Colosseum', '2016-08-01')] },
    { countryCode: 'DE', stamps: [stamp('aachen', 'Aachen Cathedral', '2019-04-12')] },
  ],
};

describe('the wonders seen', () => {
  it('are every stamp in the passport, with its page’s place and its place in the passport’s order', () => {
    const seen = seenWonders(PASSPORT);
    expect(seen.map((w) => [w.landmarkId, w.countryCode, w.order])).toEqual([
      ['eiffel', 'FR', 0],
      ['mont', 'FR', 1],
      ['colosseum', 'IT', 2],
      ['aachen', 'DE', 3],
    ]);
  });

  it('list a landmark once, and nothing without a passport', () => {
    const twice = { pages: [...PASSPORT.pages, { countryCode: 'XE', stamps: [stamp('eiffel', 'Eiffel Tower', '2019-04-12')] }] };
    expect(seenWonders(twice)).toHaveLength(4);
    expect(seenWonders(null)).toEqual([]);
    expect(seenWonders({ pages: [{ countryCode: 'FR' }] })).toEqual([]);
  });

  it('go in the order first seen, oldest first, a day’s in the passport’s order, the undated last', () => {
    expect(sortSeen(seenWonders(PASSPORT), 'date').map((w) => w.landmarkId)).toEqual(['colosseum', 'eiffel', 'aachen', 'mont']);
    expect(DEFAULT_WONDER_SORT).toBe('date');
    expect(sortSeen(seenWonders(PASSPORT)).map((w) => w.landmarkId)).toEqual(['colosseum', 'eiffel', 'aachen', 'mont']);
  });

  it('go A to Z by name, or by their place’s name then by date', () => {
    expect(sortSeen(seenWonders(PASSPORT), 'name').map((w) => w.name)).toEqual(['Aachen Cathedral', 'Colosseum', 'Eiffel Tower', 'Mont-Saint-Michel']);
    // France, Germany, Italy
    expect(sortSeen(seenWonders(PASSPORT), 'country').map((w) => w.landmarkId)).toEqual(['eiffel', 'mont', 'aachen', 'colosseum']);
  });

  it('leave the list they’re given as it was', () => {
    const seen = seenWonders(PASSPORT);
    const before = seen.map((w) => w.landmarkId);
    sortSeen(seen, 'name');
    expect(seen.map((w) => w.landmarkId)).toEqual(before);
  });

  it('offer three ways to sort, the date first', () => {
    expect(WONDER_SORTS.map((s) => s.value)).toEqual(['date', 'name', 'country']);
    expect(WONDER_SORTS[0].label).toBe('Date seen');
    expect(isWonderSort('name')).toBe(true);
    expect(isWonderSort('size')).toBe(false);
  });
});

describe('the landmarks still to see', () => {
  const LANDMARKS = [
    { id: 'eiffel', name: 'Eiffel Tower', countryCode: 'FR' },
    { id: 'zion', name: 'Zion National Park', countryCode: 'US' },
    { id: 'alhambra', name: 'Alhambra', countryCode: 'ES' },
    { id: 'acropolis', name: 'Acropolis of Athens', countryCode: 'GR' },
  ];

  it('are the landmarks not seen, by name (the sheets’ order) unless sorted by country', () => {
    const seen = new Set(['eiffel']);
    expect(stillToSee(LANDMARKS, seen, 'date').map((l) => l.id)).toEqual(['acropolis', 'alhambra', 'zion']);
    expect(stillToSee(LANDMARKS, seen, 'name').map((l) => l.id)).toEqual(['acropolis', 'alhambra', 'zion']);
    // Greece, Spain, the United States
    expect(stillToSee(LANDMARKS, seen, 'country').map((l) => l.id)).toEqual(['acropolis', 'alhambra', 'zion']);
    expect(stillToSee(null, seen)).toEqual([]);
  });
});

describe('the words and looks', () => {
  it('tilt each print a little, the same every time', () => {
    for (let i = 0; i < 20; i += 1) {
      const tilt = printTilt('eiffel', i);
      expect(tilt).toBeGreaterThanOrEqual(-3);
      expect(tilt).toBeLessThanOrEqual(3);
      expect(printTilt('eiffel', i)).toBe(tilt);
    }
  });

  it('count what’s seen', () => {
    expect(seenCountWords(25, 1366)).toBe('25 of 1,366 seen');
  });

  it('say when a wonder was first seen (its first photo), or ticked “been here”', () => {
    expect(seenWhen(stamp('eiffel', 'Eiffel Tower', '2019-04-12'))).toEqual({ label: 'First seen', day: '12 Apr 2019' });
    expect(seenWhen(stamp('mont', 'Mont-Saint-Michel', '2026-12-03T10:00:00.000Z', { photoCount: 0, ticked: true }))).toEqual({ label: 'Been here', day: '3 Dec 2026' });
    expect(seenWhen(stamp('x', 'X', null))).toBeNull();
    expect(seenWhen(null)).toBeNull();
  });

  it('write a moment as the page’s note', () => {
    expect(momentNoteWords({ title: 'Got engaged', happenedOn: '2019-04-12', datePrecision: 'DAY' })).toBe('Got engaged, 12 Apr 2019');
    expect(momentNoteWords({ title: 'Picnic', happenedOn: null, datePrecision: null })).toBe('Picnic');
  });
});

describe('a landmark’s grey tile', () => {
  it('is its spot on a sheet, in the sheet’s pixels', () => {
    const [wikidataId, [modelId, sheet, column, row]] = Object.entries(WONDER_SPOTS)[1];
    expect(sheetSpot(wikidataId)).toEqual({ modelId, sheet, x: column * WONDER_TILE.width, y: row * WONDER_TILE.height, width: WONDER_TILE.width, height: WONDER_TILE.height });
    expect(wonderSheet(sheet).width).toBeGreaterThan(0);
  });

  it('is none for a landmark with no model yet', () => {
    expect(sheetSpot('Q0')).toBeNull();
    expect(sheetSpot(null)).toBeNull();
    expect(wonderSheet(99)).toBeNull();
  });
});
