// Free trials of the paid plans (docs/API.md "Free trials"; 7 Dec 2026, the user's wish: an
// Economy account sees "Try Business" and "Try First Class", a Business one only "Try First
// Class", "as it's the only improvement"). A trial is 30 days of the plan with no card, given
// as a complimentary membership, so the plan in force needs no new rule (utils/plans.js) and a
// Business member keeps paying Business meanwhile. Pure: callers load the account's plan, its
// trials and its subscription row. The client keeps a copy (utils/plans/trials.js), compared
// by a test.
import { PAID_PLAN_IDS, planOf } from './constants/plans.js';
import { effectivePlan, grantIsActive } from './plans.js';

export const TRIAL_DAYS = 30;
// The reason on the membership a trial gives (the admin's users page shows it)
export const TRIAL_REASON = 'Free trial';
// The reminders before a trial ends (the daily emails run)
export const TRIAL_NOTICE_DAYS = Object.freeze({ week: 7, day: 1 });

const DAY_MS = 24 * 60 * 60 * 1000;
const time = (value) => (value instanceof Date ? value.getTime() : new Date(value).getTime());

/** When a trial started at `now` ends: 30 days on, to the second. */
export const trialEndsAt = (now = new Date()) => new Date(time(now) + TRIAL_DAYS * DAY_MS);

/**
 * The plans an account may try now, cheapest first: every paid plan above the plan in force
 * (`plan`: a Business member, paying or given it, tries First Class only; someone on a First
 * Class trial tries nothing), never one it has tried (`triedPlans`), and never the plan of its
 * subscription row or one below it, whatever the row's status (`subscriptionPlan`: an account
 * that has paid for Business, or had a promo code's free month of it, doesn't try it again).
 */
export function trialChoices({ plan = 'FREE', triedPlans = [], subscriptionPlan = null } = {}) {
  const floor = Math.max(planOf(plan).rank, subscriptionPlan ? planOf(subscriptionPlan).rank : 0);
  return PAID_PLAN_IDS.filter((id) => planOf(id).rank > floor && !triedPlans.includes(id));
}

/** Whole days left, rounded up (a trial ending in 3 hours has 1 left); 0 once it's ended. */
export const trialDaysLeft = (endsAt, now = new Date()) => Math.max(0, Math.ceil((time(endsAt) - time(now)) / DAY_MS));

/** The grants that came from no trial: a trial's membership is its `grantId`. */
export function grantsWithoutTrials(grants = [], trials = []) {
  const trialGrants = new Set(trials.map((t) => t.grantId).filter(Boolean));
  return (grants || []).filter((g) => !trialGrants.has(g.id));
}

/**
 * The plan the account has apart from its trials (what it goes back to when they end), as
 * effectivePlan answers. The account page offers to keep a trial's plan from it.
 * -> `{ plan, source }`
 */
export function basePlanOf({ subscription = null, grants = [], trials = [], now = new Date() } = {}) {
  const { plan, source } = effectivePlan({ subscription, grants: grantsWithoutTrials(grants, trials), now });
  return { plan, source };
}

/**
 * The account's trial worth showing: the best one whose membership is in force at `now` (each
 * trial carries its `grant`, `{ startsAt, endsAt }`, or null once an admin deleted it), unless
 * the plan the account has apart from its trials (`basePlan`) is as good: it chose the plan
 * since. -> `{ plan, endsAt }`, or null
 */
export function runningTrial(trials = [], { basePlan = 'FREE', now = new Date() } = {}) {
  const running = (trials || [])
    .filter((t) => t.grant && grantIsActive(t.grant, now) && planOf(t.plan).rank > planOf(basePlan).rank)
    .sort((a, b) => planOf(b.plan).rank - planOf(a.plan).rank || time(b.grant.endsAt) - time(a.grant.endsAt))[0];
  return running ? { plan: running.plan, endsAt: new Date(time(running.grant.endsAt)) } : null;
}

/**
 * The reminder a trial is due at `now`: 'week' in its last 7 days (once), 'day' in its last day
 * (once; a week's reminder not sent by then isn't sent), else null. The daily run sends at most
 * one a trial a day.
 */
export function trialNoticeDue(trial, now = new Date()) {
  const left = trialDaysLeft(trial.endsAt, now);
  if (left === 0 || trial.dayNoticeAt) return null;
  if (left <= TRIAL_NOTICE_DAYS.day) return 'day';
  if (left <= TRIAL_NOTICE_DAYS.week && !trial.weekNoticeAt) return 'week';
  return null;
}

const dayWords = (date) =>
  new Date(date).toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long', timeZone: 'UTC' });

/**
 * The reminder's words: `{ subject, headline, ends, keep }` ("Your First Class trial ends in 7
 * days", "ends on Monday 6 January", "Keep First Class").
 */
export function trialNoticeWords({ plan, endsAt, kind }) {
  const name = planOf(plan).name;
  const when = kind === 'day' ? 'tomorrow' : `in ${TRIAL_NOTICE_DAYS.week} days`;
  return {
    subject: `Your ${name} trial ends ${when}`,
    headline: `Your ${name} trial ends ${when}`,
    ends: `It ends on ${dayWords(endsAt)}.`,
    keep: `Keep ${name}`,
  };
}
