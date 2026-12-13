// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { findPlace, goToPlaces, matchPlaces } from '@/utils/map/goToCountry';
import { UK_NATION_CODES } from '@/utils/map/ukNations';
import { COUNTRY_ALIASES as DAILY_ALIASES, plainWords as dailyWords } from '@/utils/daily/dailyRules';
import { COUNTRY_ALIASES, plainWords } from '@/utils/map/placeSearch';

// "Go to a country" (the map's / key; 13 Dec 2026, the user's idea of Ctrl + a country's code)

describe('goToPlaces', () => {
  it('is the map’s countries, then the special places and the regions', () => {
    const codes = goToPlaces(false).map((place) => place.code);
    expect(codes).toContain('FR');
    expect(codes).toContain('GB');
    expect(codes).toContain('AQ');
    expect(codes).toContain('XB');
    for (const nation of UK_NATION_CODES) expect(codes).not.toContain(nation);
    expect(new Set(codes).size).toBe(codes.length);
  });

  it('has the UK’s nations in its place on a map that splits it', () => {
    const codes = goToPlaces(true).map((place) => place.code);
    expect(codes).not.toContain('GB');
    for (const nation of UK_NATION_CODES) expect(codes).toContain(nation);
  });
});

describe('matchPlaces', () => {
  it('puts the country whose code is typed first, then the names starting with it', () => {
    expect(matchPlaces('fr', false)[0]).toBe('FR');
    expect(matchPlaces('FR', false)[0]).toBe('FR');
    const ch = matchPlaces('ch', false);
    expect(ch[0]).toBe('CH');
    expect(ch).toEqual(expect.arrayContaining(['TD', 'CL', 'CN']));
    expect(matchPlaces('in', false).slice(0, 2)).toEqual(['IN', 'ID']);
  });

  it('finds a name from its start, a word in it, then anywhere in it, without accents or capitals', () => {
    expect(matchPlaces('fra', false)[0]).toBe('FR');
    expect(matchPlaces('cote', false)).toContain('CI');
    expect(matchPlaces('zealand', false)).toContain('NZ');
    expect(matchPlaces('bali', false)).toEqual(['XB']);
    expect(matchPlaces('antarc', false)[0]).toBe('AQ');
  });

  it('knows other names, the UK’s on a map that splits it being its nations', () => {
    expect(matchPlaces('usa', false)[0]).toBe('US');
    expect(matchPlaces('holland', false)[0]).toBe('NL');
    expect(matchPlaces('uk', false)[0]).toBe('GB');
    expect(matchPlaces('uk', true).slice(0, 4)).toEqual([...UK_NATION_CODES]);
    // Scotland is Scotland where the map has it, else the UK
    expect(matchPlaces('scotland', true)).toEqual(['XC']);
    expect(matchPlaces('scotland', false)).toEqual(['GB']);
    expect(matchPlaces('gb', true).slice(0, 4)).toEqual([...UK_NATION_CODES]);
  });

  it('gives nothing for nothing, and at most the number asked for, each once', () => {
    expect(matchPlaces('', false)).toEqual([]);
    expect(matchPlaces('   ', false)).toEqual([]);
    expect(matchPlaces('zzzz', false)).toEqual([]);
    const many = matchPlaces('a', false);
    expect(many).toHaveLength(8);
    expect(new Set(many).size).toBe(many.length);
    expect(matchPlaces('a', false, 3)).toHaveLength(3);
  });
});

describe('findPlace', () => {
  it('is the best match, or null', () => {
    expect(findPlace('fr', false)).toBe('FR');
    expect(findPlace('Japan', false)).toBe('JP');
    expect(findPlace('england', true)).toBe('XE');
    expect(findPlace('nowhere at all', false)).toBeNull();
  });
});

describe('the search’s words', () => {
  it('are the daily landmark’s, shared', () => {
    expect(dailyWords).toBe(plainWords);
    expect(DAILY_ALIASES).toBe(COUNTRY_ALIASES);
    expect(plainWords('Côte d’Ivoire!')).toBe('cote d ivoire');
  });
});
