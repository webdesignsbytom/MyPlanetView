import fs from 'node:fs';
import path from 'node:path';
import { describe, expect, it } from 'vitest';
import { continentPageMeta, countriesIndexMeta, countryPageMeta, nameInSentence } from '@/utils/countries/countryMeta';
import { CONTINENT_NAME_BY_SLUG, CONTINENT_SLUGS, continentSlugOf } from '@/utils/countries/continents';
import { COUNTRY_GUIDE_MOVES, COUNTRY_PAGES, COUNTRY_ROUTES, HAS_CHECKED_COUNTRY_PAGES, HAS_COUNTRY_PAGES, countryPagePath, loadCountryPage } from '@/utils/countries/countryPages';
import { COUNTRIES_SECTION, continentsOf, continentsWithPages, countryGuideMoves, countryRoutesFor, guidePathOf, guideTrail } from '@/utils/countries/countryRoutes';
import { countriesIndexSchema, countryPageSchema, guideDates, guideHeadline, travelIndexSchema } from '@/utils/countries/countrySchema';
import { businessRef } from '@/utils/seo/schema';
import { festivalGuidePhoto, guidePhoto, landmarkGuidePhoto } from '@/utils/countries/guidePhotos';
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { MAX_DESCRIPTION, MAX_TITLE, descriptionProblems } from '@/utils/seo/metaText';

const months = (best) => Array.from({ length: 12 }, (_, i) => (best.includes(i) ? 'best' : 'good'));

describe('nameInSentence', () => {
  it('puts "the" before the names that take it', () => {
    expect(nameInSentence('United States')).toBe('the United States');
    expect(nameInSentence('Netherlands')).toBe('the Netherlands');
    expect(nameInSentence('Philippines')).toBe('the Philippines');
    expect(nameInSentence('Dominican Republic')).toBe('the Dominican Republic');
    expect(nameInSentence('Republic of the Congo')).toBe('the Republic of the Congo');
    expect(nameInSentence('Cayman Islands')).toBe('the Cayman Islands');
    expect(nameInSentence('United Arab Emirates')).toBe('the United Arab Emirates');
  });

  it('leaves the others alone', () => {
    for (const name of ['Spain', 'France', 'Japan', 'Iceland']) expect(nameInSentence(name)).toBe(name);
  });
});

describe('countryPageMeta', () => {
  const content = { slug: 'spain', continentSlug: 'europe', summary: 'Sun, cities and tapas, from the Pyrenees to the Costa del Sol.', whenToGo: { months: months([3, 4, 5, 8, 9]) } };

  it('opens the description with the best months, then the summary', () => {
    const meta = countryPageMeta(content, 'Spain');
    expect(meta.pageName).toBe('Spain');
    expect(meta.path).toBe('/travel/europe/spain');
    expect(meta.title).toBe('Spain: Best Time to Visit and Local Customs | My Planet View');
    expect(meta.desc.startsWith('The best months to visit Spain are April to June and September to October. Sun, cities')).toBe(true);
    expect(descriptionProblems(meta.desc)).toEqual([]);
  });

  it('adds a last sentence when the pair is too short', () => {
    const meta = countryPageMeta({ ...content, summary: 'Sun and tapas.' }, 'Spain');
    expect(meta.desc).toBe('The best months to visit Spain are April to June and September to October. Sun and tapas. Festivals, customs and tipping are covered too.');
  });

  it('says what the page covers when no month is best', () => {
    const meta = countryPageMeta({ ...content, whenToGo: { months: Array(12).fill('good') } }, 'Netherlands');
    expect(meta.desc.startsWith('When to go to the Netherlands, its festivals and local customs.')).toBe(true);
  });

  it('shortens the title for a long name rather than cutting it', () => {
    const meta = countryPageMeta({ ...content, slug: 'saint-vincent-and-the-grenadines' }, 'Saint Vincent and the Grenadines');
    expect(meta.title.length).toBeLessThanOrEqual(MAX_TITLE);
    expect(meta.title.startsWith('Saint Vincent and the Grenadines: Best Time to Visit')).toBe(true);
  });

  it('keeps a too-long description whole, for check-meta to name', () => {
    const meta = countryPageMeta({ ...content, summary: 'x '.repeat(100).trim() }, 'Spain');
    expect(meta.desc.length).toBeGreaterThan(MAX_DESCRIPTION);
    expect(meta.desc.endsWith('x')).toBe(true);
  });

  it('gives every checked guide a title and description within the limits', { timeout: 20000 }, () => {
    const dir = path.resolve(process.cwd(), 'src/content/countries');
    const problems = [];
    for (const file of fs.readdirSync(dir).filter((name) => name.endsWith('.json'))) {
      const guide = JSON.parse(fs.readFileSync(path.join(dir, file), 'utf8'));
      if (guide.status !== 'checked') continue;
      const meta = countryPageMeta(guide, COUNTRY_BY_CODE[guide.code].name);
      if (meta.title.length > MAX_TITLE) problems.push(`${file}: title ${meta.title.length}`);
      for (const problem of descriptionProblems(meta.desc)) problems.push(`${file}: ${problem}`);
    }
    expect(problems).toEqual([]);
  });
});

