// The daily jobs' runs (src/utils/cronRuns.js; the audit, 26 Nov 2026), pure.
import { describe, expect, it } from 'vitest';
import {
  CRON_JOB_IDS,
  CRON_STALE_MS,
  DATABASE_UNREACHABLE,
  cleanupProblems,
  cronAction,
  cronRunLevel,
  cronRunMessage,
  cronRanKey,
  cronStatuses,
  dailyJobsHealth,
  emailRunProblems,
} from '../src/utils/cronRuns.js';

const NOW = new Date('2026-11-26T12:00:00Z');
const ago = (hours) => new Date(NOW.getTime() - hours * 60 * 60 * 1000);

describe('the daily jobs', () => {
  it('are the clean-up and the emails, recorded as cron:<job>', () => {
    expect(CRON_JOB_IDS).toEqual(['cleanup', 'emails']);
    expect(cronAction('emails')).toBe('cron:emails');
    expect(CRON_STALE_MS).toBe(26 * 60 * 60 * 1000);
  });

  it('the clean-up’s problems: each purge that failed, and the uploads', () => {
    expect(cleanupProblems({ expiredSessions: 3, oldEvents: 0 })).toEqual([]);
    expect(cleanupProblems({ expiredSessions: null, oldEvents: 2, mystery: null })).toEqual([
      'Expired sessions: not cleaned up',
      'mystery: not cleaned up',
    ]);
    expect(cleanupProblems({}, { uploadsFailed: true })).toEqual(['Unused uploads: the clean-up failed']);
    expect(cleanupProblems(null)).toEqual([]);
    // better-auth's counters (31 Dec 2026, the audit's DB-1)
    expect(cleanupProblems({ expiredAuthRateLimits: null })).toEqual(['Sign-in rate-limit counters over a day old: not cleaned up']);
  });

  it('says in words when the database couldn’t be reached (31 Dec 2026, the audit’s LIVE-6)', () => {
    expect(DATABASE_UNREACHABLE).toBe('The database couldn’t be reached, so nothing was cleaned up');
  });

  it('the emails’ problems and warnings', () => {
    const done = { sent: 3, complete: true, quotaReached: false };
    expect(emailRunProblems({ tripShare: done, onThisDay: done })).toEqual({ problems: [], warnings: [] });
    expect(emailRunProblems({ tripShare: null, onThisDay: done }).problems).toEqual(['“Welcome home” emails failed']);
    expect(emailRunProblems({ tripShare: done, onThisDay: null }).problems).toEqual(['“On this day” emails failed']);
    // The quota: a problem (sign-up emails fail too), never also the warning
    const quota = emailRunProblems({ tripShare: done, onThisDay: { sent: 1, complete: false, quotaReached: true } });
    expect(quota.problems).toHaveLength(1);
    expect(quota.problems[0]).toContain('quota');
    expect(quota.warnings).toEqual([]);
    // Some left out by the day's limit or the time: a warning
    const capped = emailRunProblems({ tripShare: done, onThisDay: { sent: 60, complete: false, quotaReached: false } });
    expect(capped.problems).toEqual([]);
    expect(capped.warnings[0]).toContain('MEMORY_EMAILS_PER_DAY');
  });

  it('counts the free trials’ reminders when they ran (7 Dec 2026)', () => {
    const done = { sent: 1, complete: true, quotaReached: false };
    // Left out (an older caller): nothing said about them
    expect(emailRunProblems({ tripShare: done, onThisDay: done }).problems).toEqual([]);
    expect(emailRunProblems({ trials: { sent: 2, quotaReached: false }, tripShare: done, onThisDay: done }).problems).toEqual([]);
    expect(emailRunProblems({ trials: null, tripShare: done, onThisDay: done }).problems).toEqual(['Free trial reminders failed']);
    const quota = emailRunProblems({ trials: { sent: 0, quotaReached: true }, tripShare: done, onThisDay: done });
    expect(quota.problems[0]).toContain('quota');
    // Cut short by their time limit (1 Jan 2027): the rest go tomorrow, a warning
    const short = emailRunProblems({ trials: { sent: 4, complete: false, quotaReached: false }, tripShare: done, onThisDay: done });
    expect(short).toEqual({ problems: [], warnings: [expect.stringContaining('Not everyone')] });
  });

  it('counts the special offers when they ran (17 Dec 2026)', () => {
    const done = { sent: 1, complete: true, quotaReached: false };
    expect(emailRunProblems({ tripShare: done, deals: { waiting: true, sent: 0 }, onThisDay: done })).toEqual({ problems: [], warnings: [] });
    expect(emailRunProblems({ tripShare: done, deals: null, onThisDay: done }).problems).toEqual(['Special offers emails failed']);
    // Offers not sent today go tomorrow: no warning
    expect(emailRunProblems({ tripShare: done, deals: { sent: 20, complete: false, quotaReached: false }, onThisDay: done }).warnings).toEqual([]);
    const quota = emailRunProblems({ tripShare: done, deals: { sent: 3, complete: false, quotaReached: true }, onThisDay: done });
    expect(quota.problems[0]).toContain('quota');
  });

  it('a run’s level and message', () => {
    expect(cronRunLevel({})).toBe('INFO');
    expect(cronRunLevel({ warnings: ['w'] })).toBe('WARNING');
    expect(cronRunLevel({ problems: ['p'], warnings: ['w'] })).toBe('ERROR');
    expect(cronRunMessage('emails', {})).toBe('Daily emails: done');
    expect(cronRunMessage('cleanup', { warnings: ['w'] })).toBe('Nightly clean-up: done, with a warning');
    expect(cronRunMessage('cleanup', { problems: ['a'] })).toBe('Nightly clean-up: 1 problem');
    expect(cronRunMessage('emails', { problems: ['a', 'b'] })).toBe('Daily emails: 2 problems');
  });

  it('each job’s last run, late after 26 hours or never', () => {
    const runs = [
      { action: 'cron:emails', level: 'WARNING', createdAt: ago(3), metadata: { problems: [], warnings: ['w'], summary: { sent: 4 } } },
      { action: 'cron:cleanup', level: 'INFO', createdAt: ago(30), metadata: null },
    ];
    expect(cronStatuses(runs, NOW)).toEqual([
      { job: 'cleanup', name: 'Nightly clean-up', time: '04:00 UTC', lastRunAt: ago(30).toISOString(), level: 'INFO', problems: [], warnings: [], summary: null, late: true },
      { job: 'emails', name: 'Daily emails', time: '08:00 UTC', lastRunAt: ago(3).toISOString(), level: 'WARNING', problems: [], warnings: ['w'], summary: { sent: 4 }, late: false },
    ]);
    const never = cronStatuses([], NOW);
    expect(never.every((job) => job.late && job.lastRunAt === null && job.level === null)).toBe(true);
    // Only words are kept from the metadata
    expect(cronStatuses([{ action: 'cron:emails', level: 'ERROR', createdAt: ago(1), metadata: { problems: ['x', 3, null] } }], NOW)[1].problems).toEqual(['x']);
  });
});

