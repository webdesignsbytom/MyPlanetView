// @vitest-environment node
// The capital cities checklist (src/utils/map/capitalRules.js; 10 Dec 2026, docs/history/HISTORY.md job 19):
// the client's list and rules are copies of the server's, and the checklist's groups and search.
import { describe, expect, it } from 'vitest';
import SERVER_LIST from '../../../../../server/src/data/capitals.json';
import * as server from '../../../../../server/src/utils/capitals.js';
import {
  CAPITALS,
  CAPITAL_TOTAL,
  capitalByKey,
  capitalCountKey,
  capitalCountWords,
  capitalCounts,
  capitalGroups,
  capitalPlace,
  capitalsIn,
  capitalsToGo,
} from '@/utils/map/capitalRules';
import { capitalSuggestions } from '@/dev/mock/capitals';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';

const PARIS = 'Q90';
const LONDON = 'Q84';
const EDINBURGH = 'Q23436';
const CAPE_TOWN = 'Q5465';
const PRETORIA = 'Q3926';
const BLOEMFONTEIN = CAPITALS.find((c) => c.name === 'Bloemfontein').key;
const NUUK = CAPITALS.find((c) => c.name === 'Nuuk').key;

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
    expect(capitalCounts([PARIS, LONDON, EDINBURGH, CAPE_TOWN, PRETORIA, 'Q1'])).toEqual(server.capitalCounts([PARIS, LONDON, EDINBURGH, CAPE_TOWN, PRETORIA, 'Q1']));
    expect(CAPITAL_TOTAL).toBe(server.CAPITAL_TOTAL);
    for (const capital of CAPITALS) {
      expect(capitalCountKey(capital)).toBe(server.capitalCountKey(capital));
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

// 26 Dec 2026, the user's rule: every place once, however many of its capitals are ticked, the
// UK's four nations apart, territories too: 229
describe('capitalCounts and its words', () => {
  it('counts each place once, the UK’s nations apart, territories too, of 229', () => {
    expect(CAPITAL_TOTAL).toBe(229);
    expect(capitalCounts([PARIS, LONDON, PRETORIA, CAPE_TOWN, BLOEMFONTEIN, EDINBURGH, NUUK, PARIS])).toEqual({ capitals: 5, total: 229 });
    // Any of South Africa's three counts it
    expect(capitalCounts([CAPE_TOWN])).toEqual({ capitals: 1, total: 229 });
    expect(capitalCounts(['Q1'])).toEqual({ capitals: 0, total: 229 });
    expect(capitalCounts()).toEqual({ capitals: 0, total: 229 });
    // Ticking every capital reaches the total
    expect(capitalCounts(CAPITALS.map((c) => c.key)).capitals).toBe(229);
  });

  it('says the count', () => {
    expect(capitalCountWords({ capitals: 12, total: 229 })).toBe('12 of 229 capitals');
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

  it('has Israel’s, Palestine’s two and Western Sahara’s (26 Dec 2026, the user’s choice)', () => {
    expect(capitalsIn('IL', false).map((c) => c.name)).toEqual(['Jerusalem']);
    expect(capitalsIn('PS', false).map((c) => c.name)).toEqual(['East Jerusalem', 'Ramallah']);
    expect(capitalsIn('EH', false).map((c) => c.name)).toEqual(['Laayoune']);
  });
});

describe('capitalsToGo', () => {
  it('lists the places not counted yet, one capital each (the main one), A–Z', () => {
    const all = capitalsToGo();
    expect(all).toHaveLength(229);
    expect(all.map((c) => c.name)).toEqual([...all.map((c) => c.name)].sort((a, b) => a.localeCompare(b, 'en-GB')));
    expect(all.some((c) => c.key === PRETORIA)).toBe(true);
    expect(all.some((c) => c.key === CAPE_TOWN)).toBe(false);
    // The UK's four, each its nation's
    for (const key of [LONDON, EDINBURGH]) expect(all.some((c) => c.key === key)).toBe(true);
    const after = capitalsToGo([PARIS, CAPE_TOWN]);
    expect(after).toHaveLength(227);
    expect(after.some((c) => c.key === PARIS || c.key === PRETORIA)).toBe(false);
  });
});

describe('capitalGroups', () => {
  it('groups every capital by continent, A–Z, with its places counted of its places', () => {
    const groups = capitalGroups({ tickedKeys: [PARIS, LONDON, PRETORIA, CAPE_TOWN] });
    expect(groups.reduce((sum, group) => sum + group.capitals.length, 0)).toBe(CAPITALS.length);
    expect(groups.reduce((sum, group) => sum + group.total, 0)).toBe(229);
    expect(groups.find((g) => g.continent === 'AFRICA').ticked).toBe(1);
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
