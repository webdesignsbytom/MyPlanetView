import { writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { resolve, dirname } from 'node:path';
import { FULL_BUSINESS_URL as SITE_ORIGIN } from '../src/utils/constants/constants.js';
import {
  PUBLIC_STATIC_ROUTES,
  ROUTE_SITEMAP_META,
} from '../src/utils/constants/routes.js';
// Country guides: checked ones only, with their continents' pages (none checked: no /travel either)
import { publishedCountrySitemap } from './country-pages.mjs';
// "Where to go in <month>": the checked months the checked guides fill
import { publishedMonthSitemap } from './month-pages.mjs';
import { sitemapEntries } from './lib/sitemapEntries.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname  = dirname(__filename);

// lastmod only when it's true (changefreq/priority are ignored by search engines)
const urlEntry = (loc, { lastmod } = {}) => `
  <url>
    <loc>${loc}</loc>${lastmod ? `\n    <lastmod>${lastmod}</lastmod>` : ''}
  </url>`;

const origin = SITE_ORIGIN.replace(/\/$/, '');

// Each page dated by the day its writing last changed (scripts/lib/sitemapEntries.mjs)
const entries = sitemapEntries({
  staticRoutes: PUBLIC_STATIC_ROUTES,
  meta: ROUTE_SITEMAP_META,
  sections: [publishedCountrySitemap(), publishedMonthSitemap()],
});

const urlsXml = entries.map(({ route, lastmod }) => urlEntry(`${origin}${route}`, { lastmod })).join('\n');

const xml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urlsXml}
</urlset>
`;

await writeFile(resolve(__dirname, '../dist/sitemap.xml'), xml, 'utf8');
console.log(`✅ sitemap.xml generated at dist/sitemap.xml (${entries.length} routes)`);
