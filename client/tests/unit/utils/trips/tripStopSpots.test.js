// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { CAPITALS } from '@/utils/map/capitals';
import { projectToMap } from '@/utils/map/projection';
import { STOP_LABEL_MAX, layoutStopMarks, shortDays, stopLabel, stopSpot, tripStopMarks } from '@/utils/trips/tripStopSpots';

const LANDMARKS = [
  { id: 'cologne', name: 'Cologne Cathedral', countryCode: 'DE', nation: null, pinX: 1030, pinY: 240 },
  { id: 'salzburg', name: 'Historic Centre of the City of Salzburg', countryCode: 'AT', nation: null, pinX: 1050, pinY: 262 },
  { id: 'big-ben', name: 'Palace of Westminster', countryCode: 'GB', nation: 'XE', pinX: 980, pinY: 230 },
];

describe('stopSpot', () => {
  it('puts a stop where it was exactly first, before its landmark; half a spot or a wrong one is passed over', () => {
    // Sintra: an imported step's position (2 Jan 2027), sent to the trip's editors
    const sintra = { countryCode: 'PT', landmarkId: 'cologne', placeName: 'Sintra', latitude: 38.7975, longitude: -9.3904 };
    expect(stopSpot(sintra, LANDMARKS)).toEqual({ ...projectToMap(38.7975, -9.3904), exact: true });
    expect(stopSpot({ ...sintra, longitude: null }, LANDMARKS)).toEqual({ x: 1030, y: 240, exact: true });
    expect(stopSpot({ ...sintra, latitude: 120 }, LANDMARKS)).toEqual({ x: 1030, y: 240, exact: true });
    // A viewer's stop comes without it: as before
    expect(stopSpot({ countryCode: 'PT', landmarkId: 'cologne' }, LANDMARKS)).toEqual({ x: 1030, y: 240, exact: true });
  });

  it('puts a stop at its landmark', () => {
    expect(stopSpot({ countryCode: 'DE', landmarkId: 'cologne', placeName: 'Cologne' }, LANDMARKS)).toEqual({ x: 1030, y: 240, exact: true });
  });

  it('puts a named place at its capital, whatever its accents and capitals', () => {
    const vienna = CAPITALS.find((c) => c.countryCode === 'AT');
    expect(stopSpot({ countryCode: 'AT', placeName: ` ${vienna.name.toUpperCase()} ` }, [])).toEqual({ ...projectToMap(vienna.lat, vienna.lng), exact: true });
  });

  it('puts a named place at a landmark of its country named after it, whole words only', () => {
    expect(stopSpot({ countryCode: 'AT', placeName: 'Salzburg' }, LANDMARKS)).toEqual({ x: 1050, y: 262, exact: true });
    // A landmark in another country, or part of a word, doesn't count
    expect(stopSpot({ countryCode: 'DE', placeName: 'Salzburg' }, LANDMARKS).exact).toBe(false);
    expect(stopSpot({ countryCode: 'AT', placeName: 'Salz' }, LANDMARKS).exact).toBe(false);
  });

  it('finds a UK nation’s own landmarks', () => {
    expect(stopSpot({ countryCode: 'XE', placeName: 'Westminster' }, LANDMARKS)).toEqual({ x: 980, y: 230, exact: true });
  });

  it('else puts it at its country’s pin, and knows no unknown place', () => {
    const de = COUNTRY_BY_CODE.DE;
    expect(stopSpot({ countryCode: 'DE', placeName: 'Nuremberg' }, LANDMARKS)).toEqual({ x: de.pinX, y: de.pinY, exact: false });
    expect(stopSpot({ countryCode: 'DE', landmarkId: 'not-loaded' })).toEqual({ x: de.pinX, y: de.pinY, exact: false });
    expect(stopSpot({ countryCode: 'ZZ' })).toBeNull();
  });
});

