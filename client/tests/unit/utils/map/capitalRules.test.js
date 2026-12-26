// @vitest-environment node
// The capital cities checklist (src/utils/map/capitalRules.js; 10 Dec 2026, docs/history/HISTORY.md job 19):
// the client's list and rules are copies of the server's, and the checklist's groups and search.
import { describe, expect, it } from 'vitest';
import SERVER_LIST from '../../../../../server/src/data/capitals.json';
import * as server from '../../../../../server/src/utils/capitals.js';
import {
  CAPITALS,
  capitalByKey,
  capitalCountWords,
  capitalCounts,
  capitalGroups,
  capitalPlace,
  capitalsIn,
  countsForUn,
  unCapitalsToGo,
} from '@/utils/map/capitalRules';
import { capitalSuggestions } from '@/dev/mock/capitals';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';

const PARIS = 'Q90';
const LONDON = 'Q84';
const EDINBURGH = 'Q23436';
const CAPE_TOWN = 'Q5465';
const PRETORIA = 'Q3926';

describe('the client’s copy of the server’s list', () => {
  it('is the same capitals in the same order', () => {
    expect(CAPITALS).toEqual(SERVER_LIST);
  });

  it('puts every capital in a place on the map', () => {
    for (const capital of CAPITALS) {
      expect(COUNTRY_BY_CODE[capital.countryCode], capital.name).toBeTruthy();
      if (capital.nation) expect(COUNTRY_BY_CODE[capital.nation]?.kind, capital.name).toBe('NATION');
    }
  });

  it('counts, places and words each capital as the server does', () => {
    const keys = CAPITALS.map((capital) => capital.key);
    expect(capitalCounts(keys)).toEqual(server.capitalCounts(keys));
    expect(capitalCounts([PARIS, LONDON, EDINBURGH, CAPE_TOWN, 'Q1'])).toEqual(server.capitalCounts([PARIS, LONDON, EDINBURGH, CAPE_TOWN, 'Q1']));
    for (const capital of CAPITALS) {
      expect(countsForUn(capital)).toBe(server.countsForUn(capital));
      expect(capitalPlace(capital, true)).toBe(server.capitalPlace(capital, true));
      expect(capitalPlace(capital, false)).toBe(server.capitalPlace(capital, false));
    }
  });

  it('has the mock suggest what the server would', () => {
    const squares = [
      { countryCode: 'IT', lat: 41.9, lng: 12.5, photos: 3 },
      { countryCode: 'CG', lat: -4.3, lng: 15.3, photos: 1 },
      { countryCode: null, lat: 48.9, lng: 2.3, photos: 2 },
      { countryCode: 'XC', lat: 55.9, lng: -3.2, photos: 4 },
      { countryCode: 'FR', lat: 10, lng: 10, photos: 1 },
    ];
    expect(capitalSuggestions(squares, [])).toEqual(server.capitalSuggestions(squares, []));
    expect(capitalSuggestions(squares, [PARIS])).toEqual(server.capitalSuggestions(squares, [PARIS]));
  });
});

describe('capitalCounts and its words', () => {
  it('counts the UN members’ main capitals apart from the rest', () => {
    expect(capitalCounts([PARIS, LONDON, PRETORIA, CAPE_TOWN, EDINBURGH, PARIS])).toEqual({ capitals: 5, un: 3, unTotal: 193, more: 2 });
    expect(capitalCounts()).toEqual({ capitals: 0, un: 0, unTotal: 193, more: 0 });
  });

  it('says the count, with "and N more" only when there are more', () => {
    expect(capitalCountWords({ un: 12, unTotal: 193, more: 3 })).toBe('12 of the UN’s 193 capitals, and 3 more');
    expect(capitalCountWords({ un: 1, unTotal: 193, more: 0 })).toBe('1 of the UN’s 193 capitals');
  });
});

describe('capitalsIn', () => {
  it('lists the UK’s four in the UK, and each in its nation on a split map', () => {
    expect(capitalsIn('GB', false).map((c) => c.name)).toEqual(['London', 'Belfast', 'Cardiff', 'Edinburgh']);
    expect(capitalsIn('XC', true).map((c) => c.name)).toEqual(['Edinburgh']);
    expect(capitalsIn('XE', true).map((c) => c.name)).toEqual(['London']);
    expect(capitalsIn('GB', true)).toEqual([]);
  });

  it('puts a country’s main capital first', () => {
    const southAfrica = capitalsIn('ZA', false);
    expect(southAfrica[0].name).toBe('Pretoria');
    expect(southAfrica.map((c) => c.name).sort()).toEqual(['Bloemfontein', 'Cape Town', 'Pretoria']);
  });

  it('has none for the places held back', () => {
    for (const code of ['IL', 'PS', 'EH']) expect(capitalsIn(code, false)).toEqual([]);
  });
});

describe('unCapitalsToGo', () => {
  it('lists the UN members’ main capitals not ticked, A–Z', () => {
    const all = unCapitalsToGo();
    expect(all.length).toBe(CAPITALS.filter(countsForUn).length);
    expect(all.map((c) => c.name)).toEqual([...all.map((c) => c.name)].sort((a, b) => a.localeCompare(b, 'en-GB')));
    const after = unCapitalsToGo([PARIS, CAPE_TOWN]);
    expect(after).toHaveLength(all.length - 1);
    expect(after.some((c) => c.key === PARIS)).toBe(false);
  });
});

describe('capitalGroups', () => {
  it('groups every capital by continent, A–Z, with the counts ticked', () => {
    const groups = capitalGroups({ tickedKeys: [PARIS, LONDON] });
    expect(groups.reduce((sum, group) => sum + group.total, 0)).toBe(CAPITALS.length);
    expect(groups.map((g) => g.label)).toEqual([...groups.map((g) => g.label)].sort((a, b) => a.localeCompare(b, 'en-GB')));
    const europe = groups.find((g) => g.continent === 'EUROPE');
    expect(europe.ticked).toBe(2);
    expect(europe.capitals.map((c) => c.name)).toEqual([...europe.capitals.map((c) => c.name)].sort((a, b) => a.localeCompare(b, 'en-GB')));
    expect(europe.capitals.find((c) => c.key === LONDON)).toMatchObject({ place: 'GB', placeName: 'United Kingdom' });
  });

  it('names a UK capital’s nation on a split map', () => {
    const europe = capitalGroups({ splitUk: true }).find((g) => g.continent === 'EUROPE');
    expect(europe.capitals.find((c) => c.key === EDINBURGH)).toMatchObject({ place: 'XC', placeName: 'Scotland' });
  });

  it('finds a capital by its name or its place’s, without accents', () => {
    const names = (query) => capitalGroups({ query }).flatMap((g) => g.capitals.map((c) => c.name));
    expect(names('reykjavik')).toEqual(['Reykjavík']);
    expect(names('South Africa').sort()).toEqual(['Bloemfontein', 'Cape Town', 'Pretoria']);
    expect(names('zzzz')).toEqual([]);
  });

  it('finds a capital by key', () => {
    expect(capitalByKey(PARIS).name).toBe('Paris');
    expect(capitalByKey('Q1')).toBeNull();
  });
});
