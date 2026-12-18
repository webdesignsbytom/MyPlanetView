// The hosts' permanent redirects for public pages that moved (MOVED_PAGES in routes.js), which
// scripts/prerender.mjs writes into the build's _redirects (Netlify) and .htaccess (Apache). A
// move is a 301, so search engines carry the old address's standing over to the new one (the
// SEO playbook's U2 and U4). Pure, and free of the @ alias: the build's scripts import it.
import { MOVED_PAGES } from '../constants/routes.js';

const escapeRegex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Netlify's lines: "/daily  /daily-landmark-game  301" (the query string goes along). */
export const netlifyMoveRules = (moved = MOVED_PAGES) => moved.map(({ from, to }) => `${from}  ${to}  301`);

/**
 * Apache's rules, the old address with or without its slash; Apache keeps the query string.
 *   RewriteRule ^daily/?$ /daily-landmark-game [R=301,L]
 */
export const htaccessMoveRules = (moved = MOVED_PAGES) =>
  moved.map(({ from, to }) => `RewriteRule ^${escapeRegex(from.replace(/^\//, ''))}/?$ ${to} [R=301,L]`).join('\n  ');
