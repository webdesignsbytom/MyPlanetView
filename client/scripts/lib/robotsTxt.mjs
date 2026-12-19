// robots.txt's rules, pure (scripts/generate-robots.mjs writes the file; tested in
// tests/unit/scripts/robotsTxt.test.js). 19 Dec 2026, the SEO review (docs/seo/reports/2026-12-19.md):
// - every browser-only page is blocked but the ones the public pages link to
//   (ROBOTS_CRAWLED_PAGES), which Google must be able to read to see their noindex (playbook S5);
// - offer links (`/go/`) are blocked, so crawlers neither count as clicks nor go on to partners;
// - the chat apps' preview bots get a group of their own that also lets them read the share
//   links' pages (LINK_PREVIEW_PREFIXES): X's, LinkedIn's, Slack's, Pinterest's and Facebook's
//   bots obey robots.txt, and a blocked page gets no preview. A named group replaces `*` for
//   that bot, so it repeats every other rule.

/**
 * The preview bots as robots.txt names them: the edge function's words (LINK_PREVIEW_BOTS) plus
 * the full names of the two whose word is only the start of it. Harmless for a bot that never
 * reads robots.txt.
 */
export const robotsPreviewAgents = (previewBots) => [...new Set([...previewBots, 'Pinterestbot', 'Slackbot-LinkExpanding'])];

/**
 * The prefixes to block: the browser-only pages but the crawled ones, plus `extra`. A prefix that
 * would also catch an open page (`/gift` catches `/gifts`) ends in a slash instead.
 */
export function blockedPrefixes({ clientOnly, crawled, open, extra = [] }) {
  const openPages = [...crawled, ...open];
  const prefixes = clientOnly
    .filter((path) => !crawled.includes(path))
    .map((path) => (openPages.some((page) => page !== path && page.startsWith(path)) ? `${path}/` : path));
  return [...new Set([...prefixes, ...extra])];
}

/** The file's text. `previewPaths` are LINK_PREVIEW_PREFIXES ('shared', 'challenges/join'…). */
export function robotsTxt({ origin, blocked, previewAgents, previewPaths }) {
  const disallow = blocked.map((path) => `Disallow: ${path}`).join('\n');
  const allowPreviews = previewPaths.map((path) => `Allow: /${path}/`).join('\n');
  return `# https://www.robotstxt.org/robotstxt.html
# Generated at build time by scripts/generate-robots.mjs: do not edit dist/robots.txt directly.

User-agent: *
Allow: /

${disallow}

# Link previews: the chat apps' bots may read a share link's page, for its title and picture
${previewAgents.map((agent) => `User-agent: ${agent}`).join('\n')}
Allow: /
${allowPreviews}

${disallow}

Sitemap: ${origin.replace(/\/$/, '')}/sitemap.xml
`;
}
