// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  LINK_PREVIEW_BOTS,
  LINK_PREVIEW_PREFIXES,
  htaccessPreviewRules,
  isLinkPreviewBot,
  isLinkPreviewPath,
  linkPreviewApiOrigin,
  previewPageAddress,
} from '@/utils/seo/linkPreviewBots';
import { API_URL } from '@/utils/constants/constants';
import { parsePreviewPath } from '../../../../../server/src/utils/linkPreviews.js';
import { config as edgeConfig } from '../../../../netlify/edge-functions/link-preview.js';

const CODE = 'K7QX-M2PA-9RTW';

// The User-Agents the apps really send, as their documentation and logs show them
const BOTS = {
  facebook: 'facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)',
  iMessage: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_11_1) AppleWebKit/601.2.4 (KHTML, like Gecko) Version/9.0.1 Safari/601.2.4 facebookexternalhit/1.1 Facebot Twitterbot/1.0',
  whatsApp: 'WhatsApp/2.23.20.0 A',
  telegram: 'TelegramBot (like TwitterBot)',
  slack: 'Slackbot-LinkExpanding 1.0 (+https://api.slack.com/robots)',
  discord: 'Mozilla/5.0 (compatible; Discordbot/2.0; +https://discordapp.com)',
  linkedIn: 'LinkedInBot/1.0 (compatible; Mozilla/5.0; Apache-HttpClient +http://www.linkedin.com)',
  x: 'Twitterbot/1.0',
  snapchat: 'Mozilla/5.0 (compatible; Snap URL Preview Service; bot; snapchat; https://developers.snap.com/robots)',
  bluesky: 'Mozilla/5.0 (compatible; Bluesky Cardyb/1.1; +mailto:support@bsky.app)',
};
const PEOPLE = {
  chrome: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
  iPhone: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1',
  // Facebook's own in-app browser is a person, not its preview bot
  facebookApp: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 [FBAN/FBIOS;FBAV/490.0.0.39.106]',
};

describe('which visitors are preview bots', () => {
  it('every app’s bot', () => {
    for (const [app, userAgent] of Object.entries(BOTS)) expect(isLinkPreviewBot(userAgent), app).toBe(true);
  });

  it('never a person’s browser, or no User-Agent', () => {
    for (const [browser, userAgent] of Object.entries(PEOPLE)) expect(isLinkPreviewBot(userAgent), browser).toBe(false);
    expect(isLinkPreviewBot(null)).toBe(false);
    expect(isLinkPreviewBot('')).toBe(false);
  });

  it('no word has a space, which Apache’s rule can’t hold', () => {
    for (const word of LINK_PREVIEW_BOTS) expect(word).not.toMatch(/\s/);
  });
});

describe('which pages have a preview', () => {
  it('a share link and the join, slideshow, postcard and game links, not their own pages', () => {
    for (const path of [`/shared/${CODE}`, `/shared/${CODE}/`, `/challenges/join/${CODE}`, `/travel-showdown/join/${CODE}`, `/show/${CODE}`, `/postcard/${CODE}`, `/guess/${CODE}`]) {
      expect(isLinkPreviewPath(path), path).toBe(true);
    }
    for (const path of ['/', '/map', `/shared/${CODE}/passport`, `/invite/${CODE}`, `/gift/${CODE}`, '/shared/', '/challenges/abc']) {
      expect(isLinkPreviewPath(path), path).toBe(false);
    }
  });

  it('are the pages the server makes previews for', () => {
    for (const prefix of LINK_PREVIEW_PREFIXES) expect(parsePreviewPath(`/${prefix}/${CODE}`), prefix).not.toBeNull();
  });

  it('are the pages the Netlify edge function runs on', () => {
    expect(edgeConfig.path).toEqual(LINK_PREVIEW_PREFIXES.map((prefix) => `/${prefix}/*`));
  });

  it('asks the API by the page’s address', () => {
    expect(previewPageAddress('https://api.example/', `/shared/${CODE}`)).toBe(`https://api.example/api/previews/page?path=%2Fshared%2F${CODE}`);
  });
});

describe('Apache’s rule', () => {
  const rules = htaccessPreviewRules('link-preview.php');
  const [, condition, rule] = rules.split('\n  ');
  // The patterns as Apache reads them (PCRE, which reads these as JavaScript does)
  const userAgents = new RegExp(/^RewriteCond %\{HTTP_USER_AGENT\} (\S+) \[NC\]$/.exec(condition)[1], 'i');
  const [, pathPattern, target] = /^RewriteRule (\S+) (\S+) \[L\]$/.exec(rule);
  const paths = new RegExp(pathPattern);

  it('sends a preview bot on a page with a preview to the PHP file', () => {
    expect(target).toBe('/link-preview.php');
    for (const userAgent of Object.values(BOTS)) expect(userAgents.test(userAgent)).toBe(true);
    for (const userAgent of Object.values(PEOPLE)) expect(userAgents.test(userAgent)).toBe(false);
    // .htaccess matches the path without its first slash
    expect(paths.test(`shared/${CODE}`)).toBe(true);
    expect(paths.test(`challenges/join/${CODE}`)).toBe(true);
    expect(paths.test(`shared/${CODE}/passport`)).toBe(false);
    expect(paths.test('map')).toBe(false);
  });
});

describe('the API link-preview.php asks (scripts/prerender.mjs)', () => {
  it('is the build’s VITE_API_URL, as its origin', () => {
    expect(linkPreviewApiOrigin('https://api.myplanetview.me/', API_URL)).toBe('https://api.myplanetview.me');
    expect(linkPreviewApiOrigin('https://api.example.test/some/path', API_URL)).toBe('https://api.example.test');
  });

  it('is the API’s own address on the site’s domain when the build has none, or a bad one', () => {
    expect(API_URL).toBe('https://api.myplanetview.me');
    expect(linkPreviewApiOrigin(undefined, API_URL)).toBe('https://api.myplanetview.me');
    expect(linkPreviewApiOrigin('', API_URL)).toBe('https://api.myplanetview.me');
    expect(linkPreviewApiOrigin('not an address', API_URL)).toBe('https://api.myplanetview.me');
  });

  it('never carries a quote into the PHP string, or a slash on the end', () => {
    expect(linkPreviewApiOrigin(undefined, "https://api.example.test/'x'/")).toBe('https://api.example.test/x');
  });
});