describe('countriesIndexMeta', () => {
  it('lists the guides by name within the limits', () => {
    const meta = countriesIndexMeta(['Australia', 'Canada', 'Germany', 'Japan', 'Spain']);
    // "Travel" since 26 Dec 2026, as the nav's link says
    expect(meta.pageName).toBe('Travel');
    expect(meta.title).toBe('Travel Guides: When to Go and Local Customs | My Planet View');
    expect(meta.path).toBe('/travel');
    expect(meta.title.length).toBeLessThanOrEqual(MAX_TITLE);
    expect(meta.desc).toContain('Guides include Australia');
    expect(descriptionProblems(meta.desc)).toEqual([]);
  });
});

describe('continentPageMeta', () => {
  it('names the continent and lists its guides, every continent within the limits', () => {
    const meta = continentPageMeta('Europe', 'europe', ['France', 'Germany', 'Italy', 'Spain']);
    expect(meta).toMatchObject({ pageName: 'Europe', title: 'Europe Travel Guides: When to Go | My Planet View', path: '/travel/europe' });
    expect(meta.desc).toMatch(/^Travel guides to Europe: .* Guides include France/);
    for (const [slug, name] of Object.entries(CONTINENT_NAME_BY_SLUG)) {
      const each = continentPageMeta(name, slug, ['Somewhere']);
      expect(each.title.length).toBeLessThanOrEqual(MAX_TITLE);
      expect(descriptionProblems(each.desc)).toEqual([]);
    }
  });
});

describe('continents', () => {
  it('gives each country its continent’s address word, from the map’s continents', () => {
    expect(continentSlugOf('FR')).toBe('europe');
    expect(continentSlugOf('RU')).toBe('europe');
    expect(continentSlugOf('TR')).toBe('asia');
    expect(continentSlugOf('US')).toBe('north-america');
    expect(continentSlugOf('AQ')).toBe('antarctica');
    expect(() => continentSlugOf('ZZ')).toThrow(/no continent/);
    expect(Object.values(CONTINENT_SLUGS)).toHaveLength(7);
    expect(CONTINENT_NAME_BY_SLUG['south-america']).toBe('South America');
  });
});

describe('countryRoutesFor', () => {
  const spain = { slug: 'spain', continentSlug: 'europe' };
  const japan = { slug: 'japan', continentSlug: 'asia' };
  const antarctica = { slug: 'antarctica', continentSlug: 'antarctica' };

  it('gives the index and a page per guide, or nothing at all', () => {
    expect(countryRoutesFor([])).toEqual([]);
    expect(countryRoutesFor([spain, japan])).toEqual(['/travel', '/travel/asia', '/travel/europe', '/travel/europe/spain', '/travel/asia/japan']);
    expect(COUNTRIES_SECTION).toEqual({ name: 'Travel', href: '/travel' });
  });

  it('puts a guide that is its continent at the continent’s own address, with no page of guides', () => {
    expect(guidePathOf(antarctica)).toBe('/travel/antarctica');
    expect(continentsWithPages([spain, antarctica])).toEqual(['europe']);
    expect(countryRoutesFor([antarctica])).toEqual(['/travel', '/travel/antarctica']);
  });

  it('sends each guide’s old address on to its new one', () => {
    expect(countryGuideMoves([spain, antarctica])).toEqual([
      { from: '/countries/spain', to: '/travel/europe/spain' },
      { from: '/countries/antarctica', to: '/travel/antarctica' },
    ]);
  });

  it('gives a guide its trail: Travel, its continent, itself', () => {
    expect(guideTrail({ ...spain, name: 'Spain', continentName: 'Europe' })).toEqual([
      { name: 'Travel', href: '/travel' },
      { name: 'Europe', href: '/travel/europe' },
      { name: 'Spain', href: '/travel/europe/spain' },
    ]);
    expect(guideTrail({ ...antarctica, name: 'Antarctica', continentName: 'Antarctica' })).toEqual([
      { name: 'Travel', href: '/travel' },
      { name: 'Antarctica', href: '/travel/antarctica' },
    ]);
  });

  it('lists the continents of the index’s rows A–Z, with their guides counted', () => {
    const rows = [
      { continent: 'Europe', continentSlug: 'europe' },
      { continent: 'Asia', continentSlug: 'asia' },
      { continent: 'Europe', continentSlug: 'europe' },
      { continent: 'North America', continentSlug: 'north-america' },
    ];
    expect(continentsOf(rows)).toEqual([
      { slug: 'asia', name: 'Asia', count: 1, path: '/travel/asia' },
      { slug: 'europe', name: 'Europe', count: 2, path: '/travel/europe' },
      { slug: 'north-america', name: 'North America', count: 1, path: '/travel/north-america' },
    ]);
    expect(continentsOf([])).toEqual([]);
  });
});