// GET /health/daily-jobs (1 Jan 2027, the bug hunt: a daily job that didn't run at all told nobody)
describe('the daily jobs’ health', () => {
  it('notes each run under ran:<job>', () => {
    expect(cronRanKey('emails')).toBe('ran:emails');
  });

  it('is ok only while both jobs have run in the last 26 hours', () => {
    expect(dailyJobsHealth({ cleanup: ago(3), emails: ago(25) }, NOW)).toEqual({ ok: true, jobs: { cleanup: 'ok', emails: 'ok' } });
    expect(dailyJobsHealth({ cleanup: ago(3), emails: NOW.getTime() - CRON_STALE_MS - 1 }, NOW)).toEqual({ ok: false, jobs: { cleanup: 'ok', emails: 'late' } });
    expect(dailyJobsHealth({ cleanup: new Date(NOW.getTime() - CRON_STALE_MS), emails: ago(1) }, NOW).ok).toBe(true);
  });

  it('a job that never ran, or has a time that isn’t one, is late', () => {
    expect(dailyJobsHealth({}, NOW)).toEqual({ ok: false, jobs: { cleanup: 'late', emails: 'late' } });
    expect(dailyJobsHealth(undefined, NOW).ok).toBe(false);
    expect(dailyJobsHealth({ cleanup: 'not a date', emails: ago(1) }, NOW).jobs).toEqual({ cleanup: 'late', emails: 'ok' });
  });
});
