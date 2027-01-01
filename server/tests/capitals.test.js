import { describe, expect, it } from 'vitest';
import {
  CAPITALS,
  CAPITAL_SUGGESTION_KM,
  capitalByKey,
  capitalCounts,
  capitalPlace,
  capitalSuggestions,
  CAPITAL_TOTAL,
  capitalCountKey,
  parseCapitalKey,
} from '../src/utils/capitals.js';
import { badgeProgress } from '../src/utils/badges.js';
import { badgeStory, capitalItems } from '../src/utils/badgeStories.js';
import { UN_MEMBER_CODES } from '../src/utils/unMembers.js';
import { countryAtPosition } from '../src/utils/countryLookup.js';
import { ukNationAt } from '../src/utils/ukNations.js';
import { COUNTRIES } from '../prisma/seed/data/countries.js';

const keyOf = (name) => CAPITALS.find((capital) => capital.name === name)?.key;

// The capital cities checklist (10 Dec 2026, docs/API.md "Capital cities", docs/history/HISTORY.md job 19)
describe('the capital cities list', () => {
  it('has each capital once, every one in a real place, with a real position', () => {
    expect(CAPITALS.length).toBeGreaterThan(220);
    expect(new Set(CAPITALS.map((c) => c.key)).size).toBe(CAPITALS.length);
    const places = new Map(COUNTRIES.map((c) => [c.code, c]));
    for (const capital of CAPITALS) {
      expect(capital.key).toMatch(/^Q[1-9]\d*$/);
      expect(places.get(capital.countryCode)?.kind ?? 'COUNTRY').toBe('COUNTRY');
      expect(places.has(capital.countryCode)).toBe(true);
      expect(capital.name.trim()).toBe(capital.name);
      expect(capital.name.length).toBeGreaterThan(1);
      expect(Math.abs(capital.lat)).toBeLessThanOrEqual(90);
      expect(Math.abs(capital.lng)).toBeLessThanOrEqual(180);
      expect(typeof capital.main).toBe('boolean');
      // Only the UK's carry a nation
      if (capital.nation) expect(capital.countryCode).toBe('GB');
    }
  });

  it('gives each place at most one main capital, and every UN member one', () => {
    const mains = CAPITALS.filter((c) => c.main).map((c) => c.countryCode);
    expect(new Set(mains).size).toBe(mains.length);
    expect(UN_MEMBER_CODES.filter((code) => !mains.includes(code))).toEqual([]);
  });

  it('has Israel’s, Palestine’s two and Western Sahara’s (26 Dec 2026, the user’s choice)', () => {
    const of = (code) => CAPITALS.filter((c) => c.countryCode === code).map((c) => [c.name, c.main]);
    expect(of('IL')).toEqual([['Jerusalem', true]]);
    expect(of('PS')).toEqual([['East Jerusalem', true], ['Ramallah', false]]);
    expect(of('EH')).toEqual([['Laayoune', true]]);
  });

  it('lists a country’s several capitals, its main one first', () => {
    const southAfrica = CAPITALS.filter((c) => c.countryCode === 'ZA');
    expect(southAfrica.map((c) => c.name).sort()).toEqual(['Bloemfontein', 'Cape Town', 'Pretoria']);
    expect(southAfrica.filter((c) => c.main).map((c) => c.name)).toEqual(['Pretoria']);
    expect(CAPITALS.filter((c) => c.countryCode === 'BO').map((c) => c.name)).toEqual(['Sucre', 'La Paz']);
  });

  it('lists the UK’s four, each with its nation, London as the UK’s', () => {
    const uk = Object.fromEntries(CAPITALS.filter((c) => c.countryCode === 'GB').map((c) => [c.name, [c.nation, c.main]]));
    expect(uk).toEqual({ London: ['XE', true], Edinburgh: ['XC', false], Cardiff: ['XW', false], Belfast: ['XI', false] });
  });

  it('has every capital in its place on the map, as the server finds places', () => {
    const misplaced = CAPITALS.filter((c) => {
      const found = countryAtPosition(c.lat, c.lng);
      if (found !== null && found !== c.countryCode) return true;
      return Boolean(c.nation) && ukNationAt(c.lat, c.lng) !== c.nation;
    });
    expect(misplaced.map((c) => `${c.countryCode} ${c.name}`)).toEqual([]);
  });
});

describe('a capital’s key and place', () => {
  it('takes a capital on the list by its Wikidata item, and nothing else', () => {
    expect(parseCapitalKey('Q90')).toBe('Q90'); // Paris
    expect(capitalByKey('Q90').name).toBe('Paris');
    for (const bad of ['Q0', 'q90', 'Q90 ', 'Q1', '', null, 90, 'Q99999999999', '../Q90']) expect(parseCapitalKey(bad)).toBeNull();
    expect(capitalByKey('Q1')).toBeNull();
  });

  it('puts a UK capital in its nation only on a map that splits the UK', () => {
    const edinburgh = capitalByKey(keyOf('Edinburgh'));
    expect(capitalPlace(edinburgh, true)).toBe('XC');
    expect(capitalPlace(edinburgh, false)).toBe('GB');
    expect(capitalPlace(capitalByKey(keyOf('London')), true)).toBe('XE');
    expect(capitalPlace(capitalByKey('Q90'), true)).toBe('FR');
  });
});

