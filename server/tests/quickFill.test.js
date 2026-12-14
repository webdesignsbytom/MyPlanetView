import { describe, expect, it } from 'vitest';
import { QUICK_FILL_MAX, parseQuickFill, quickFillPlaces } from '../src/utils/quickFill.js';

const NOW = new Date('2026-12-10T12:00:00Z');
const day = (text) => new Date(`${text}T00:00:00Z`);

describe('parseQuickFill', () => {
  it('takes the countries alone, as "Where have you been?" sends them', () => {
    expect(parseQuickFill({ countryCodes: ['FR', 'IT'] }, NOW)).toEqual({ codes: ['FR', 'IT'], lived: [], firstVisits: new Map() });
  });

  it('takes those of the countries lived in (the dialog’s "Lived there"), each once', () => {
    expect(parseQuickFill({ countryCodes: ['FR', 'IT', 'ES'], livedCodes: ['IT', 'ES', 'IT'] }, NOW)).toEqual({
      codes: ['FR', 'IT', 'ES'],
      lived: ['IT', 'ES'],
      firstVisits: new Map(),
    });
    expect(parseQuickFill({ countryCodes: ['FR'], livedCodes: null }, NOW).lived).toEqual([]);
  });

  it('takes a first visit for some of them (the photo scan)', () => {
    const parsed = parseQuickFill({ countryCodes: ['FR', 'IT'], firstVisits: { FR: '2015-03-12' } }, NOW);
    expect(parsed.firstVisits).toEqual(new Map([['FR', day('2015-03-12')]]));
  });

  it('takes tomorrow (a photo this evening east of Greenwich), never later', () => {
    expect(parseQuickFill({ countryCodes: ['JP'], firstVisits: { JP: '2026-12-11' } }, NOW).error).toBeUndefined();
    expect(parseQuickFill({ countryCodes: ['JP'], firstVisits: { JP: '2026-12-12' } }, NOW).error).toBe('quickFillInvalid');
  });

  it('refuses what isn’t a quick fill', () => {
    const refused = [
      null,
      {},
      { countryCodes: [] },
      { countryCodes: 'FR' },
      { countryCodes: [1] },
      { countryCodes: Array.from({ length: QUICK_FILL_MAX + 1 }, () => 'FR') },
      { countryCodes: ['FR'], firstVisits: ['2015-03-12'] },
      { countryCodes: ['FR'], firstVisits: 'FR' },
      { countryCodes: ['FR'], firstVisits: { IT: '2015-03-12' } },
      { countryCodes: ['FR'], firstVisits: { FR: '2015-02-30' } },
      { countryCodes: ['FR'], firstVisits: { FR: '12/03/2015' } },
      { countryCodes: ['FR'], firstVisits: { FR: null } },
      { countryCodes: ['FR'], firstVisits: { FR: '1899-12-31' } },
      { countryCodes: ['FR'], livedCodes: 'FR' },
      { countryCodes: ['FR'], livedCodes: [1] },
      { countryCodes: ['FR'], livedCodes: ['IT'] },
      { countryCodes: ['FR'], livedCodes: { FR: true } },
    ];
    for (const body of refused) expect(parseQuickFill(body, NOW)).toEqual({ error: 'quickFillInvalid' });
  });
});

describe('quickFillPlaces', () => {
  const parsed = parseQuickFill(
    { countryCodes: ['XE', 'XC', 'FR', 'FR'], firstVisits: { XE: '2012-06-30', XC: '2010-01-02', FR: '2015-03-12' } },
    NOW,
  );

  it('keeps each place as the map does, with its earliest first visit', () => {
    expect(quickFillPlaces(parsed, false)).toEqual({
      places: ['GB', 'FR'],
      lived: [],
      firstVisits: new Map([
        ['GB', day('2010-01-02')],
        ['FR', day('2015-03-12')],
      ]),
    });
  });

  it('keeps the UK’s nations on a map that splits it', () => {
    const { places, firstVisits } = quickFillPlaces(parsed, true);
    expect(places).toEqual(['XE', 'XC', 'FR']);
    expect(firstVisits.get('XE')).toEqual(day('2012-06-30'));
    expect(firstVisits.get('XC')).toEqual(day('2010-01-02'));
  });

  it('marks a place lived in when one of its codes was, as the map keeps it', () => {
    const livedIn = parseQuickFill({ countryCodes: ['XE', 'XC', 'FR'], livedCodes: ['XE'] }, NOW);
    expect(quickFillPlaces(livedIn, false)).toMatchObject({ places: ['GB', 'FR'], lived: ['GB'] });
    expect(quickFillPlaces(livedIn, true)).toMatchObject({ places: ['XE', 'XC', 'FR'], lived: ['XE'] });
  });

  it('takes a quick fill with nothing lived in, as the photo scan sends it', () => {
    expect(quickFillPlaces({ codes: ['FR'], firstVisits: new Map() }, false)).toEqual({ places: ['FR'], lived: [], firstVisits: new Map() });
  });
});
