import { describe, it, expect, vi } from 'vitest';
import request from 'supertest';
// No DB writes from the handler under test
const createAppEvent = vi.fn(async () => ({}));
vi.mock('../src/event/events.js', async (importOriginal) => ({
  ...(await importOriginal()),
  createAppEvent,
}));
// App under test
const { default: app } = await import('../src/server.js');

describe('global error handler', () => {
  it('answers malformed JSON with a 400 message, not a 500', async () => {
    const res = await request(app)
      .post('/api/contact/create-new-contact-form')
      .set('Content-Type', 'application/json')
      .send('{"firstName": ');

    expect(res.status).toBe(400);
    expect(res.body).toEqual({ status: 'fail', message: expect.any(String) });
    expect(createAppEvent).not.toHaveBeenCalledWith(expect.objectContaining({ level: 'CRITICAL' }));
  });

  it('answers an oversized body with 413', async () => {
    const res = await request(app)
      .post('/api/contact/create-new-contact-form')
      .set('Content-Type', 'application/json')
      .send(JSON.stringify({ message: 'x'.repeat(2_100_000) }));

    expect(res.status).toBe(413);
    expect(res.body.message).toMatch(/too large/i);
  });

  // Audit 2 (22 Dec 2026), S5: the open routes take 100 KB, the imports 2 MB
  it('refuses a 150 KB body on the contact form, but reads one on the Polarsteps import', async () => {
    const body = JSON.stringify({ message: 'x'.repeat(150_000) });
    const contact = await request(app).post('/api/contact/create-new-contact-form').set('Content-Type', 'application/json').send(body);
    expect(contact.status).toBe(413);
    // Read, then refused for having no session: not for its size
    const imported = await request(app).post('/api/maps/map-1/imports/polarsteps').set('Content-Type', 'application/json').send(body);
    expect(imported.status).not.toBe(413);
  });

  it('answers unknown API paths with a JSON message', async () => {
    const res = await request(app).get('/api/no-such-route').set('Accept', 'application/json');
    expect(res.status).toBe(404);
    expect(res.body).toEqual({ status: 'fail', message: '404 Not Found' });
  });

  // Audit 2 (22 Dec 2026), B3: the site's Axios sends Accept: application/json, text/plain, */*
  it('answers an unknown API path with JSON even when the request accepts anything', async () => {
    const res = await request(app).get('/api/no-such-route').set('Accept', 'application/json, text/plain, */*');
    expect(res.status).toBe(404);
    expect(res.headers['content-type']).toMatch(/json/);
    expect(res.body).toEqual({ status: 'fail', message: '404 Not Found' });
  });

  it('keeps the HTML page for an unknown address outside the API', async () => {
    const res = await request(app).get('/no-such-page').set('Accept', 'text/html');
    expect(res.status).toBe(404);
    expect(res.headers['content-type']).toMatch(/html/);
  });

  it('marks every response noindex', async () => {
    const res = await request(app).get('/health');
    expect(res.headers['x-robots-tag']).toBe('noindex, nofollow');
  });
});
