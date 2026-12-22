// @vitest-environment node
import fs from 'node:fs';
import { describe, expect, it } from 'vitest';

// The security policy is written twice, in public/.htaccess (the live host) and netlify.toml (the
// test site, its pages and its /embed/ pages): the copies must stay the same, but for /embed/'s
// frame-ancestors. Audit 2 (22 Dec 2026), E3: the site's own subdomains are allowed ahead of the
// API's and the public bucket's move to them, so the switch can't block the site.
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

  it('lets the site reach its own subdomains for the API, images and videos', () => {
    for (const name of ['connect-src', 'img-src', 'media-src']) {
      expect(apachePolicy[name].split(' ')).toContain('https://*.myplanetview.me');
    }
  });
});
