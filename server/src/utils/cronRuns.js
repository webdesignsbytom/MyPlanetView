// The two daily Vercel crons (server/vercel.json) and what each run records (the audit, 26 Nov
// 2026: "nothing tells you when a daily job fails"): an audit-log entry per run with its totals
// (services/system/cronRuns.js), an email to the admins when something failed, and each job's
// last run on the admin overview, flagged when it's late. Pure, so tested on its own
// (tests/cronRuns.test.js).
import { HOUR_MS } from './time.js';
import { plural } from './plural.js';

export const CRON_JOBS = Object.freeze({
  cleanup: { name: 'Nightly clean-up', time: '04:00 UTC' },
  emails: { name: 'Daily emails', time: '08:00 UTC' },
});
export const CRON_JOB_IDS = Object.freeze(Object.keys(CRON_JOBS));

// A daily job not heard from in this long has missed a run (a day, and slack for a slow start)
export const CRON_STALE_MS = 26 * HOUR_MS;

/** The audit log's action for a job's run ("cron:emails"). */
export const cronAction = (job) => `cron:${job}`;

/** The cron_cursor key that notes when a job last ran ("ran:emails"; domain/cronCursors.js). */
export const cronRanKey = (job) => `ran:${job}`;

/**
 * GET /health/daily-jobs, for a second uptime monitor (1 Jan 2027, the bug hunt: a job that
 * didn't run at all told nobody; a missing CRON_SECRET stops both). `ranAt`: `{ [job]: Date }`,
 * each job's last recorded run. -> `{ ok, jobs: { cleanup: 'ok' | 'late', emails: … } }`: `ok`
 * false when either hasn't run in CRON_STALE_MS, or never has. No times, as it's public.
 */
export function dailyJobsHealth(ranAt = {}, now = new Date()) {
  const jobs = Object.fromEntries(
    CRON_JOB_IDS.map((job) => {
      const at = ranAt[job] ? new Date(ranAt[job]).getTime() : NaN;
      return [job, Number.isFinite(at) && now.getTime() - at <= CRON_STALE_MS ? 'ok' : 'late'];
    })
  );
  return { ok: Object.values(jobs).every((state) => state === 'ok'), jobs };
}

// The clean-up's purges (controllers/mediaGeneric.js), in words
const PURGE_LABELS = Object.freeze({
  expiredRateLimits: 'Finished rate-limit windows',
  expiredAuthRateLimits: 'Sign-in rate-limit counters over a day old',
  oldEvents: 'Audit log entries over 90 days old',
  expiredSessions: 'Expired sessions',
  expiredVerifications: 'Expired verification links',
  oldInvites: 'Old invites',
  oldStripeEvents: 'Old Stripe event ids',
  orphanStreamVideos: 'Videos nothing points at',
  travelCopiesFinished: 'Approved travel copies',
  unpaidGifts: 'Unpaid gifts',
  unnamedGuessPlays: 'Unnamed guess plays',
  lapsedFoundingHolds: 'Founding members’ places given back',
  unpaidShopOrders: 'Print shop orders never paid',
  finishedShopOrders: 'Finished print shop orders’ addresses and pictures',
  shopOrdersResent: 'Paid print shop orders sent to Printful again',
  binnedMapsDeleted: 'Maps deleted over 30 days ago',
  challengesRefreshed: 'Friends challenges’ boards refreshed',
  inviteMonthsGiven: 'Invite months given (a friend’s first payment past its 14 days)',
});

// A run that found the database unreachable after its tries (services/system/databaseReady.js;
// 31 Dec 2026, the audit's LIVE-6)
export const DATABASE_UNREACHABLE = 'The database couldn’t be reached, so nothing was cleaned up';

/** The clean-up's problems: each purge that failed (its count is null), and the unused uploads if they did. */
export function cleanupProblems(purged, { uploadsFailed = false } = {}) {
  const problems = Object.entries(purged || {})
    .filter(([, count]) => count === null)
    .map(([key]) => `${PURGE_LABELS[key] ?? key}: not cleaned up`);
  if (uploadsFailed) problems.push('Unused uploads: the clean-up failed');
  return problems;
}

/**
 * The email run's `{ problems, warnings }`: the free trials' reminders (`trials`, null when they
 * failed; left out, not counted), "Welcome home" (`tripShare`, null when it failed) and "On this
 * day" (`onThisDay`, null when it failed). Resend's quota reached is a problem: sign-up and
 * password emails fail until it resets. Not everyone sent theirs (the day's limit or the time
 * ran out, trial reminders included since they have a time limit: 1 Jan 2027) is a warning.
 */
export function emailRunProblems({ trials, tripShare, deals, onThisDay }) {
  const problems = [];
  const warnings = [];
  if (trials === null) problems.push('Free trial reminders failed');
  if (!tripShare) problems.push('“Welcome home” emails failed');
  // Special offers (HISTORY.md job 22): null when they failed; offers not sent today wait for
  // tomorrow, so a run that didn't reach everyone is no warning
  if (deals === null) problems.push('Special offers emails failed');
  if (!onThisDay) problems.push('“On this day” emails failed');
  if (trials?.quotaReached || tripShare?.quotaReached || deals?.quotaReached || onThisDay?.quotaReached) {
    problems.push('Resend’s sending quota was reached: sign-up and password emails may fail until it resets');
  } else if (trials?.complete === false || (tripShare && !tripShare.complete) || (onThisDay && !onThisDay.complete)) {
    warnings.push('Not everyone was sent theirs today: the day’s limit (MEMORY_EMAILS_PER_DAY) or the time ran out');
  }
  return { problems, warnings };
}

/** The audit log's level for a run: ERROR with a problem, WARNING with a warning, else INFO. */
export const cronRunLevel = ({ problems = [], warnings = [] } = {}) =>
  problems.length ? 'ERROR' : warnings.length ? 'WARNING' : 'INFO';

/** The audit log's message for a run: "Daily emails: done", "…: 2 problems". */
export function cronRunMessage(job, { problems = [], warnings = [] } = {}) {
  const name = CRON_JOBS[job]?.name ?? job;
  if (problems.length) return `${name}: ${plural(problems.length, 'problem')}`;
  if (warnings.length) return `${name}: done, with a warning`;
  return `${name}: done`;
}

const list = (value) => (Array.isArray(value) ? value.filter((item) => typeof item === 'string') : []);

/**
 * Each job's last run, as the admin overview shows it, from the newest audit-log entry of each
 * (`{ action, level, createdAt, metadata }`; none for a job that never ran):
 * `[{ job, name, time, lastRunAt, level, problems, warnings, summary, late }]`. `late`: no run in
 * CRON_STALE_MS (or never).
 */
export function cronStatuses(lastRuns = [], now = new Date()) {
  return CRON_JOB_IDS.map((job) => {
    const run = lastRuns.find((entry) => entry.action === cronAction(job)) ?? null;
    const at = run ? new Date(run.createdAt) : null;
    const meta = run?.metadata && typeof run.metadata === 'object' ? run.metadata : {};
    return {
      job,
      name: CRON_JOBS[job].name,
      time: CRON_JOBS[job].time,
      lastRunAt: at ? at.toISOString() : null,
      level: run?.level ?? null,
      problems: list(meta.problems),
      warnings: list(meta.warnings),
      summary: meta.summary && typeof meta.summary === 'object' ? meta.summary : null,
      late: !at || now.getTime() - at.getTime() > CRON_STALE_MS,
    };
  });
}
