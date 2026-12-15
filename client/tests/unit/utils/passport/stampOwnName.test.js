// @vitest-environment node
// The own name a place's stamps carry (src/utils/passport/stampOwnName.js; 16 Dec 2026, the
// user's wish: "JAPAN • 日本" as Japan's real stamps have it).
import { describe, expect, it } from 'vitest';
import { stampOwnName } from '@/utils/passport/stampOwnName';
import { COUNTRIES } from '@/utils/map/countries';
import { ownName } from '@/utils/map/countryLocalNames';

describe('stampOwnName', () => {
  it('gives a place’s own name in a stamp’s capitals, with its language', () => {
    expect(stampOwnName('JP')).toEqual({ lang: 'ja', name: '日本' });
    expect(stampOwnName('GR')).toEqual({ lang: 'el', name: 'ΕΛΛΑΔΑ' });
    expect(stampOwnName('DE')).toEqual({ lang: 'de', name: 'DEUTSCHLAND' });
    expect(stampOwnName('EG')).toEqual({ lang: 'ar', name: 'مصر' });
    // A UK nation's own
    expect(stampOwnName('XC')).toEqual({ lang: 'gd', name: 'ALBA' });
  });

  it('gives none where the place has none, or no place is given', () => {
    expect(stampOwnName('AQ')).toBeNull();
    expect(stampOwnName('XN')).toBeNull();
    expect(stampOwnName(null)).toBeNull();
  });

  it('gives none where the own name is the English one, but for its accents', () => {
    for (const code of ['FR', 'AU', 'MX', 'PE', 'RO', 'SN', 'XE']) expect(stampOwnName(code), code).toBeNull();
  });

  it('gives none where the stamp’s own words say it already', () => {
    expect(stampOwnName('IT', ['REPUBBLICA ITALIANA'])).toBeNull();
    expect(stampOwnName('DE', ['BUNDESREPUBLIK DEUTSCHLAND', 'BERLIN'])).toBeNull();
    expect(stampOwnName('IT', ['ROME'])).toEqual({ lang: 'it', name: 'ITALIA' });
  });

  it('is the first own name, in capitals, for every place that gives one', () => {
    for (const place of COUNTRIES) {
      const own = stampOwnName(place.code);
      if (!own) continue;
      expect(own.lang, place.code).toBe(ownName(place.code).lang);
      expect(own.name, place.code).toBe(ownName(place.code).name.toLocaleUpperCase(own.lang));
    }
  });
});
