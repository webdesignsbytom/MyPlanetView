// Ticking several countries at once in mock mode (src/dev/mock/quickFill.js): the server's
// rules (utils/quickFill.js), compared here; the route is tested in handlers/maps.test.js.
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/quickFill.js';
import { QUICK_FILL_MAX, parseQuickFill, quickFillPlaces } from '@/dev/mock/quickFill';

const NOW = new Date('2026-12-10T12:00:00Z');
// The server keeps days as Dates, the mock as `YYYY-MM-DD`
const asDays = (result) => (result.error ? result : { ...result, firstVisits: Object.fromEntries([...result.firstVisits].map(([code, day]) => [code, typeof day === 'string' ? day : day.toISOString().slice(0, 10)])) });

describe('the quick fill’s rules, as the server’s', () => {
  it('reads the same bodies the same way', () => {
    expect(QUICK_FILL_MAX).toBe(server.QUICK_FILL_MAX);
    const bodies = [
      null,
      {},
      { countryCodes: [] },
      { countryCodes: 'FR' },
      { countryCodes: [5] },
      { countryCodes: Array.from({ length: 301 }, () => 'FR') },
      { countryCodes: ['FR'] },
      { countryCodes: ['FR'], firstVisits: null },
      { countryCodes: ['FR'], firstVisits: ['FR'] },
      { countryCodes: ['FR'], firstVisits: 'FR' },
      { countryCodes: ['FR', 'DE'], firstVisits: { FR: '2010-01-02' } },
      { countryCodes: ['FR'], firstVisits: { DE: '2010-01-02' } },
      { countryCodes: ['FR'], firstVisits: { FR: '1900-01-01' } },
      { countryCodes: ['FR'], firstVisits: { FR: '1899-12-31' } },
      { countryCodes: ['FR'], firstVisits: { FR: '2026-12-11' } },
      { countryCodes: ['FR'], firstVisits: { FR: '2026-12-12' } },
      { countryCodes: ['FR'], firstVisits: { FR: '2010-02-31' } },
      { countryCodes: ['FR'], firstVisits: { FR: '2010-2-3' } },
      { countryCodes: ['FR'], firstVisits: { FR: '' } },
      { countryCodes: ['FR'], firstVisits: { FR: 20100203 } },
      { countryCodes: ['FR', 'DE'], livedCodes: ['DE', 'DE'] },
      { countryCodes: ['FR'], livedCodes: null },
      { countryCodes: ['FR'], livedCodes: [] },
      { countryCodes: ['FR'], livedCodes: 'FR' },
      { countryCodes: ['FR'], livedCodes: [5] },
      { countryCodes: ['FR'], livedCodes: ['DE'] },
    ];
    for (const body of bodies) expect(asDays(parseQuickFill(body, NOW))).toEqual(asDays(server.parseQuickFill(body, NOW)));
  });

  it('puts the places as the map keeps them, those lived in, each with its earliest first visit', () => {
    const body = {
      countryCodes: ['XE', 'XC', 'GB', 'FR', 'XH'],
      livedCodes: ['XC', 'XH'],
      firstVisits: { XE: '2001-05-05', XC: '1999-09-09', FR: '2010-01-01', XH: '2015-03-03' },
    };
    for (const splitUk of [false, true]) {
      const mock = quickFillPlaces(parseQuickFill(body, NOW), splitUk);
      const real = server.quickFillPlaces(server.parseQuickFill(body, NOW), splitUk);
      expect(mock.places).toEqual(real.places);
      expect(mock.lived).toEqual(real.lived);
      expect(asDays(mock).firstVisits).toEqual(asDays(real).firstVisits);
    }
    expect(quickFillPlaces(parseQuickFill(body, NOW), false).firstVisits.get('GB')).toBe('1999-09-09');
  });
});
