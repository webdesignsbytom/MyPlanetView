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