describe('countryPages (the virtual module)', () => {
  it('routes every page it has', () => {
    expect(HAS_COUNTRY_PAGES).toBe(COUNTRY_PAGES.length > 0);
    expect(COUNTRY_ROUTES).toEqual(countryRoutesFor(COUNTRY_PAGES));
    expect(HAS_CHECKED_COUNTRY_PAGES).toBe(COUNTRY_PAGES.some((page) => page.status === 'checked'));
    for (const page of COUNTRY_PAGES) {
      expect(COUNTRY_BY_CODE[page.code].slug).toBe(page.slug);
      // Each with its continent, so its address is known from its slug alone
      expect(page.continentSlug).toBe(continentSlugOf(page.code));
      expect(countryPagePath(page.slug)).toBe(guidePathOf(page));
    }
    expect(countryPagePath('atlantis')).toBe('/travel');
    expect(COUNTRY_GUIDE_MOVES).toEqual(countryGuideMoves(COUNTRY_PAGES));
  });

  it('has the checked guides, so the section is linked', () => {
    expect(HAS_CHECKED_COUNTRY_PAGES).toBe(true);
  });

  it('loads a page’s whole content by its slug', async () => {
    const first = COUNTRY_PAGES.find((page) => page.status === 'checked');
    const page = await loadCountryPage(first.slug);
    expect(page.code).toBe(first.code);
    expect(page.whenToGo.months).toHaveLength(12);
  });
});

