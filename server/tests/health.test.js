// /health (server.js): the uptime monitor's check, which also fails when the database
// can't be reached, and never says why in its public reply.
import { afterEach, describe, expect, it, vi } from 'vitest';
import request from 'supertest';
// No DB writes from the app under test
vi.mock('../src/event/events.js', async (importOriginal) => ({
  ...(await importOriginal()),
  createAppEvent: vi.fn(async () => ({})),
}));
// App under test (placeholder auth and origin settings on the command line)
const { default: app } = await import('../src/server.js');
const { default: prisma } = await import('../src/prisma.js');

afterEach(() => vi.restoreAllMocks());

describe('/health', () => {
  it('answers ok when the database answers', async () => {
    const query = vi.spyOn(prisma, '$queryRaw').mockResolvedValue([{ '?column?': 1 }]);
    const res = await request(app).get('/health');
    expect(query).toHaveBeenCalledOnce();
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ ok: true, db: 'ok' });
    expect(res.headers['cache-control']).toBe('no-store');
  });

  it('answers 503 when the database can’t be reached, without the reason', async () => {
    vi.spyOn(prisma, '$queryRaw').mockRejectedValue(new Error('password authentication failed for user "secret-user"'));
    const logged = vi.spyOn(console, 'error').mockImplementation(() => {});
    const res = await request(app).get('/health');
    expect(res.status).toBe(503);
    expect(res.body).toEqual({ ok: false, db: 'unreachable' });
    expect(res.headers['cache-control']).toBe('no-store');
    expect(JSON.stringify(res.body)).not.toMatch(/secret-user/);
    expect(logged).toHaveBeenCalledWith('[HEALTH] database check failed:', expect.stringMatching(/secret-user/));
  });
});
