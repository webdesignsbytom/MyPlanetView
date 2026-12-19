import { writeFile } from 'node:fs/promises';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { resolve, dirname } from 'node:path';
import { FULL_BUSINESS_URL as SITE_ORIGIN } from '../src/utils/constants/constants.js';
import { blockedPrefixes, robotsPreviewAgents, robotsTxt } from './lib/robotsTxt.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname  = dirname(__filename);

// Every browser-only page is disallowed: the same list the hosts' rewrites use
// (CLIENT_ONLY_ROUTE_PREFIXES), so a new private page can't be missed here, but for the ones the
// public pages link to (ROBOTS_CRAWLED_PAGES: sign-in, the shop, the credits…), whose noindex
// Google must be able to read. Offer links are disallowed too, and the chat apps' preview bots may
// read the share links' pages (scripts/lib/robotsTxt.mjs; 19 Dec 2026, the SEO review).
const routesFile = resolve(__dirname, '../src/utils/constants/routes.js');
const previewFile = resolve(__dirname, '../src/utils/seo/linkPreviewBots.js');
const { CLIENT_ONLY_ROUTE_PREFIXES, PUBLIC_STATIC_ROUTES, ROBOTS_BLOCKED_PATHS, ROBOTS_CRAWLED_PAGES } = await import(
  pathToFileURL(routesFile).href
);
const { LINK_PREVIEW_BOTS, LINK_PREVIEW_PREFIXES } = await import(pathToFileURL(previewFile).href);

const txt = robotsTxt({
  origin: SITE_ORIGIN,
  blocked: blockedPrefixes({
    clientOnly: CLIENT_ONLY_ROUTE_PREFIXES,
    crawled: ROBOTS_CRAWLED_PAGES,
    open: PUBLIC_STATIC_ROUTES,
    extra: ROBOTS_BLOCKED_PATHS,
  }),
  previewAgents: robotsPreviewAgents(LINK_PREVIEW_BOTS),
  previewPaths: LINK_PREVIEW_PREFIXES,
});

await writeFile(resolve(__dirname, '../dist/robots.txt'), txt, 'utf8');
console.log('✅ robots.txt generated at dist/robots.txt');
