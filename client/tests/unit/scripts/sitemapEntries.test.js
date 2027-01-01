// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { laterDay, sitemapEntries } from '../../../scripts/lib/sitemapEntries.mjs';
import { publishedCountrySitemap } from '../../../scripts/country-pages.mjs';
import { TRAVEL_PAGE_URL, PUBLIC_STATIC_ROUTES, ROUTE_SITEMAP_META, continentPagePath } from '@/utils/constants/routes';
import { CONTINENT_INTROS, CONTINENT_INTROS_WRITTEN } from '@/utils/countries/continentIntros';

// The sitemap's dates (19 Dec 2026, the SEO review, docs/seo/reports/2026-12-19.md; playbook S2):
// every page dated by the day its writing last changed, never the build's

const DAY = /^\d{4}-\d{2}-\d{2}$/;
// Today somewhere on Earth (the last time zone, UTC+14): a page's date is the writer's own day
// (UTC+8 here), which is a day ahead of UTC for 8 hours of it (26 Dec 2026)
const today = new Date(Date.now() + 14 * 60 * 60 * 1000).toISOString().slice(0, 10);

describe('the sitemap’s dates', () => {
  it('dates every fixed public page and the guides’ index, with real past days', () => {
    for (const route of [...PUBLIC_STATIC_ROUTES, TRAVEL_PAGE_URL]) {
      const day = ROUTE_SITEMAP_META[route]?.lastmod;
      expect(day, route).toMatch(DAY);
      expect(Number.isNaN(Date.parse(`${day}T00:00:00Z`)), route).toBe(false);
      expect(day <= today, route).toBe(true);
    }
  });

  it('gives a fixed page its own date, and a section’s page the later of its own and the section’s', () => {
    const entries = sitemapEntries({
      staticRoutes: ['/', '/about'],
      meta: { '/': { lastmod: '2026-11-29' }, '/travel': { lastmod: '2026-12-19' } },
      sections: [
        [
          { route: '/travel', lastmod: '2026-11-16' },
          { route: '/travel/europe/france', lastmod: '2026-11-16' },
        ],
        [{ route: '/where-to-go/june', lastmod: '2026-11-26' }],
      ],
    });
    expect(entries).toEqual([
      { route: '/', lastmod: '2026-11-29' },
      { route: '/about', lastmod: undefined },
      { route: '/travel', lastmod: '2026-12-19' },
      { route: '/travel/europe/france', lastmod: '2026-11-16' },
      { route: '/where-to-go/june', lastmod: '2026-11-26' },
    ]);
  });

  it('keeps the guides’ index’s date when a guide is checked after it', () => {
    const [index] = sitemapEntries({
      staticRoutes: [],
      meta: { '/travel': { lastmod: '2026-12-19' } },
      sections: [[{ route: '/travel', lastmod: '2027-01-04' }]],
    });
    expect(index.lastmod).toBe('2027-01-04');
  });

  it('dates the real guides’ index by its own writing as well as its guides', () => {
    const guides = publishedCountrySitemap();
    const [index] = sitemapEntries({ staticRoutes: [], meta: ROUTE_SITEMAP_META, sections: [guides] });
    expect(index.route).toBe(TRAVEL_PAGE_URL);
    expect(index.lastmod).toBe(laterDay(guides[0].lastmod, ROUTE_SITEMAP_META[TRAVEL_PAGE_URL].lastmod));
    expect(index.lastmod >= ROUTE_SITEMAP_META[TRAVEL_PAGE_URL].lastmod).toBe(true);
  });

  // 26 Dec 2026: /travel, each continent's page dated by its newest guide, then each guide
  it('lists each continent’s page with the guides, dated by its newest guide', () => {
    const pages = [
      { slug: 'france', continentSlug: 'europe', lastChecked: '2026-11-16' },
      { slug: 'spain', continentSlug: 'europe', lastChecked: '2026-12-02' },
      { slug: 'japan', continentSlug: 'asia', lastChecked: '2026-11-20' },
      { slug: 'antarctica', continentSlug: 'antarctica', lastChecked: '2026-12-10' },
    ];
    expect(publishedCountrySitemap(pages)).toEqual([
      { route: '/travel', lastmod: '2026-12-10' },
      { route: '/travel/asia', lastmod: '2026-11-20' },
      { route: '/travel/europe', lastmod: '2026-12-02' },
      { route: '/travel/europe/france', lastmod: '2026-11-16' },
      { route: '/travel/europe/spain', lastmod: '2026-12-02' },
      { route: '/travel/asia/japan', lastmod: '2026-11-20' },
      { route: '/travel/antarctica', lastmod: '2026-12-10' },
    ]);
    expect(publishedCountrySitemap([])).toEqual([]);
  });

  // 2 Jan 2027: each continent's page has words of its own (utils/countries/continentIntros.js),
  // so it's dated by them when its guides were all checked before
  it('dates each real continent’s page by its introduction as well as its guides', () => {
    const sections = publishedCountrySitemap();
    const entries = sitemapEntries({ staticRoutes: [], meta: ROUTE_SITEMAP_META, sections: [sections] });
    const continents = Object.keys(CONTINENT_INTROS);
    expect(continents).toHaveLength(6);
    for (const continent of continents) {
      const route = continentPagePath(continent);
      const own = sections.find((entry) => entry.route === route);
      expect(own, route).toBeTruthy();
      expect(ROUTE_SITEMAP_META[route], route).toEqual({ lastmod: CONTINENT_INTROS_WRITTEN });
      expect(entries.find((entry) => entry.route === route).lastmod, route).toBe(laterDay(own.lastmod, CONTINENT_INTROS_WRITTEN));
    }
    expect(CONTINENT_INTROS_WRITTEN).toMatch(DAY);
    expect(CONTINENT_INTROS_WRITTEN <= today).toBe(true);
    // Antarctica's guide is its page, with no introduction of its own
    expect(ROUTE_SITEMAP_META[continentPagePath('antarctica')]).toBeUndefined();
  });

  it('takes the latest of some days', () => {
    expect(laterDay('2026-11-16', undefined, '2026-12-19', null)).toBe('2026-12-19');
    expect(laterDay(undefined)).toBeUndefined();
  });
});