describe('countrySchema', () => {
  const meta = { path: '/travel/europe/spain', title: 'Spain | My Planet View', desc: 'About Spain.' };
  const page = { name: 'Spain', slug: 'spain', lastChecked: '2026-11-16', facts: { wikidata: 'Q29' } };

  it('describes a guide as a page about the country, written and reviewed by its writer on its check', () => {
    expect(countryPageSchema(page, meta)).toMatchObject({
      author: { '@type': 'Person', name: 'Tom Harrison' },
      reviewedBy: { '@type': 'Person', name: 'Tom Harrison' },
      '@type': 'WebPage',
      url: 'https://myplanetview.me/travel/europe/spain',
      name: meta.title,
      description: meta.desc,
      inLanguage: 'en-GB',
      lastReviewed: '2026-11-16',
      about: { '@type': 'Country', name: 'Spain', sameAs: 'https://www.wikidata.org/wiki/Q29' },
    });
  });

  it('claims no review date or reviewer for an unchecked page', () => {
    const schema = countryPageSchema({ ...page, lastChecked: null }, meta);
    expect(schema).not.toHaveProperty('lastReviewed');
    expect(schema).not.toHaveProperty('reviewedBy');
    // Named as everywhere, with the About page's words on them as their address (the SEO review
    // of 26 Dec 2026, section 2.4)
    expect(schema.author).toEqual({
      '@type': 'Person',
      '@id': 'https://myplanetview.me/about#guide-writer',
      name: 'Tom Harrison',
      url: 'https://myplanetview.me/about#guide-writer',
    });
  });

  // The SEO review of 26 Dec 2026, section 2.3: Google takes dates and a picture from an Article
  it('makes a published guide’s words an Article on its page, dated the day it was last checked', () => {
    const japan = { ...page, code: 'JP', name: 'Japan', slug: 'japan', status: 'checked', ownName: { name: '日本', lang: 'ja' }, facts: { wikidata: 'Q17' } };
    const japanMeta = { ...meta, path: '/travel/asia/japan', title: 'Japan | My Planet View' };
    const schema = countryPageSchema(japan, japanMeta);
    expect(schema['@context']).toBe('https://schema.org');
    const [webPage, article] = schema['@graph'];
    expect(webPage).toMatchObject({
      '@type': 'WebPage',
      '@id': 'https://myplanetview.me/travel/asia/japan',
      lastReviewed: '2026-11-16',
      mainEntity: { '@id': 'https://myplanetview.me/travel/asia/japan#guide' },
    });
    expect(article).toEqual({
      '@type': 'Article',
      '@id': 'https://myplanetview.me/travel/asia/japan#guide',
      mainEntityOfPage: { '@id': 'https://myplanetview.me/travel/asia/japan' },
      headline: 'Japan – 日本',
      description: meta.desc,
      inLanguage: 'en-GB',
      image: 'https://myplanetview.me/brand/countries/japan.jpg',
      datePublished: '2026-11-16T00:00:00.000Z',
      dateModified: '2026-11-16T00:00:00.000Z',
      author: webPage.author,
      publisher: businessRef,
      about: { '@type': 'Country', name: 'Japan', sameAs: 'https://www.wikidata.org/wiki/Q17' },
    });
    // Its headline the h1 as drawn: the English name alone where its own is the same
    expect(guideHeadline({ name: 'France' })).toBe('France');
    expect(guideDates(japan)).toEqual({ published: '2026-11-16T00:00:00.000Z', modified: '2026-11-16T00:00:00.000Z' });
    expect(guideDates({ ...japan, status: 'draft' })).toBeNull();
    // A draft, even with a date, is the WebPage alone
    expect(countryPageSchema({ ...japan, status: 'draft' }, japanMeta)['@type']).toBe('WebPage');
  });

  // 29 Dec 2026, the user: posters only from the adventure-posters folder, never the old ones. A
  // place with none yet (Aruba) has no picture of its own, so its Article names the default one.
  it('gives the Article of a guide whose country has no poster the default picture', () => {
    const aruba = { ...page, code: 'AW', name: 'Aruba', slug: 'aruba', status: 'checked', facts: { wikidata: 'Q21203' } };
    const [, article] = countryPageSchema(aruba, { ...meta, path: '/travel/north-america/aruba' })['@graph'];
    expect(article.image).toBe('https://myplanetview.me/brand/og-default.jpg');
  });

  it('lists the guides on the index in the order shown', () => {
    const schema = countriesIndexSchema([{ ...page, path: '/travel/europe/spain' }, { name: 'Japan', slug: 'japan', path: '/travel/asia/japan' }], { path: '/travel', title: 'Guides', desc: 'All.' });
    expect(schema['@type']).toBe('CollectionPage');
    expect(schema.mainEntity.itemListElement).toEqual([
      { '@type': 'ListItem', position: 1, url: 'https://myplanetview.me/travel/europe/spain', name: 'Spain' },
      { '@type': 'ListItem', position: 2, url: 'https://myplanetview.me/travel/asia/japan', name: 'Japan' },
    ]);
  });

  it('lists /travel’s continents, what it shows, never every guide', () => {
    const schema = travelIndexSchema([{ name: 'Asia', path: '/travel/asia' }], { path: '/travel', title: 'Travel', desc: 'All.' });
    expect(schema.mainEntity.itemListElement).toEqual([{ '@type': 'ListItem', position: 1, url: 'https://myplanetview.me/travel/asia', name: 'Asia' }]);
  });
});

describe('guidePhotos', () => {
  const photo = { width: 480, height: 320, author: 'Jo Bloggs', licence: 'CC BY-SA 4.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0', file: 'Alhambra at dusk (2).jpg' };

  it('gives a photo’s two files, its size and its credit, linked to its Commons page', () => {
    const shown = guidePhoto('landmarkPhotos', 'alhambra', photo);
    expect(shown.avif.endsWith('landmarkPhotos/alhambra-480.avif')).toBe(true);
    expect(shown.webp.endsWith('landmarkPhotos/alhambra-480.webp')).toBe(true);
    expect(shown).toMatchObject({ width: 480, height: 320, author: 'Jo Bloggs', licence: 'CC BY-SA 4.0', licenceUrl: photo.licenceUrl });
    expect(shown.source).toBe('https://commons.wikimedia.org/wiki/File:Alhambra_at_dusk_(2).jpg');
  });

  it('is null without a photo', () => {
    expect(guidePhoto('landmarkPhotos', 'x', null)).toBeNull();
    expect(landmarkGuidePhoto({ slug: 'x' })).toBeNull();
  });

  it('keeps landmarks and festivals in their own folders', () => {
    expect(landmarkGuidePhoto({ slug: 'alhambra', photo }).webp).toContain('landmarkPhotos/alhambra-480');
    expect(festivalGuidePhoto({ key: 'es-la-tomatina', photo }).webp).toContain('festivalPhotos/es-la-tomatina-480');
  });
});
