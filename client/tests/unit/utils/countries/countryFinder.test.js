// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { ALPHABET, findCountries, firstLetter, foldText, lettersIn, shownWords, suitsMonth, toFindWords, whenLabel } from '@/utils/countries/countryFinder';

// January best, February good, March avoid, the rest good
const MONTHS = ['best', 'good', 'avoid', ...Array(9).fill('good')];
const ALL_BEST = Array(12).fill('best');

const PAGES = [
  { name: 'France', months: MONTHS },
  { name: 'Côte d’Ivoire', months: ALL_BEST },
  { name: 'Finland', months: Array(12).fill('avoid') },
  { name: 'Papua New Guinea', months: MONTHS },
  { name: 'Equatorial Guinea', months: ALL_BEST },
  { name: 'Åland', months: MONTHS },
];
const names = (pages) => pages.map((page) => page.name);

describe('foldText', () => {
  it('drops accents and apostrophes, lowers the case and makes other marks spaces', () => {
    expect(foldText('Côte d’Ivoire')).toBe('cote divoire');
    expect(foldText("Cote d'Ivoire")).toBe('cote divoire');
    expect(foldText('  São Tomé & Príncipe ')).toBe('sao tome principe');
    expect(foldText()).toBe('');
  });
});

describe('firstLetter', () => {
  it('is the name’s first letter without its accent, or nothing', () => {
    expect(firstLetter('Åland')).toBe('A');
    expect(firstLetter('côte')).toBe('C');
    expect(firstLetter('')).toBe('');
    expect(firstLetter('1st')).toBe('');
  });
});

describe('suitsMonth', () => {
  it('takes best or good for good, only best for best, and anything for any month', () => {
    expect(suitsMonth(MONTHS, 0, 'good')).toBe(true);
    expect(suitsMonth(MONTHS, 1, 'good')).toBe(true);
    expect(suitsMonth(MONTHS, 2, 'good')).toBe(false);
    expect(suitsMonth(MONTHS, 0, 'best')).toBe(true);
    expect(suitsMonth(MONTHS, 1, 'best')).toBe(false);
    expect(suitsMonth(MONTHS, 2, 'any')).toBe(true);
  });

  it('lets everything through while the month isn’t known', () => {
    expect(suitsMonth(MONTHS, null, 'best')).toBe(true);
    expect(suitsMonth(MONTHS, undefined, 'good')).toBe(true);
  });
});

describe('findCountries', () => {
  it('gives every guide, in the order given, with no filter', () => {
    expect(names(findCountries(PAGES))).toEqual(names(PAGES));
  });

  it('finds a name with the words anywhere in it, whatever the accents and case', () => {
    expect(names(findCountries(PAGES, { query: 'GUINEA' }))).toEqual(['Papua New Guinea', 'Equatorial Guinea']);
    expect(names(findCountries(PAGES, { query: "cote d'iv" }))).toEqual(['Côte d’Ivoire']);
    expect(names(findCountries(PAGES, { query: '   ' }))).toEqual(names(PAGES));
  });

  it('keeps the names starting with the letter', () => {
    expect(names(findCountries(PAGES, { letter: 'F' }))).toEqual(['France', 'Finland']);
    expect(names(findCountries(PAGES, { letter: 'A' }))).toEqual(['Åland']);
  });

  it('keeps the guides that suit the month, good or at their best', () => {
    expect(names(findCountries(PAGES, { when: 'good', month: 1 }))).toEqual(['France', 'Côte d’Ivoire', 'Papua New Guinea', 'Equatorial Guinea', 'Åland']);
    expect(names(findCountries(PAGES, { when: 'best', month: 1 }))).toEqual(['Côte d’Ivoire', 'Equatorial Guinea']);
  });

  it('puts the filters together', () => {
    expect(names(findCountries(PAGES, { query: 'guinea', letter: 'E', when: 'best', month: 5 }))).toEqual(['Equatorial Guinea']);
    expect(findCountries(PAGES, { query: 'france', letter: 'G' })).toEqual([]);
  });
});

describe('lettersIn', () => {
  it('is the letters the names start with', () => {
    expect([...lettersIn(PAGES)].sort()).toEqual(['A', 'C', 'E', 'F', 'P']);
  });
});

describe('ALPHABET', () => {
  it('is A to Z', () => {
    expect(ALPHABET.join('')).toBe('ABCDEFGHIJKLMNOPQRSTUVWXYZ');
  });
});

describe('words', () => {
  it('names the month once it’s known', () => {
    expect(whenLabel('any', 11)).toBe('Any month');
    expect(whenLabel('good', 11)).toBe('Good to visit in December');
    expect(whenLabel('best', 0)).toBe('At their best in January');
    expect(whenLabel('good', null)).toBe('Good to visit this month');
    expect(whenLabel('best', null)).toBe('At their best this month');
  });

  it('says how many show', () => {
    expect(shownWords(226, 226)).toBe('Showing all 226 countries');
    expect(shownWords(14, 226)).toBe('Showing 14 of 226 countries');
    expect(shownWords(1, 1)).toBe('Showing 1 country');
    expect(shownWords(0, 226)).toBe('No country matches');
    // On /travel, before a filter lists any
    expect(toFindWords(226)).toBe('226 countries to find');
    expect(toFindWords(1)).toBe('1 country to find');
  });
});
