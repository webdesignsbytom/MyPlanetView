// @vitest-environment node
import fs from 'node:fs';
import { describe, expect, it } from 'vitest';

// The security policy, in public/.htaccess (the site's host), with
// /embed/'s pages the only ones that may be framed. Since 26 Dec 2026 it names the real hosts: the API on api.myplanetview.me and
// the public bucket on media.myplanetview.me, and no longer the old API address or r2.dev.
const read = (path) => fs.readFileSync(new URL(path, import.meta.url), 'utf8');
const HTACCESS = read('../../../../public/.htaccess');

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

describe('the security policy', () => {
  it('lets no site frame a page, but anyone frame an /embed/ one', () => {
    expect(apachePolicy['frame-ancestors']).toBe("'none'");
    expect(HTACCESS).toContain('<If "%{THE_REQUEST} =~ m#^[A-Z]+ /embed/#">');
    expect(HTACCESS).toContain(`Header always edit Content-Security-Policy "frame-ancestors 'none'" "frame-ancestors *"`);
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

  it('allows only the account’s own R2 endpoint in the EU, never the whole R2 domain', () => {
    for (const name of ['connect-src', 'img-src', 'media-src']) {
      const r2 = apachePolicy[name].split(' ').filter((source) => source.includes('r2.cloudflarestorage.com'));
      expect(r2).toEqual(['https://1c93ab2900e834f373429eb18b1e24cb.eu.r2.cloudflarestorage.com']);
    }
    for (const sources of Object.values(apachePolicy)) {
      expect(sources).not.toMatch(/\*\.(eu\.)?r2\.cloudflarestorage\.com/);
    }
  });

  // Row 17 of docs/design/SECURITY-BASELINE.md (31 Dec 2026): no script made from a string (eval, new Function,
  // WebAssembly from bytes) in the policy, or in any other header the file sets or edits
  it('lets no script be made from a string: no unsafe-eval anywhere', () => {
    expect(apachePolicy['script-src']).toBeTruthy();
    for (const sources of Object.values(apachePolicy)) {
      expect(sources).not.toMatch(/unsafe-eval/);
    }
    expect(HTACCESS).not.toMatch(/unsafe-eval/);
  });
});
