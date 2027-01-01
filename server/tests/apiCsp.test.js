// The API's Content-Security-Policy (src/utils/constants/apiCsp.js; 31 Dec 2026, the audit's
// SEC-6): nothing may load, run or frame its JSON, and its two pages for people allow their
// inline styles and Google's font only. The link preview page has none of its own:
// tests/integration/linkPreviews.test.js
import { describe, expect, it } from 'vitest';
import request from 'supertest';

const { default: app } = await import('../src/server.js');
const { PAGE_CSP } = await import('../src/utils/constants/apiCsp.js');

describe('the API’s Content-Security-Policy', () => {
  it('allows nothing on a JSON reply', async () => {
    const res = await request(app).get('/api/no-such-route');
    expect(res.status).toBe(404);
    expect(res.headers['content-type']).toContain('application/json');
    expect(res.headers['content-security-policy']).toBe("default-src 'none';base-uri 'none';form-action 'none';frame-ancestors 'none'");
  });

  it('gives the status page and the 404 page their own, for their styles and font', async () => {
    const status = await request(app).get('/');
    expect(status.status).toBe(200);
    expect(status.headers['content-security-policy']).toBe(PAGE_CSP);
    const missing = await request(app).get('/no-such-page').set('Accept', 'text/html');
    expect(missing.status).toBe(404);
    expect(missing.headers['content-type']).toContain('text/html');
    expect(missing.headers['content-security-policy']).toBe(PAGE_CSP);
  });

  it('lets those pages load nothing but their styles, Google’s font and their own pictures', () => {
    expect(PAGE_CSP).toBe(
      "default-src 'none'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
    );
  });
});
