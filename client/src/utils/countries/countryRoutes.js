// The addresses a set of country pages makes: /travel, a page per continent with guides and
// one per guide, or none at all (no index without a page to list). Each page is
// `{ slug, continentSlug }` (the continent's address word, utils/countries/continents.js, set
// by scripts/country-pages.mjs). Pure and tiny: App.jsx's eager bundle and the build scripts
// both use it.
import { OLD_COUNTRIES_PAGE_URL, TRAVEL_PAGE_URL, continentPagePath, countryGuidePath } from '../constants/routes.js';

// The section, named one way in the nav, the footer link, the breadcrumbs and since 26 Dec
// 2026 the index page's own h1 too: "Travel" (3 Dec 2026, the user's wish)
export const COUNTRIES_SECTION = { name: 'Travel', href: TRAVEL_PAGE_URL };

/** A guide's address: /travel/<continent>/<slug>, or /travel/antarctica for Antarctica's. */
export const guidePathOf = (page) => countryGuidePath(page.continentSlug, page.slug);

/** The continents with a page of their own, A–Z by address: each with a guide, but one whose only guide is the continent itself. */
export const continentsWithPages = (pages) =>
  [...new Set(pages.filter((page) => page.slug !== page.continentSlug).map((page) => page.continentSlug))].sort();

export const countryRoutesFor = (pages) =>
  pages.length ? [TRAVEL_PAGE_URL, ...continentsWithPages(pages).map(continentPagePath), ...pages.map(guidePathOf)] : [];

/** Each guide's old address (/countries/<slug>, until 26 Dec 2026) sent on to its new one: `{ from, to }`, as MOVED_PAGES. */
export const countryGuideMoves = (pages) => pages.map((page) => ({ from: `${OLD_COUNTRIES_PAGE_URL}/${page.slug}`, to: guidePathOf(page) }));

/**
 * A guide's breadcrumb trail (26 Dec 2026): Travel › Europe › France, or Travel › Antarctica for
 * a guide that is its continent. `page`: `{ slug, name, continentSlug, continentName }`, as a
 * guide page's data has it (scripts/country-pages.mjs).
 */
export const guideTrail = (page) => [
  COUNTRIES_SECTION,
  ...(page.slug === page.continentSlug ? [] : [{ name: page.continentName, href: continentPagePath(page.continentSlug) }]),
  { name: page.name, href: guidePathOf(page) },
];

/**
 * The continents a set of the index's rows covers, A–Z by name (/travel's cards; 26 Dec 2026):
 * `{ slug, name, count, path }` each, `count` its guides, `path` its page (for Antarctica, its
 * guide, at the same address). Rows: `{ continent, continentSlug }` (scripts/country-pages.mjs).
 */
export function continentsOf(rows) {
  const continents = new Map();
  for (const row of rows) {
    const known = continents.get(row.continentSlug);
    if (known) known.count += 1;
    else continents.set(row.continentSlug, { slug: row.continentSlug, name: row.continent, count: 1, path: continentPagePath(row.continentSlug) });
  }
  return [...continents.values()].sort((a, b) => a.name.localeCompare(b.name));
}
