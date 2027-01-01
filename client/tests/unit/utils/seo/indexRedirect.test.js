// @vitest-environment node
import fs from 'node:fs';
import { describe, expect, it } from 'vitest';

// Audit 2 (22 Dec 2026), E1: /index.html asked for by name answers 301 to /, on the request line
// only, so the internal rewrites to index.html keep working (SEO review, 19 Dec 2026)
const HTACCESS = fs.readFileSync(new URL('../../../../public/.htaccess', import.meta.url), 'utf8');

describe('the /index.html redirect in .htaccess', () => {
  const lines = HTACCESS.split(/\r?\n/).map((line) => line.trim());
  const condition = lines.find((line) => line.startsWith('RewriteCond %{THE_REQUEST}') && line.includes('index'));
  const ruleAt = lines.indexOf('RewriteRule ^index\\.html$ / [R=301,L]');

  it('is a permanent redirect to /, before index.html is let through', () => {
    expect(ruleAt).toBeGreaterThan(-1);
    expect(lines[ruleAt - 1]).toBe(condition);
    expect(ruleAt).toBeLessThan(lines.indexOf('RewriteRule ^(index|404|app-shell)\\.html$ - [L]'));
  });

  it('matches a request for /index.html, with or without a query, and nothing else', () => {
    // Apache's pattern, as JavaScript reads it (no case: [NC])
    const pattern = new RegExp(condition.split(' ')[2], 'i');
    expect(pattern.test('GET /index.html HTTP/1.1')).toBe(true);
    expect(pattern.test('GET /index.html?utm=x HTTP/1.1')).toBe(true);
    expect(pattern.test('GET //INDEX.HTML HTTP/1.1')).toBe(true);
    expect(pattern.test('GET / HTTP/1.1')).toBe(false);
    expect(pattern.test('GET /about HTTP/1.1')).toBe(false);
    expect(pattern.test('GET /index.htmlx HTTP/1.1')).toBe(false);
    expect(pattern.test('GET /countries/index.html HTTP/1.1')).toBe(false);
  });
});

// The SEO review of 26 Dec 2026, section 2.6: any other page asked for by its file name answers
// 301 to its address, on the request line only, and never for a search engine's verification file
describe('the /<page>.html redirect in .htaccess', () => {
  const lines = HTACCESS.split(/\r?\n/).map((line) => line.trim());
  const ruleAt = lines.indexOf('RewriteRule ^(.+)\\.html$ /$1 [R=301,L]');
  const [request, notVerification, exists] = lines.slice(ruleAt - 3, ruleAt);
  const apache = (condition) => new RegExp(condition.split(' ')[2].replace(/^!/, ''), 'i');

  it('comes after the home page and the shells are let through, before the page rules', () => {
    expect(ruleAt).toBeGreaterThan(lines.indexOf('RewriteRule ^(index|404|app-shell)\\.html$ - [L]'));
    expect(ruleAt).toBeLessThan(lines.indexOf('RewriteRule ^(.+)$ /$1.html [L]'));
    expect(request.startsWith('RewriteCond %{THE_REQUEST} ')).toBe(true);
    expect(notVerification.startsWith('RewriteCond %{REQUEST_URI} !')).toBe(true);
    expect(exists).toBe('RewriteCond %{REQUEST_FILENAME} -f');
  });

  it('matches a page asked for by its file name, with or without a query, and nothing else', () => {
    const pattern = apache(request);
    for (const line of ['GET /about.html HTTP/1.1', 'GET /countries/japan.html?utm=x HTTP/1.1', 'HEAD /FAQ.HTML HTTP/1.1']) {
      expect(pattern.test(line), line).toBe(true);
    }
    // The page's own address (rewritten to its file inside the server: the request line keeps it)
    for (const line of ['GET /about HTTP/1.1', 'GET /countries/japan HTTP/1.1', 'GET /about.htmlx HTTP/1.1', 'GET /a?b=c.html HTTP/1.1']) {
      expect(pattern.test(line), line).toBe(false);
    }
  });

  it('leaves search engines’ verification files where they are', () => {
    const verification = apache(notVerification);
    for (const file of ['/google1a2b3c4d5e6f7a8b.html', '/yandex_0123abcd.html', '/pinterest-0a1b2c.html']) expect(verification.test(file), file).toBe(true);
    for (const file of ['/about.html', '/travel/asia/japan.html', '/googlefoo/x.html']) expect(verification.test(file), file).toBe(false);
  });
});
