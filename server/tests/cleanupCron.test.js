// The daily clean-up (src/controllers/mediaGeneric.js) when the database still can't be reached
// after its tries (31 Dec 2026, the audit's LIVE-6): nothing runs, and the run is reported
// without the database. With the database up: tests/integration/cleanup.test.js
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import request from 'supertest';

vi.mock('../src/services/system/databaseReady.js', async (importOriginal) => ({ ...(await importOriginal()), waitForDatabase: vi.fn() }));
vi.mock('../src/services/system/cronRuns.js', async (importOriginal) => ({ ...(await importOriginal()), recordCronRun: vi.fn() }));
vi.mock('../src/middleware/dbRateLimit.js', async (importOriginal) => ({
  ...(await importOriginal()),
  deleteExpiredRateLimits: vi.fn(),
  deleteExpiredAuthRateLimits: vi.fn(),
}));

const { default: app } = await import('../src/server.js');
const { waitForDatabase } = await import('../src/services/system/databaseReady.js');
const { recordCronRun } = await import('../src/services/system/cronRuns.js');
const { deleteExpiredAuthRateLimits, deleteExpiredRateLimits } = await import('../src/middleware/dbRateLimit.js');
const { DATABASE_UNREACHABLE } = await import('../src/utils/cronRuns.js');

const SECRET = 'unit-cron-secret';
beforeAll(() => vi.stubEnv('CRON_SECRET', SECRET));
afterAll(() => vi.unstubAllEnvs());

describe('the clean-up cron, with the database unreachable', () => {
  it('answers 503, runs no purge, and reports the run as one the database missed', async () => {
    vi.mocked(waitForDatabase).mockResolvedValue(false);
    const res = await request(app).get('/api/media-services/cron/cleanup-orphans').set('Authorization', `Bearer ${SECRET}`);
    expect(res.status).toBe(503);
    expect(res.body).toEqual({ status: 'error', message: 'Database unreachable.' });
    expect(recordCronRun).toHaveBeenCalledWith(expect.objectContaining({ job: 'cleanup', problems: [DATABASE_UNREACHABLE], databaseDown: true }));
    expect(deleteExpiredRateLimits).not.toHaveBeenCalled();
    expect(deleteExpiredAuthRateLimits).not.toHaveBeenCalled();
  });

  it('still needs the secret before it asks the database anything', async () => {
    vi.mocked(waitForDatabase).mockClear();
    expect((await request(app).get('/api/media-services/cron/cleanup-orphans')).status).toBe(401);
    expect(waitForDatabase).not.toHaveBeenCalled();
  });
});