describe('stopLabel and shortDays', () => {
  it('names a stop by its place, else its landmark, else its country, cutting a long one', () => {
    expect(stopLabel({ countryCode: 'DE', placeName: 'Cologne', landmarkName: 'Cologne Cathedral' }).shown).toBe('Cologne');
    expect(stopLabel({ countryCode: 'DE', landmarkName: 'Cologne Cathedral' }).shown).toBe('Cologne Cathedral');
    expect(stopLabel({ countryCode: 'DE' }).shown).toBe('Germany');
    const long = stopLabel({ countryCode: 'AT', landmarkName: 'Historic Centre of the City of Salzburg' });
    expect(long.name).toBe('Historic Centre of the City of Salzburg');
    expect(long.shown).toHaveLength(STOP_LABEL_MAX);
    expect(long.shown.endsWith('…')).toBe(true);
  });

  it('says the days short', () => {
    expect(shortDays('2026-12-10', '2026-12-13')).toBe('10–13 Dec');
    expect(shortDays('2026-12-28', '2027-01-02')).toBe('28 Dec – 2 Jan');
    expect(shortDays('2026-12-10', '2026-12-10')).toBe('10 Dec');
    expect(shortDays('2026-12-10', null)).toBe('10 Dec');
    expect(shortDays(null, '2026-12-13')).toBe('13 Dec');
    expect(shortDays(null, null)).toBeNull();
  });
});

describe('tripStopMarks', () => {
  it('numbers the stops as the list does, leaving out a place the map doesn’t know', () => {
    const marks = tripStopMarks(
      [
        { id: '1', countryCode: 'DE', landmarkId: 'cologne', placeName: 'Cologne' },
        { id: '2', countryCode: 'DE', placeName: 'Nuremberg' },
        { id: '3', countryCode: 'ZZ' },
        { id: '4', countryCode: 'DE', placeName: 'Munich' },
      ],
      LANDMARKS,
    );
    expect(marks.map((m) => [m.number, m.label, m.exact])).toEqual([
      [1, 'Cologne', true],
      [2, 'Nuremberg', false],
      [4, 'Munich', false],
    ]);
    // Two stops at the country's pin: the same spot, which the layout steps apart
    expect([marks[1].x, marks[1].y]).toEqual([marks[2].x, marks[2].y]);
  });
});

describe('layoutStopMarks', () => {
  const mark = (id, x, y, label = 'Place') => ({ id, number: Number(id), x, y, label, days: null });

  it('labels each stop on its right, else its left when the right is taken, else not at all', () => {
    // At one pixel a unit: the second pin stands 40 px right of the first, in its label's way,
    // and the third 40 px left of it, in the way of its left
    const laid = layoutStopMarks([mark('1', 100, 100), mark('2', 140, 100), mark('3', 60, 100)], 1);
    expect(laid.map((m) => m.dx)).toEqual([0, 0, 0]);
    expect(laid.map((m) => m.side)).toEqual([null, 'right', 'left']);
  });

  it('keeps a label on the map', () => {
    const view = { x: 0, y: 0, w: 120, h: 200 };
    expect(layoutStopMarks([mark('1', 100, 100)], 1, view)[0].side).toBe('left');
    expect(layoutStopMarks([mark('1', 100, 100)], 1, { x: 95, y: 0, w: 10, h: 200 })[0].side).toBeNull();
  });

  it('steps a pin aside, the nearest step that’s clear, when it would cover one before it', () => {
    // Three on one spot: right, then left
    expect(layoutStopMarks([mark('1', 0, 0, 'A'), mark('2', 0, 0, 'B'), mark('3', 0, 0, 'C')], 1).map((m) => m.dx)).toEqual([0, 26, -26]);
    // Close (10 px apart on screen): the second steps right, clear of the first
    expect(layoutStopMarks([mark('1', 0, 0), mark('2', 10, 5)], 1).map((m) => m.dx)).toEqual([0, 26]);
    // The same two zoomed in tenfold stand apart where they are
    expect(layoutStopMarks([mark('1', 0, 0), mark('2', 10, 5)], 10).map((m) => m.dx)).toEqual([0, 0]);
  });
});
