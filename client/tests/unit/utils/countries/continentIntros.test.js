// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { CONTINENT_INTROS, continentIntro, continentIntroTitle } from '@/utils/countries/continentIntros';
import { continentsWithPages } from '@/utils/countries/countryRoutes';
import { continentSlugOf } from '@/utils/countries/continents';
import { COUNTRIES } from '@/utils/map/countries';
import { publishedCountryContent } from '../../../../scripts/country-pages.mjs';

// Each continent's page's own introduction (2 Jan 2027, the user's wish after the SEO check: the
// playbook's C10, a list page earns its place in search with words of its own), written from its
// checked guides

const published = publishedCountryContent();
const nameOf = Object.fromEntries(COUNTRIES.map((country) => [country.code, country.name]));
const kindOf = Object.fromEntries(COUNTRIES.map((country) => [country.code, country.kind]));
// The countries a text names, longest name first so "Papua New Guinea" isn't read as "Guinea"
const byLength = [...COUNTRIES].sort((a, b) => b.name.length - a.name.length);
const escape = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
function countriesNamed(text) {
  let rest = text;
  const found = [];
  for (const country of byLength) {
    const pattern = new RegExp(`(^|[^\\p{L}])${escape(country.name)}(?![\\p{L}])`, 'u');
    if (pattern.test(rest)) {
      found.push(country.code);
      rest = rest.replace(new RegExp(`(^|[^\\p{L}])${escape(country.name)}(?![\\p{L}])`, 'gu'), '$1');
    }
  }
  return found;
}

describe('the continents’ introductions', () => {
  it('gives every continent with a page of guides its own, and Antarctica, whose guide is its page, none', () => {
    const withPages = continentsWithPages(published);
    expect(Object.keys(CONTINENT_INTROS).sort()).toEqual(withPages);
    expect(continentIntro('antarctica')).toEqual([]);
    expect(continentIntro('atlantis')).toEqual([]);
  });

  it('is whole sentences, a few paragraphs, long enough to be the page’s own and never cut', () => {
    for (const [continent, paragraphs] of Object.entries(CONTINENT_INTROS)) {
      expect(paragraphs.length, continent).toBeGreaterThanOrEqual(2);
      const words = paragraphs.join(' ').split(/\s+/).filter(Boolean).length;
      expect(words, continent).toBeGreaterThanOrEqual(100);
      expect(words, continent).toBeLessThanOrEqual(200);
      for (const paragraph of paragraphs) {
        expect(paragraph, continent).toMatch(/^[A-Z].*\.$/);
        expect(paragraph, continent).not.toMatch(/\.\.\.|…|\s{2}|\bapp\b/i);
      }
      // Each paragraph its own words, never one repeated on another continent's page
      for (const [other, theirs] of Object.entries(CONTINENT_INTROS)) {
        if (other !== continent) paragraphs.forEach((paragraph) => expect(theirs, `${continent} and ${other}`).not.toContain(paragraph));
      }
    }
  });

  it('names only countries with a checked guide on that continent, so every claim rests on a guide', () => {
    const guideOn = new Map(published.map((page) => [page.code, page.continentSlug]));
    for (const [continent, paragraphs] of Object.entries(CONTINENT_INTROS)) {
      const named = countriesNamed(paragraphs.join(' '));
      expect(named.length, continent).toBeGreaterThanOrEqual(5);
      for (const code of named) {
        // A region (Bali) is part of its country's guide: it need only be on this continent
        if (kindOf[code] === 'REGION') expect(continentSlugOf(code), `${continent}: ${nameOf[code]}`).toBe(continent);
        else expect(guideOn.get(code), `${continent}: ${nameOf[code]}`).toBe(continent);
      }
    }
  });

  it('reads a country’s name whole, never a shorter name inside a longer one', () => {
    expect(countriesNamed('From Papua New Guinea to Nigeria.').map((code) => nameOf[code])).toEqual(['Papua New Guinea', 'Nigeria']);
    expect(countriesNamed('The Indian Ocean.')).toEqual([]);
  });

  it('heads each one with its continent’s year', () => {
    expect(continentIntroTitle('North America')).toBe('North America through the year');
  });
});
