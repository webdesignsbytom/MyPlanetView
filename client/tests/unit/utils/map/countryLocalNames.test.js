// @vitest-environment node
// Each place's name for itself (src/utils/map/countryLocalNames.js): the passport's visa pages
// show them beside the English, the map shows the first instead of it when the viewer chooses
// (the setting `ownCountryNames`; 13 Dec 2026, the user's wish), and a country guide's title
// gives it after the English.
import { describe, expect, it } from 'vitest';
import { LOCAL_NAMES, localNamesBeside, ownName, ownNameBeside, shownName } from '@/utils/map/countryLocalNames';
import { COUNTRIES } from '@/utils/map/countries';

describe('ownName', () => {
  it('is a place’s first, main own name, with its language', () => {
    expect(ownName('JP')).toEqual({ lang: 'ja', name: '日本' });
    expect(ownName('RU')).toEqual({ lang: 'ru', name: 'Россия' });
    // Switzerland has four: the first (the user's choice)
    expect(ownName('CH')).toEqual({ lang: 'de', name: 'Schweiz' });
    expect(ownName('LK')).toEqual({ lang: 'si', name: 'ශ්‍රී ලංකාව' });
    // The UK's nations and the regions have theirs
    expect(ownName('XW')).toEqual({ lang: 'cy', name: 'Cymru' });
    expect(ownName('XH')).toEqual({ lang: 'haw', name: 'Hawaiʻi' });
  });

  it('is nothing for the special places, which have none', () => {
    for (const code of ['AQ', 'XN', 'XS', 'QN', 'QS']) expect(ownName(code)).toBeNull();
  });

  it('has a name for every country, nation and region on the map', () => {
    const missing = COUNTRIES.filter((place) => place.kind !== 'SPECIAL' && !ownName(place.code)).map((place) => place.code);
    expect(missing).toEqual([]);
  });
});

describe('shownName', () => {
  it('is the English name, in the page’s language, unless asked for the own one', () => {
    expect(shownName('JP', 'Japan', false)).toEqual({ lang: null, name: 'Japan' });
    expect(shownName('JP', 'Japan', true)).toEqual({ lang: 'ja', name: '日本' });
  });

  it('keeps the English where a place has no own name', () => {
    expect(shownName('AQ', 'Antarctica', true)).toEqual({ lang: null, name: 'Antarctica' });
  });

  it('leaves the passport’s names beside the English as they were', () => {
    expect(localNamesBeside('CH', 'Switzerland').map((local) => local.name)).toEqual(['Schweiz', 'Suisse', 'Svizzera', 'Svizra']);
    expect(localNamesBeside('AU', 'Australia')).toEqual([]);
    expect(LOCAL_NAMES.PT).toBeTruthy();
  });
});

// A country guide's title, "Germany – Deutschland" (13 Dec 2026, the user's wish)
describe('ownNameBeside', () => {
  it('is the main own name where it’s spelt otherwise than in English', () => {
    expect(ownNameBeside('DE', 'Germany')).toEqual({ lang: 'de', name: 'Deutschland' });
    expect(ownNameBeside('JP', 'Japan')).toEqual({ lang: 'ja', name: '日本' });
    expect(ownNameBeside('EG', 'Egypt')).toEqual({ lang: 'ar', name: 'مصر' });
    expect(ownNameBeside('CH', 'Switzerland')).toEqual({ lang: 'de', name: 'Schweiz' });
    // An accent makes it another spelling
    expect(ownNameBeside('MX', 'Mexico')).toEqual({ lang: 'es', name: 'México' });
  });

  it('is nothing where every own name is spelt as in English, so no title says it twice', () => {
    expect(ownNameBeside('FR', 'France')).toBeNull();
    // English and French alike
    expect(ownNameBeside('CA', 'Canada')).toBeNull();
    expect(ownNameBeside('AU', 'Australia')).toBeNull();
    // Setswana's own word, spelt as in English
    expect(ownNameBeside('BW', 'Botswana')).toBeNull();
    // A capital letter alone makes no other spelling
    expect(ownNameBeside('SZ', 'Eswatini')).toBeNull();
    expect(ownNameBeside('AQ', 'Antarctica')).toBeNull();
  });

  // 19 Dec 2026, the user's wish: "show the second language for those seven"
  it('is the next language’s where the main one is spelt as in English and another isn’t', () => {
    expect(ownNameBeside('BN', 'Brunei')).toEqual({ lang: 'ms-Arab', name: 'بروني' });
    expect(ownNameBeside('DJ', 'Djibouti')).toEqual({ lang: 'ar', name: 'جيبوتي' });
    expect(ownNameBeside('PY', 'Paraguay')).toEqual({ lang: 'gn', name: 'Paraguái' });
    expect(ownNameBeside('GP', 'Guadeloupe')).toEqual({ lang: 'gcf', name: 'Gwadloup' });
    expect(ownNameBeside('MQ', 'Martinique')).toEqual({ lang: 'gcf', name: 'Matinik' });
    expect(ownNameBeside('YT', 'Mayotte')).toEqual({ lang: 'swb', name: 'Maore' });
    expect(ownNameBeside('LC', 'Saint Lucia')).toEqual({ lang: 'acf', name: 'Sent Lisi' });
  });
});
