// @vitest-environment node
import { afterEach, describe, expect, it, vi } from 'vitest';
import linkPreview from '../../../netlify/edge-functions/link-preview.js';

const CODE = 'K7QX-M2PA-9RTW';
const WHATSAPP = 'WhatsApp/2.23.20.0 A';
const CHROME = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36';
const SITE = new Response('the site', { status: 200 });

const run = (path, userAgent, method = 'GET') => {
  const context = { next: vi.fn(async () => SITE) };
  const request = new Request(`https://myplanetview.netlify.app${path}`, { method, headers: { 'user-agent': userAgent } });
  return { context, answer: linkPreview(request, context) };
};

afterEach(() => vi.unstubAllGlobals());

describe('the Netlify edge function', () => {
  it('answers a preview bot the API’s page for the link, asked at this site’s own /api', async () => {
    const fetch = vi.fn(async () => new Response('<html>preview</html>', { status: 200 }));
    vi.stubGlobal('fetch', fetch);
    const { context, answer } = run(`/shared/${CODE}`, WHATSAPP);
    const response = await answer;
    expect(fetch.mock.calls[0][0]).toBe(`https://myplanetview.netlify.app/api/previews/page?path=%2Fshared%2F${CODE}`);
    expect(await response.text()).toBe('<html>preview</html>');
    expect(response.headers.get('content-type')).toBe('text/html; charset=utf-8');
    expect(response.headers.get('x-robots-tag')).toBe('noindex');
    expect(context.next).not.toHaveBeenCalled();
  });

  it('leaves people, other pages and other methods to the site, asking nothing', async () => {
    const fetch = vi.fn();
    vi.stubGlobal('fetch', fetch);
    for (const [path, userAgent, method] of [
      [`/shared/${CODE}`, CHROME, 'GET'],
      [`/shared/${CODE}/passport`, WHATSAPP, 'GET'],
      [`/shared/${CODE}`, WHATSAPP, 'HEAD'],
    ]) {
      const { context, answer } = run(path, userAgent, method);
      expect(await answer).toBe(SITE);
      expect(context.next).toHaveBeenCalledOnce();
    }
    expect(fetch).not.toHaveBeenCalled();
  });

  it('falls back to the site when the API has no preview or can’t be reached', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response('No preview', { status: 404 })));
    expect(await run(`/challenges/join/${CODE}`, WHATSAPP).answer).toBe(SITE);
    vi.stubGlobal('fetch', vi.fn(async () => Promise.reject(new Error('down'))));
    expect(await run(`/guess/${CODE}`, WHATSAPP).answer).toBe(SITE);
  });
});
