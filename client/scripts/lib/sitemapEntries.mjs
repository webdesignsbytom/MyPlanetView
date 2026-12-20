// The sitemap's entries, pure (scripts/generate-sitemap.mjs writes the file; tested in
// tests/unit/scripts/sitemapEntries.test.js). Each `lastmod` is the day the page's writing last
// changed (playbook S2): a fixed page's from ROUTE_SITEMAP_META, a guide's its last check, a month
// page's the newest of its check and its guides'. A page listed in a section that also has a date
// of its own (the guides' index, with writing of its own: 19 Dec 2026, the SEO review) takes the
// later of the two.

/** The latest of some YYYY-MM-DD days (they sort as text), or undefined with none. */
export const laterDay = (...days) => days.filter(Boolean).sort().at(-1);

/**
 * `staticRoutes` (PUBLIC_STATIC_ROUTES) dated by `meta` (ROUTE_SITEMAP_META), then each section's
 * `{ route, lastmod }` entries (the guides', the month pages'), each made later by its own date.
 */
export function sitemapEntries({ staticRoutes, meta = {}, sections = [] }) {
  return [
    ...staticRoutes.map((route) => ({ route, lastmod: meta[route]?.lastmod })),
    ...sections.flat().map(({ route, lastmod }) => ({ route, lastmod: laterDay(lastmod, meta[route]?.lastmod) })),
  ];
}