// 26 Dec 2026, the user's rule: every place once however many of its capitals are ticked, the UK's
// four nations apart, territories too
describe('the capitals’ counts', () => {
  it('counts each place once, the UK’s four nations apart, territories too, of 229', () => {
    expect(CAPITAL_TOTAL).toBe(229);
    const keys = ['Q90', keyOf('Pretoria'), keyOf('Cape Town'), keyOf('Nuuk'), keyOf('Edinburgh'), keyOf('London')];
    expect(capitalCounts(keys)).toEqual({ capitals: 5, total: 229 });
    expect(capitalCountKey(capitalByKey(keyOf('Cape Town')))).toBe('ZA');
    expect(capitalCountKey(capitalByKey(keyOf('London')))).toBe('XE');
    expect(capitalCountKey(capitalByKey(keyOf('Nuuk')))).toBe('GL');
    expect(capitalCounts(CAPITALS.map((c) => c.key))).toEqual({ capitals: 229, total: 229 });
  });

  it('counts each key once and ignores ones not on the list', () => {
    expect(capitalCounts(['Q90', 'Q90', 'Q1', 'nonsense'])).toEqual({ capitals: 1, total: 229 });
    expect(capitalCounts()).toEqual({ capitals: 0, total: 229 });
  });

  it('earns the capitals badges from the places counted, a place’s second capital adding nothing', () => {
    const firstOfEach = [...new Map(CAPITALS.map((c) => [capitalCountKey(c), c])).values()];
    const keys = [...firstOfEach.slice(0, 26).map((c) => c.key), keyOf('Cape Town'), keyOf('Pretoria'), keyOf('Bloemfontein')];
    expect(firstOfEach.slice(0, 26).some((c) => c.countryCode === 'ZA')).toBe(false);
    const badges = Object.fromEntries(
      badgeProgress({ capitals: keys })
        .filter((b) => b.group === 'capitals')
        .map((b) => [b.key, [b.have, b.need, b.earned]])
    );
    expect(badges).toEqual({
      'capitals-5': [5, 5, true],
      'capitals-25': [25, 25, true],
      'capitals-50': [27, 50, false],
      'capitals-100': [27, 100, false],
    });
  });

  it('tells a capitals badge’s story in the order ticked, each place once', () => {
    const ticks = ['Q90', 'Q1', keyOf('Rome'), keyOf('Edinburgh'), keyOf('Pretoria'), keyOf('Cape Town'), keyOf('Madrid'), keyOf('Berlin')].map((capitalKey, i) => ({
      capitalKey,
      createdAt: new Date(Date.UTC(2026, 0, 1 + i)),
    }));
    const items = capitalItems(ticks, true);
    // An unknown key is left out; Edinburgh is in Scotland on a split map; Cape Town adds nothing
    // after Pretoria, South Africa counted already
    expect(items.map((i) => i.code)).toEqual(['FR', 'IT', 'XC', 'ZA', 'ES', 'DE']);
    const story = badgeStory('capitals-5', { capitals: items });
    expect(story).toMatchObject({ kind: 'capitals', need: 5, have: 5, earnedWith: 4 });
    expect(story.items.map((i) => i.key)).toEqual(['Q90', keyOf('Rome'), keyOf('Edinburgh'), keyOf('Pretoria'), keyOf('Madrid')]);
    expect(story.items[0]).toEqual({ key: 'Q90', code: 'FR', on: '2026-01-01' });
  });
});

describe('the capitals the photos suggest', () => {
  const rome = capitalByKey(keyOf('Rome'));

  it('suggests a capital within 20 km of a square of photos in its place', () => {
    expect(CAPITAL_SUGGESTION_KM).toBe(20);
    const squares = [
      { countryCode: 'IT', lat: 41.9, lng: 12.5, photos: 3 },
      { countryCode: 'IT', lat: 41.8, lng: 12.4, photos: 2 },
      // Florence: too far from Rome
      { countryCode: 'IT', lat: 43.8, lng: 11.3, photos: 9 },
    ];
    expect(capitalSuggestions(squares, [])).toEqual([{ key: rome.key, photos: 5 }]);
  });

  it('never suggests one ticked already, nor one in another place across a border', () => {
    expect(capitalSuggestions([{ countryCode: 'IT', lat: 41.9, lng: 12.5, photos: 1 }], [rome.key])).toEqual([]);
    // Brazzaville and Kinshasa face each other across the Congo
    const brazzaville = capitalByKey(keyOf('Brazzaville'));
    const found = capitalSuggestions([{ countryCode: 'CG', lat: brazzaville.lat, lng: brazzaville.lng, photos: 4 }], []);
    expect(found).toEqual([{ key: brazzaville.key, photos: 4 }]);
  });

  it('takes a nation or a region as its country, and a square with no place for any', () => {
    const edinburgh = capitalByKey(keyOf('Edinburgh'));
    expect(capitalSuggestions([{ countryCode: 'XC', lat: 55.95, lng: -3.19, photos: 1 }], [])).toEqual([{ key: edinburgh.key, photos: 1 }]);
    expect(capitalSuggestions([{ countryCode: null, lat: 41.9, lng: 12.5, photos: 2 }], []).map((s) => s.key)).toContain(rome.key);
    expect(capitalSuggestions([{ countryCode: 'IT', lat: 'x', lng: 12.5, photos: 2 }], [])).toEqual([]);
  });
});
