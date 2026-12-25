// @vitest-environment node
import fs from 'node:fs';
import { describe, expect, it } from 'vitest';

// The security policy is written twice, in public/.htaccess (the live host) and netlify.toml (the
// test site, its pages and its /embed/ pages): the copies must stay the same, but for /embed/'s
// frame-ancestors. Since 26 Dec 2026 it names the real hosts: the API on api.myplanetview.me and
// the public bucket on media.myplanetview.me, and no longer the old API address or r2.dev.
const read = (path) => fs.readFileSync(new URL(path, import.meta.url), 'utf8');
const HTACCESS = read('../../../../public/.htaccess');
const NETLIFY = read('../../../../netlify.toml');

// { directive: 'sources' }, from a policy's text
const directives = (policy) =>
  Object.fromEntries(
    policy
      .split(';')
      .map((part) => part.trim().split(/\s+/))
      .filter(([name]) => name)
      .map(([name, ...sources]) => [name, sources.join(' ')]),
  );

const apachePolicy = directives(HTACCESS.match(/Header always set Content-Security-Policy "([^"]+)"/)[1].replace(/\\\r?\n/g, ' '));
const netlifyPolicies = [...NETLIFY.matchAll(/Content-Security-Policy = "([^"]+)"/g)].map((match) => directives(match[1]));

describe('the security policy', () => {
  it('is the same in .htaccess and in both of netlify.toml’s, but /embed/’s frame-ancestors', () => {
    expect(netlifyPolicies).toHaveLength(2);
    const [pages, embeds] = netlifyPolicies;
    expect(pages).toEqual(apachePolicy);
    expect({ ...embeds, 'frame-ancestors': 'none' }).toEqual({ ...apachePolicy, 'frame-ancestors': 'none' });
    expect(embeds['frame-ancestors']).toBe('*');
  });

  it('lets the site reach the API, and the public bucket for images, videos and fetch()', () => {
    expect(apachePolicy['connect-src'].split(' ')).toContain('https://api.myplanetview.me');
    for (const name of ['connect-src', 'img-src', 'media-src']) {
      expect(apachePolicy[name].split(' ')).toContain('https://media.myplanetview.me');
    }
  });

  it('names no old or wildcard host: the old API, r2.dev, or every subdomain', () => {
    for (const sources of Object.values(apachePolicy)) {
      expect(sources).not.toMatch(/vercel\.app|r2\.dev|\*\.myplanetview\.me/);
    }
  });

  it('allows the private bucket’s R2 endpoint in the EU only', () => {
    for (const name of ['connect-src', 'img-src']) {
      const r2 = apachePolicy[name].split(' ').filter((source) => source.includes('r2.cloudflarestorage.com'));
      expect(r2).toEqual(['https://*.eu.r2.cloudflarestorage.com']);
    }
  });
});
