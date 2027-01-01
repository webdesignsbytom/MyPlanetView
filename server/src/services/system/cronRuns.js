// Each run of the two daily jobs (the audit, 26 Nov 2026: "nothing tells you when a daily job
// fails"): an audit-log entry with its totals, at ERROR when something failed (WARNING when not
// everyone got their email), and an email to the site's admins when something failed. The
// admin overview shows each job's last run (utils/cronRuns.js cronStatuses). Never throws: a
// job's own reply goes out whatever happens here.
import { createAppEvent } from '../../event/events.js';
import { DOMAINS } from '../../utils/responses/responses.js';
import { CRON_JOBS, cronAction, cronRanKey, cronRunLevel, cronRunMessage } from '../../utils/cronRuns.js';
import { findAlertRecipients } from '../../domain/admin.js';
import { saveCronCursor } from '../../domain/cronCursors.js';
import { sendAlertEmail } from '../email/emailHandler.js';
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { BusinessName, FrontendUrl, LogoUrl } from '../../utils/constants/siteConstants.js';
import { formatDayTime } from '../../utils/dates.js';
import { contactReceiver } from '../../utils/emailAddresses.js';

const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;

/** "26 Nov 2026, 08:00 UTC" */
const whenWords = (date) => `${formatDayTime(date)} UTC`;

/** The summary's lines for the email: "sent: 12". */
const summaryLines = (summary) =>
  Object.entries(summary || {})
    .filter(([, value]) => value !== null && typeof value !== 'object')
    .map(([key, value]) => `${key}: ${value}`);

// The admins, from the database; the site's contact address when the database can't say who
// they are (when it's down, the very problem being reported; 31 Dec 2026, the audit's LIVE-6)
const contactAddress = () => [contactReceiver(process.env.CONTACT_ADMIN_RECIEVER_EMAIL)];

async function alertRecipients({ databaseDown }) {
  if (databaseDown) return contactAddress();
  try {
    return await findAlertRecipients();
  } catch (err) {
    console.error('[cron] admins not found, so the alert goes to the contact address:', err?.message ?? err);
    return contactAddress();
  }
}

async function alertAdmins(job, { problems, summary, startedAt, databaseDown }) {
  const recipients = await alertRecipients({ databaseDown });
  const name = CRON_JOBS[job]?.name ?? job;
  const context = {
    title: `${name} had a problem`,
    jobName: name,
    jobTime: CRON_JOBS[job]?.time ?? '',
    when: whenWords(new Date(startedAt)),
    problems,
    summary: summaryLines(summary),
    adminUrl: `${siteOrigin()}/admin`,
    businessName: BusinessName,
    logoUrl: LogoUrl,
    year: new Date(startedAt).getUTCFullYear(),
  };
  await Promise.all(recipients.map((to) => sendAlertEmail(to, `${BusinessName}: ${name.toLowerCase()} had a problem`, 'cronAlertEmail', context)));
}

/**
 * Record a run of `job` ('cleanup' or 'emails'): `problems` and `warnings` in words
 * (utils/cronRuns.js), `summary` its totals (numbers and flags), `startedAt` when it began (ms).
 * `databaseDown`: the run found the database unreachable, so the run goes to Vercel's log
 * alone and the alert to the contact address, with no wait on a database that won't answer.
 * Notes the run's time in cron_cursor too, which GET /health/daily-jobs reads (a run cut off
 * before it gets here, or never started, leaves none, so the uptime monitor notices).
 */
export async function recordCronRun({ job, startedAt, problems = [], warnings = [], summary = {}, databaseDown = false }) {
  const outcome = { problems, warnings };
  if (databaseDown) {
    console.error(`[cron:${job}] ${cronRunMessage(job, outcome)}: ${problems.join('; ')}`);
  } else {
    try {
      await createAppEvent({
        level: cronRunLevel(outcome),
        domain: DOMAINS.cron,
        action: cronAction(job),
        message: cronRunMessage(job, outcome),
        statusCode: problems.length ? 500 : 200,
        metadata: { job, ms: Date.now() - startedAt, problems, warnings, summary },
      });
    } catch (err) {
      console.error(`[cron:${job}] run not recorded:`, err);
    }
    try {
      await saveCronCursor(cronRanKey(job), new Date().toISOString());
    } catch (err) {
      console.error(`[cron:${job}] run's time not noted:`, err);
    }
  }
  if (!problems.length) return;
  try {
    await alertAdmins(job, { problems, summary, startedAt, databaseDown });
  } catch (err) {
    console.error(`[cron:${job}] admins not told:`, err);
  }
}
