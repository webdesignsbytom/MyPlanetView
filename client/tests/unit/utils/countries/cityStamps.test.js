import { describe, expect, it } from 'vitest';
import { CITY_STAMP_PLACES, cityStampsFor } from '@/utils/countries/cityStamps';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';

// Every country with a guide (src/content/countries/<code>.json)
const GUIDE_CODES = Object.keys(import.meta.glob('../../../../src/content/countries/*.json'))
  .map((file) => file.split('/').pop())
  .filter((file) => /^[a-z]{2}\.json$/.test(file))
  .map((file) => file.slice(0, 2).toUpperCase());

// 22 Dec 2026, the user's wish: "the country pages only have stamps for that country and custom ones.
// we need at least 3 stamps. 1 circle one and 2 city stamps"
describe('cityStampsFor', () => {
  it('gives every country with a guide two stamps of two different cities, in two shapes, naming the country', () => {
    expect(GUIDE_CODES.length).toBeGreaterThan(200);
    for (const code of GUIDE_CODES) {
      const stamps = cityStampsFor(code);
      expect(stamps, code).toHaveLength(2);
      expect(new Set(stamps.map((stamp) => stamp.place)).size, code).toBe(2);
      expect(new Set(stamps.map((stamp) => stamp.shape)).size, code).toBe(2);
      for (const stamp of stamps) expect(stamp.code, code).toBe(code);
      // The rosette's words draw too small at a guide's size: only the map's own stamp may be one
      expect(stamps.filter((stamp) => stamp.shape === 'rosette' && !LOADING_STAMPS.includes(stamp)), code).toEqual([]);
    }
  });

  it('lists no country without a guide, and its places in plain capitals', () => {
    expect(Object.keys(CITY_STAMP_PLACES).sort()).toEqual([...GUIDE_CODES].sort());
    for (const [code, places] of Object.entries(CITY_STAMP_PLACES)) {
      expect(places, code).toHaveLength(2);
      for (const place of places) expect(place, code).toMatch(/^[A-Z][A-Z' -]*$/);
    }
  });

  it('keeps the map’s own stamp for a country it has one for, then a city of the table', () => {
    const paris = LOADING_STAMPS.find((stamp) => stamp.code === 'FR');
    expect(cityStampsFor('FR')).toEqual([paris, expect.objectContaining({ place: 'NICE', country: 'FRANCE' })]);
    // The map's San Francisco, then New York
    expect(cityStampsFor('US').map((stamp) => stamp.place)).toEqual(['SAN FRANCISCO', 'NEW YORK']);
  });

  it('names the country without accents, with its own name where it differs, and a day the same every time', () => {
    const [ivory] = cityStampsFor('CI');
    expect(ivory.country).toBe("COTE D'IVOIRE");
    expect(ivory.own).toBeUndefined();
    const [angola] = cityStampsFor('AO');
    expect(angola.own).toBeUndefined();
    const [armenia, second] = cityStampsFor('AM');
    expect(armenia.own).toEqual(['hy', expect.any(String)]);
    expect(second.own).toBeUndefined();
    expect(cityStampsFor('AO')).toEqual(cityStampsFor('AO'));
    expect(angola.date).toMatch(/^\d{2}\.\d{2}\.20\d{2}$/);
  });

  it('gives nothing for a code with no places', () => {
    expect(cityStampsFor('ZZ')).toEqual([]);
  });
});
