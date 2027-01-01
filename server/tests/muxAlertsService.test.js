// Reporting Mux's refusal of a person's video (services/system/muxAlerts.js; 2 Jan 2027, the
// browser test run's finding 49: Mux's account was full, so it refused every upload, and nothing
// told an admin): the audit-log entry for each, the admins' email at most once in the 6-hour window
// (a window that lives in the shared rate_limit table, faked here in memory with the same rule),
// nothing for anything but Mux's own refusal, and the real template's words with nothing about the
// person. The window's real SQL is tested against Postgres in tests/integration/muxAlerts.test.js.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

// Settings so the email handler sends (to the fake Resend below) and the real template renders
vi.hoisted(() => {
  process.env.RESEND_API_KEY = 're_test_key';
  process.env.EMAIL_FROM = 'hello@example.test';
});
const fake = vi.hoisted(() => ({ sent: [], fail: false, windows: new Map() }));
vi.mock('resend', () => ({
  Resend: class {
    constructor() {
      this.emails = {
        send: async (payload) => {
          if (fake.fail) return { data: null, error: { name: 'validation_error', statusCode: 422, message: 'refused' } };
          fake.sent.push(payload);
          return { data: { id: 'test-id' }, error: null };
        },
      };
    }
  },
}));
// rateLimitShared's fixed window, in memory: a new or passed window starts at 1, else adds 1
vi.mock('../src/middleware/dbRateLimit.js', () => ({
  rateLimitShared: vi.fn(async ({ key, windowMs, max }) => {
    const now = Date.now();
    const row = fake.windows.get(key);
    const next = !row || row.resetAt <= now ? { count: 1, resetAt: now + windowMs } : { ...row, count: row.count + 1 };
    fake.windows.set(key, next);
    return { ok: next.count <= max };
  }),
  clearSharedLimit: vi.fn(async (key) => fake.windows.delete(key)),
}));
vi.mock('../src/event/events.js', async (importOriginal) => ({ ...(await importOriginal()), createAppEvent: vi.fn() }));
vi.mock('../src/domain/admin.js', async (importOriginal) => ({ ...(await importOriginal()), findAlertRecipients: vi.fn() }));

const { createAppEvent } = await import('../src/event/events.js');
const { findAlertRecipients } = await import('../src/domain/admin.js');
const { rateLimitShared } = await import('../src/middleware/dbRateLimit.js');
const { reportMuxRefusal } = await import('../src/services/system/muxAlerts.js');
const { MUX_ALERT_KEY, MUX_ALERT_WINDOW_MS } = await import('../src/utils/muxAlerts.js');

const REASON = 'invalid_parameters: Free plan limit of 10 assets reached.';
const refusal = (muxStatus = 400, muxReason = REASON) =>
  Object.assign(new Error('Mux POST /video/v1/uploads failed (400)'), { name: 'StreamApiError', muxStatus, muxReason });
const START = new Date(Date.UTC(2027, 0, 2, 14, 5));
const events = () => vi.mocked(createAppEvent).mock.calls.map(([event]) => event);

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] });
  vi.setSystemTime(START);
  fake.sent.length = 0;
  fake.fail = false;
  fake.windows.clear();
  vi.spyOn(console, 'error').mockImplementation(() => {});
  vi.spyOn(console, 'log').mockImplementation(() => {});
  vi.mocked(createAppEvent).mockReset().mockResolvedValue({});
  vi.mocked(findAlertRecipients).mockReset().mockResolvedValue(['admin@example.test', 'dev@example.test']);
  vi.mocked(rateLimitShared).mockClear();
});
afterEach(() => {
  vi.useRealTimers();
  vi.restoreAllMocks();
});

