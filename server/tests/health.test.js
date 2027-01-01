// /health (server.js): the uptime monitor's check, which also fails when the database
// can't be reached, and never says why in its public reply. And /health/daily-jobs, the second
// monitor's: whether both daily jobs have run in the last 26 hours (1 Jan 2027, the bug hunt).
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

describe('/health/daily-jobs', () => {
  const HOUR = 60 * 60 * 1000;
  const ran = (hoursAgo) => ({ cleanup: hoursAgo.cleanup, emails: hoursAgo.emails });
  const rows = (hoursAgo) =>
    Object.entries(ran(hoursAgo))
      .filter(([, hours]) => hours != null)
      .map(([job, hours]) => ({ job: `ran:${job}`, updatedAt: new Date(Date.now() - hours * HOUR) }));

  it('answers ok when both jobs ran in the last 26 hours, reading only their two notes', async () => {
    const find = vi.spyOn(prisma.cronCursor, 'findMany').mockResolvedValue(rows({ cleanup: 4, emails: 25 }));
    const res = await request(app).get('/health/daily-jobs');
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ ok: true, jobs: { cleanup: 'ok', emails: 'ok' } });
    expect(res.headers['cache-control']).toBe('no-store');
    expect(find).toHaveBeenCalledWith({ where: { job: { in: ['ran:cleanup', 'ran:emails'] } }, select: { job: true, updatedAt: true } });
  });

  it('answers 503 when either is late or never ran, naming which, with no times', async () => {
    vi.spyOn(prisma.cronCursor, 'findMany').mockResolvedValue(rows({ cleanup: 27 }));
    const res = await request(app).get('/health/daily-jobs');
    expect(res.status).toBe(503);
    expect(res.body).toEqual({ ok: false, jobs: { cleanup: 'late', emails: 'late' } });
  });

  it('answers 503 when the database can’t be reached, without the reason', async () => {
    vi.spyOn(prisma.cronCursor, 'findMany').mockRejectedValue(new Error('password authentication failed for user "secret-user"'));
    const logged = vi.spyOn(console, 'error').mockImplementation(() => {});
    const res = await request(app).get('/health/daily-jobs');
    expect(res.status).toBe(503);
    expect(res.body).toEqual({ ok: false, db: 'unreachable' });
    expect(JSON.stringify(res.body)).not.toMatch(/secret-user/);
    expect(logged).toHaveBeenCalledWith('[HEALTH] daily jobs check failed:', expect.stringMatching(/secret-user/));
  });
});
