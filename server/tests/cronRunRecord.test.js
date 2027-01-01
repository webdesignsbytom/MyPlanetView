// A daily job's run recorded, and its alert (src/services/system/cronRuns.js): when the
// database is down, or can't say who the admins are, the alert still goes out, to the contact
// address (31 Dec 2026, the audit's LIVE-6). And each run's time noted for GET /health/daily-jobs
// (1 Jan 2027, the bug hunt).
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../src/event/events.js', async (importOriginal) => ({ ...(await importOriginal()), createAppEvent: vi.fn() }));
vi.mock('../src/domain/admin.js', async (importOriginal) => ({ ...(await importOriginal()), findAlertRecipients: vi.fn() }));
vi.mock('../src/services/email/emailHandler.js', async (importOriginal) => ({ ...(await importOriginal()), sendAlertEmail: vi.fn() }));
vi.mock('../src/domain/cronCursors.js', () => ({ findCronCursor: vi.fn(), saveCronCursor: vi.fn(), findCronCursorTimes: vi.fn() }));

const { createAppEvent } = await import('../src/event/events.js');
const { findAlertRecipients } = await import('../src/domain/admin.js');
const { sendAlertEmail } = await import('../src/services/email/emailHandler.js');
const { saveCronCursor } = await import('../src/domain/cronCursors.js');
const { recordCronRun } = await import('../src/services/system/cronRuns.js');
const { contactReceiver } = await import('../src/utils/emailAddresses.js');

const run = (extra = {}) => recordCronRun({ job: 'cleanup', startedAt: Date.UTC(2026, 11, 25, 4), problems: ['Expired sessions: not cleaned up'], ...extra });
const sentTo = () => vi.mocked(sendAlertEmail).mock.calls.map(([to]) => to);

beforeEach(() => {
  vi.spyOn(console, 'error').mockImplementation(() => {});
  vi.mocked(createAppEvent).mockReset().mockResolvedValue({});
  vi.mocked(findAlertRecipients).mockReset().mockResolvedValue(['admin@example.test', 'dev@example.test']);
  vi.mocked(sendAlertEmail).mockReset().mockResolvedValue({});
  vi.mocked(saveCronCursor).mockReset().mockResolvedValue({});
});
afterEach(() => vi.unstubAllEnvs());

describe('recordCronRun', () => {
  it('records a failed run and emails the admins', async () => {
    await run();
    expect(createAppEvent).toHaveBeenCalledWith(expect.objectContaining({ action: 'cron:cleanup', level: 'ERROR', statusCode: 500 }));
    expect(sentTo()).toEqual(['admin@example.test', 'dev@example.test']);
  });

  it('emails no one when nothing failed', async () => {
    await run({ problems: [] });
    expect(createAppEvent).toHaveBeenCalledTimes(1);
    expect(sendAlertEmail).not.toHaveBeenCalled();
  });

  it('writes to the contact address when the admins can’t be looked up', async () => {
    vi.mocked(findAlertRecipients).mockRejectedValue(new Error('Can’t reach database server'));
    await run();
    expect(sentTo()).toEqual([contactReceiver(undefined)]);
  });

  it('with the database down: no record to wait on, and the alert to the contact address (the setting when it’s set)', async () => {
    vi.stubEnv('CONTACT_ADMIN_RECIEVER_EMAIL', 'alerts@example.test');
    await run({ databaseDown: true });
    expect(createAppEvent).not.toHaveBeenCalled();
    expect(findAlertRecipients).not.toHaveBeenCalled();
    expect(sentTo()).toEqual(['alerts@example.test']);
    // Nor its time: the health address stays late
    expect(saveCronCursor).not.toHaveBeenCalled();
  });

  it('notes the run’s time for the daily jobs’ health, whether or not it had a problem', async () => {
    await run({ problems: [] });
    await run({ job: 'emails' });
    expect(vi.mocked(saveCronCursor).mock.calls.map(([key]) => key)).toEqual(['ran:cleanup', 'ran:emails']);
    expect(Number.isFinite(Date.parse(vi.mocked(saveCronCursor).mock.calls[0][1]))).toBe(true);
  });

  it('still emails the admins when the time can’t be noted', async () => {
    vi.mocked(saveCronCursor).mockRejectedValue(new Error('Can’t reach database server'));
    await run();
    expect(sentTo()).toEqual(['admin@example.test', 'dev@example.test']);
  });
});