describe('a refusal by Mux', () => {
  it('emails the admins once in the window, however many uploads are refused, and records each', async () => {
    expect(await reportMuxRefusal('Start video upload', refusal(), new Date())).toEqual({ reported: true, warned: true });
    expect(await reportMuxRefusal('Start video upload', refusal(), new Date())).toEqual({ reported: true, warned: false });
    expect(await reportMuxRefusal('Save video', refusal(500, null), new Date())).toEqual({ reported: true, warned: false });
    // Both at once (Promise.all), so in whichever order they finish
    expect(fake.sent.map((email) => email.to).sort()).toEqual(['admin@example.test', 'dev@example.test']);
    expect(rateLimitShared).toHaveBeenCalledWith({ key: MUX_ALERT_KEY, windowMs: MUX_ALERT_WINDOW_MS, max: 1 });

    expect(events()).toHaveLength(3);
    expect(events()[0]).toEqual({
      level: 'ERROR',
      domain: 'system',
      action: 'mux-refused',
      message: `Mux refused a new upload (400): ${REASON}`,
      statusCode: 502,
      metadata: { step: 'upload', muxStatus: 400, reason: REASON, adminsWarned: true },
    });
    expect(events()[2]).toMatchObject({
      message: 'Mux refused to check an uploaded video before it was saved (500): Mux gave no reason.',
      metadata: { step: 'save', muxStatus: 500, reason: null, adminsWarned: false },
    });
    // The server's log has Mux's reason too
    expect(console.error).toHaveBeenCalledWith(`[mux] Mux refused a new upload (400): ${REASON}`);
  });

  it('warns again once the window has passed', async () => {
    await reportMuxRefusal('Start video upload', refusal(), new Date());
    vi.setSystemTime(START.getTime() + MUX_ALERT_WINDOW_MS - 1000);
    expect((await reportMuxRefusal('Start video upload', refusal(), new Date())).warned).toBe(false);
    vi.setSystemTime(START.getTime() + MUX_ALERT_WINDOW_MS + 1000);
    expect((await reportMuxRefusal('Start video upload', refusal(), new Date())).warned).toBe(true);
    expect(fake.sent).toHaveLength(4);
  });

  it('counts Mux not answering at all', async () => {
    const silent = refusal(null, 'fetch failed (ECONNREFUSED)');
    expect(await reportMuxRefusal('Start video upload', silent, new Date())).toEqual({ reported: true, warned: true });
    expect(events()[0].message).toBe('Mux didn’t answer when asked for a new upload: fetch failed (ECONNREFUSED)');
  });

  it('leaves the window open when no email went, so the next refusal tries again', async () => {
    vi.mocked(findAlertRecipients).mockResolvedValueOnce([]);
    expect((await reportMuxRefusal('Start video upload', refusal(), new Date())).warned).toBe(false);
    fake.fail = true;
    expect((await reportMuxRefusal('Start video upload', refusal(), new Date())).warned).toBe(false);
    fake.fail = false;
    vi.mocked(findAlertRecipients).mockRejectedValueOnce(new Error('Can’t reach database server'));
    expect((await reportMuxRefusal('Start video upload', refusal(), new Date())).warned).toBe(false);
    expect((await reportMuxRefusal('Start video upload', refusal(), new Date())).warned).toBe(true);
    expect(fake.sent).toHaveLength(2);
  });

  it('never throws, even when the audit log can’t be written', async () => {
    vi.mocked(createAppEvent).mockRejectedValue(new Error('database down'));
    await expect(reportMuxRefusal('Start video upload', refusal(), new Date())).resolves.toEqual({ reported: true, warned: true });
  });
});

describe('anything but Mux’s own refusal', () => {
  it('warns no one and records nothing', async () => {
    const notMux = [new Error('database down'), Object.assign(new Error('too big'), { status: 413 }), null, refusal(200)];
    for (const err of notMux) expect(await reportMuxRefusal('Start video upload', err, new Date())).toEqual({ reported: false, warned: false });
    expect(fake.sent).toHaveLength(0);
    expect(createAppEvent).not.toHaveBeenCalled();
    expect(rateLimitShared).not.toHaveBeenCalled();
  });
});

describe('the email', () => {
  it('says what failed, Mux’s reason, what it may mean and that videos stop, in British dates', async () => {
    await reportMuxRefusal('Start video upload', refusal(), new Date());
    const [email] = fake.sent;
    expect(email.subject).toBe('My Planet View: Mux is refusing videos');
    expect(email.html).toContain('Mux is refusing videos');
    expect(email.html).toContain('At 2 Jan 2027, 14:05 UTC:');
    expect(email.html).toContain(`Mux refused a new upload (400): ${REASON}`);
    expect(email.html).toMatch(/Mux account is full/);
    expect(email.html).toMatch(/API key has stopped working/);
    expect(email.html).toMatch(/No one can add videos to the site until it’s sorted/);
    expect(email.html).toMatch(/href='[^']*\/admin\/events'/);
  });

  it('carries nothing about the person, even when Mux’s words name them', async () => {
    const naming = refusal(400, 'photo 3f2b6c1e-8d4a-4f7e-9b1a-2c3d4e5f6a7b for hannah@example.test on asset a4nOgmxGWg6gULfcBbAa00gXyfcwPnAFldF8RdsNyk8M');
    await reportMuxRefusal('Start video upload', naming, new Date());
    const [email] = fake.sent;
    expect(email.html).toContain('photo [id] for [address] on asset [id]');
    expect(`${email.subject} ${email.html}`).not.toMatch(/hannah|3f2b6c1e|a4nOgmxG/i);
    expect(JSON.stringify(events())).not.toMatch(/hannah|3f2b6c1e|a4nOgmxG/i);
  });
});
