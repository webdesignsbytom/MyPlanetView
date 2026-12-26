// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { blockedPrefixes, robotsPreviewAgents, robotsTxt } from '../../../scripts/lib/robotsTxt.mjs';
import {
  CLIENT_ONLY_ROUTE_PREFIXES,
  PUBLIC_STATIC_ROUTES,
  ROBOTS_BLOCKED_PATHS,
  ROBOTS_CRAWLED_PAGES,
} from '@/utils/constants/routes';
import { LINK_PREVIEW_BOTS, LINK_PREVIEW_PREFIXES } from '@/utils/seo/linkPreviewBots';

// robots.txt (19 Dec 2026, the SEO review, docs/seo/reports/2026-12-19.md): the pages the public
// pages link to are open, so Google reads their noindex; secret and private pages stay blocked;
// offer links are blocked; the chat apps' preview bots may read the share links' pages.

const text = robotsTxt({
  origin: 'https://myplanetview.me',
  blocked: blockedPrefixes({
    clientOnly: CLIENT_ONLY_ROUTE_PREFIXES,
    crawled: ROBOTS_CRAWLED_PAGES,
    open: PUBLIC_STATIC_ROUTES,
    extra: ROBOTS_BLOCKED_PATHS,
  }),
  previewAgents: robotsPreviewAgents(LINK_PREVIEW_BOTS),
  previewPaths: LINK_PREVIEW_PREFIXES,
});

// A reader of robots.txt as Google's specification (RFC 9309) has it: the group naming the bot,
// else `*`; in it the longest matching rule, Allow winning a tie
function groupsOf(file) {
  const groups = [];
  let current = null;
  let lastWasAgent = false;
  for (const raw of file.split('\n')) {
    const line = raw.replace(/#.*/, '').trim();
    const [, field, value] = line.match(/^([A-Za-z-]+):\s*(.*)$/) || [];
    if (!field) continue;
    const key = field.toLowerCase();
    if (key === 'user-agent') {
      if (!lastWasAgent) groups.push((current = { agents: [], rules: [] }));
      current.agents.push(value.toLowerCase());
      lastWasAgent = true;
    } else {
      lastWasAgent = false;
      if ((key === 'allow' || key === 'disallow') && current && value) current.rules.push({ allow: key === 'allow', path: value });
    }
  }
  return groups;
}

const GROUPS = groupsOf(text);
function allowed(agent, path) {
  const group = GROUPS.find((g) => g.agents.includes(agent.toLowerCase())) || GROUPS.find((g) => g.agents.includes('*'));
  const matches = group.rules.filter((rule) => path.startsWith(rule.path));
  if (!matches.length) return true;
  const longest = Math.max(...matches.map((rule) => rule.path.length));
  return matches.some((rule) => rule.path.length === longest && rule.allow);
}

const SEARCH = ['Googlebot', 'bingbot', 'OAI-SearchBot', 'GPTBot', 'ClaudeBot', 'PerplexityBot'];
const PREVIEWS = ['Twitterbot', 'LinkedInBot', 'facebookexternalhit', 'Slackbot-LinkExpanding', 'Pinterestbot'];

const PUBLIC = [...PUBLIC_STATIC_ROUTES, '/travel/europe/france', '/where-to-go/june'];
const SHARE_LINKS = [
  '/shared/ABCD-EFGH-JKMN',
  '/show/ABCD-EFGH-JKMN',
  '/postcard/ABCD-EFGH-JKMN',
  '/guess/ABCD-EFGH-JKMN',
  '/challenges/join/ABCD-EFGH-JKMN',
  '/travel-showdown/join/ABCD-EFGH-JKMN',
];
const PRIVATE = [
  '/admin',
  '/map',
  '/maps/1b2c',
  '/maps/1b2c/passport',
  '/passport',
  '/bucket-list',
  '/trips/1b2c',
  '/welcome',
  '/invite/token',
  '/reset-password/token',
  '/verify-email-address/token',
  '/gift/ABCD-EFGH-JKMN',
  '/unsubscribe',
  '/challenges',
  '/travel-showdown',
  '/embed/ABCD-EFGH-JKMN',
];
// A share link's own pages (its passport): never crawled for search. A preview bot may read one,
// as it only ever fetches a link someone pasted, and it gets the site's own head there
const SHARE_SUB_PAGES = ['/shared/ABCD-EFGH-JKMN/passport'];

describe('robots.txt', () => {
  it('lets every crawler read the public pages', () => {
    for (const agent of [...SEARCH, ...PREVIEWS]) {
      for (const path of PUBLIC) expect(allowed(agent, path), `${agent} ${path}`).toBe(true);
    }
  });

  it('opens the browser-only pages the public pages link to, so their noindex can be read', () => {
    expect(ROBOTS_CRAWLED_PAGES).toEqual(expect.arrayContaining(['/login', '/sign-up', '/shop', '/credits', '/gifts', '/account', '/import']));
    for (const agent of SEARCH) {
      for (const path of [...ROBOTS_CRAWLED_PAGES, '/shop/poster']) expect(allowed(agent, path), `${agent} ${path}`).toBe(true);
    }
  });

  it('keeps the private pages and every address with a secret blocked, from every bot', () => {
    for (const agent of [...SEARCH, ...PREVIEWS]) {
      for (const path of PRIVATE) expect(allowed(agent, path), `${agent} ${path}`).toBe(false);
    }
    for (const agent of SEARCH) {
      for (const path of [...SHARE_LINKS, ...SHARE_SUB_PAGES]) expect(allowed(agent, path), `${agent} ${path}`).toBe(false);
    }
  });

  it('lets the preview bots read a share link’s page, for its title and picture', () => {
    for (const agent of PREVIEWS) {
      for (const path of SHARE_LINKS) expect(allowed(agent, path), `${agent} ${path}`).toBe(true);
    }
    // Every bot the hosts send to the preview page has the group
    for (const word of LINK_PREVIEW_BOTS) expect(GROUPS[1].agents).toContain(word.toLowerCase());
  });

  it('keeps offer links out of the crawl', () => {
    for (const agent of [...SEARCH, ...PREVIEWS]) expect(allowed(agent, '/go/0f1e2d3c?p=COUNTRY_PAGE'), agent).toBe(false);
  });

  it('ends a blocked prefix in a slash where it would also catch an open page', () => {
    expect(blockedPrefixes({ clientOnly: ['/gift', '/maps'], crawled: ['/gifts'], open: ['/about'] })).toEqual(['/gift/', '/maps']);
    expect(blockedPrefixes({ clientOnly: ['/login', '/admin'], crawled: ['/login'], open: [], extra: ['/go/'] })).toEqual(['/admin', '/go/']);
  });

  it('names the sitemap on the real domain', () => {
    expect(text).toMatch(/\nSitemap: https:\/\/myplanetview\.me\/sitemap\.xml\n$/);
  });
});
