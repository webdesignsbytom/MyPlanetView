// Free trials (docs/API.md "Free trials"): what an account may try, starting one, and the two
// reminders before one ends. The rules are pure (utils/trials.js); this reads their inputs.
import { findTrialNoticeCandidates, findTrialsForUser, claimTrialNoticeInDB, startTrialInDB } from '../../domain/trials.js';
import { loadUserPlan } from '../travel/plans.js';
import {
  basePlanOf,
  runningTrial,
  trialChoices,
  trialDaysLeft,
  trialEndsAt,
  trialNoticeDue,
  trialNoticeWords,
} from '../../utils/trials.js';
import { isQuotaError } from '../../utils/onThisDay.js';
import { planOf } from '../../utils/constants/plans.js';
import { subscriptionCounts } from '../../utils/plans.js';
import { sendBillingEmail } from '../email/emailHandler.js';
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, FrontendUrl, LogoUrl } from '../../utils/constants/siteConstants.js';

const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;

/**
 * An account's trials, from its plan state (loadUserPlan's) and its trial rows:
 * `{ choices, running, basePlan, baseSource }`. `choices`: the plans it may try now;
 * `running`: `{ plan, endsAt, daysLeft }` or null; `basePlan`/`baseSource`: its plan apart from
 * its trials.
 */
export function trialsFrom(state, trials, now = new Date()) {
  const base = basePlanOf({ subscription: state.subscription, grants: state.grants, trials, now });
  const running = runningTrial(trials, { basePlan: base.plan, now });
  return {
    choices: trialChoices({
      plan: state.plan,
      triedPlans: trials.map((t) => t.plan),
      subscriptionPlan: state.subscription?.plan ?? null,
    }),
    running: running && { ...running, daysLeft: trialDaysLeft(running.endsAt, now) },
    basePlan: base.plan,
    baseSource: base.source,
  };
}

/** An account's plan state and trials, read side by side. */
export async function loadTrials(userId, now = new Date()) {
  const [state, trials] = await Promise.all([loadUserPlan(userId, now), findTrialsForUser(userId)]);
  return { state, trials: trialsFrom(state, trials, now) };
}

/**
 * Start a 30-day trial of `plan`, if the account may try it now (trialChoices). -> the trial
 * (`{ plan, endsAt }`), or null when it may not
 */
export async function startTrial(userId, plan, now = new Date()) {
  const { trials } = await loadTrials(userId, now);
  if (!trials.choices.includes(plan)) return null;
  return startTrialInDB({ userId, plan, now, endsAt: trialEndsAt(now) });
}

/** The reminder's parts, for the template. */
export function trialNoticeEmail({ plan, endsAt, kind, name }, now = new Date()) {
  const words = trialNoticeWords({ plan, endsAt, kind });
  const next = plan === 'PREMIUM' ? 'videos, 1,000 photos of each country' : '200 photos of each country';
  return {
    subject: words.subject,
    context: {
      title: words.subject,
      preheader: `${words.ends} Keep it, or go back to what you had: nothing you’ve added goes.`,
      headline: words.headline,
      greeting: name ? `Hello ${name},` : 'Hello,',
      ends: words.ends,
      planName: planOf(plan).name,
      keeps: next,
      keep: words.keep,
      keepUrl: `${siteOrigin()}/account#account-plan-heading`,
      businessName: BusinessName,
      businessUrl: BusinessUrl,
      businessSiteUrl: BusinessSiteUrl,
      logoUrl: LogoUrl,
      year: now.getUTCFullYear(),
    },
  };
}

/**
 * Send today's reminders: 7 days and 1 day before a trial ends, each claimed before it's sent.
 * None to an account whose subscription is on the trial's plan or better by now (it kept it).
 * -> `{ trials, sent, skipped, quotaReached }`: it stops at `maxEmails`, or once Resend says the
 * account's quota is used up
 */
export async function sendTrialNotices({ now = new Date(), maxEmails = Infinity } = {}) {
  const rows = await findTrialNoticeCandidates(now);
  const totals = { trials: rows.length, sent: 0, skipped: 0, quotaReached: false };
  for (const trial of rows) {
    if (totals.sent >= maxEmails) break;
    const kind = trialNoticeDue(trial, now);
    if (!kind) continue;
    const sub = trial.user?.subscription;
    if (subscriptionCounts(sub) && planOf(sub.plan).rank >= planOf(trial.plan).rank) continue;
    if (!(await claimTrialNoticeInDB(trial.id, kind, now))) {
      totals.skipped += 1;
      continue;
    }
    const email = trialNoticeEmail({ plan: trial.plan, endsAt: trial.endsAt, kind, name: trial.user?.name }, now);
    const report = {};
    const sent = await sendBillingEmail(trial.user.email, email.subject, 'trialEndingEmail', email.context, { report });
    if (sent) totals.sent += 1;
    else totals.skipped += 1;
    if (!sent && isQuotaError(report.error)) {
      totals.quotaReached = true;
      break;
    }
  }
  return totals;
}
