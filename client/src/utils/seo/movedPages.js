// The hosts' permanent redirects for pages that moved (MOVED_PAGES and MOVED_APP_PAGES in
// routes.js), which scripts/prerender.mjs writes into the build's _redirects (Netlify) and
// .htaccess (Apache). A move is a 301, so search engines carry the old address's standing over to
// the new one (the SEO playbook's U2 and U4), and links sent before still open. A public page
// moves alone; a browser-only page moves with every page under it (`under`). Pure, and free of
// the @ alias: the build's scripts import it.
import { MOVED_APP_PAGES, MOVED_PAGES } from '../constants/routes.js';

const escapeRegex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

/** Every move: the public pages alone, then the browser-only ones with what's under them. */
export const ALL_MOVES = Object.freeze([...MOVED_PAGES, ...MOVED_APP_PAGES.map((move) => ({ ...move, under: true }))]);

/**
 * Netlify's lines (the query string goes along):
 *   /daily  /daily-landmark-game  301
 *   /vs  /travel-showdown  301
 *   /vs/*  /travel-showdown/:splat  301
 */
export const netlifyMoveRules = (moved = ALL_MOVES) =>
  moved.flatMap(({ from, to, under }) => [`${from}  ${to}  301`, ...(under ? [`${from}/*  ${to}/:splat  301`] : [])]);

/**
 * Apache's rules, the old address with or without its slash; Apache keeps the query string.
 *   RewriteRule ^daily/?$ /daily-landmark-game [R=301,L]
 *   RewriteRule ^vs(/.*)?$ /travel-showdown$1 [R=301,L]
 */
export const htaccessMoveRules = (moved = ALL_MOVES) =>
  moved
    .map(({ from, to, under }) => {
      const old = escapeRegex(from.replace(/^\//, ''));
      return under ? `RewriteRule ^${old}(/.*)?$ ${to}$1 [R=301,L]` : `RewriteRule ^${old}/?$ ${to} [R=301,L]`;
    })
    .join('\n  ');
