// Link previews (docs/API.md "Link previews"; docs/FEATURE-PLAN.md "Sharing links"; 29 Nov 2026,
// the user's wish): a share link pasted into a chat shows its own title and picture. Chat apps and
// social sites fetch the page with a bot that reads its og: tags and never runs its code, so the
// site's host sends only those bots, on only the share links' pages, to the API's preview page:
// netlify/edge-functions/link-preview.js on Netlify, and on Apache the .htaccess rule and
// link-preview.php that scripts/prerender.mjs writes. Everyone else gets the site as ever. One
// list for both; the server knows the same pages (server/src/utils/linkPreviews.js, compared by
// tests/unit/utils/seo/linkPreviewBots.test.js).

/**
 * Words in the preview bots' User-Agents, matched without case: Facebook's and Messenger's
 * (`facebookexternalhit`, `Facebot`, which iMessage sends too), X's, WhatsApp's (Signal sends
 * it too), Telegram's, Slack's, Discord's, LinkedIn's, Pinterest's, Skype's, Reddit's,
 * Snapchat's, Viber's, Mastodon's, Bluesky's (`Cardyb`), and the embed services'. None has a
 * space, as Apache's rule can't hold one.
 */
export const LINK_PREVIEW_BOTS = Object.freeze([
  'facebookexternalhit',
  'Facebot',
  'Twitterbot',
  'WhatsApp',
  'TelegramBot',
  'Slackbot',
  'Discordbot',
  'LinkedInBot',
  'Pinterest',
  'SkypeUriPreview',
  'redditbot',
  'snapchat',
  'Viber',
  'Mastodon',
  'Cardyb',
  'Embedly',
  'Iframely',
  'vkShare',
]);

/** The pages with a preview: a share link and the join, slideshow, postcard and game links. */
export const LINK_PREVIEW_PREFIXES = Object.freeze(['shared', 'challenges/join', 'travel-showdown/join', 'show', 'postcard', 'guess']);

const escapeRegex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const BOT_PATTERN = new RegExp(LINK_PREVIEW_BOTS.map(escapeRegex).join('|'), 'i');
const PATH_PATTERN = new RegExp(`^/(?:${LINK_PREVIEW_PREFIXES.map(escapeRegex).join('|')})/[^/]+/?$`);

/** Is this User-Agent a preview bot's? */
export const isLinkPreviewBot = (userAgent) => typeof userAgent === 'string' && BOT_PATTERN.test(userAgent);

/** Is this page one with a preview (`/shared/<code>`, not `/shared/<code>/passport`)? */
export const isLinkPreviewPath = (pathname) => typeof pathname === 'string' && PATH_PATTERN.test(pathname);

/**
 * The API that link-preview.php asks (scripts/prerender.mjs): the build's VITE_API_URL's origin,
 * else the API's own address (constants.js API_URL), never a quote (it's put in a PHP string).
 */
export function linkPreviewApiOrigin(apiUrl, fallback) {
  try {
    if (apiUrl) return new URL(apiUrl).origin.replace(/'/g, '');
  } catch {
    // not an address: the fallback
  }
  return String(fallback).replace(/\/+$/, '').replace(/'/g, '');
}

/** The API's preview page for a page (the API answers 404 when there's nothing to show). */
export const previewPageAddress = (apiOrigin, pathname) => `${apiOrigin.replace(/\/+$/, '')}/api/previews/page?path=${encodeURIComponent(pathname)}`;

/**
 * Apache's rule (written into .htaccess by scripts/prerender.mjs, before the browser-only
 * pages' own): a preview bot on a page with a preview runs `file`, which asks the API.
 */
export const htaccessPreviewRules = (file = 'link-preview.php') =>
  [
    '# Link previews: chat apps\' preview bots on a share link get its own title and picture',
    `RewriteCond %{HTTP_USER_AGENT} (${LINK_PREVIEW_BOTS.map(escapeRegex).join('|')}) [NC]`,
    `RewriteRule ^(?:${LINK_PREVIEW_PREFIXES.map(escapeRegex).join('|')})/[^/]+/?$ /${file} [L]`,
  ].join('\n  ');
