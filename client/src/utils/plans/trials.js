// Free trials of the paid plans (docs/API.md "Free trials"; 7 Dec 2026, the user's wish: an
// Economy account sees "Try Business" and "Try First Class", a Business one only "Try First
// Class"). 30 days, no card, once per plan per account. The rules are a copy of the server's
// (server/src/utils/trials.js; the mock answers with them), compared by a test; the words are
// the site's.
import { COUNTING_SUBSCRIPTION_STATUSES, PAID_PLAN_IDS, planOf } from '@/utils/constants/plans';
import { formatDay } from '@/utils/functions/dates';

export const TRIAL_DAYS = 30;
// The reason on the membership a trial gives (the admin's users page shows it)
export const TRIAL_REASON = 'Free trial';
export const TRIAL_NOTICE_DAYS = Object.freeze({ week: 7, day: 1 });

const DAY_MS = 24 * 60 * 60 * 1000;
const time = (value) => (value instanceof Date ? value.getTime() : new Date(value).getTime());

/** When a trial started at `now` ends: 30 days on, to the second. */
export const trialEndsAt = (now = new Date()) => new Date(time(now) + TRIAL_DAYS * DAY_MS);

/**
 * The plans an account may try now, cheapest first: every paid plan above the plan in force,
 * never one it has tried, and never the plan of its subscription row or one below it, whatever
 * the row's status.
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

const grantIsActive = (grant, now) => Boolean(grant) && time(grant.startsAt) <= time(now) && time(now) < time(grant.endsAt);
const subscriptionCounts = (sub) => Boolean(sub && COUNTING_SUBSCRIPTION_STATUSES.includes(sub.status));

/** The plan the account has apart from its trials, as the server's effectivePlan answers. -> `{ plan, source }` */
export function basePlanOf({ subscription = null, grants = [], trials = [], now = new Date() } = {}) {
  const grant = grantsWithoutTrials(grants, trials)
    .filter((g) => grantIsActive(g, now) && planOf(g.plan).id === g.plan)
    .sort((a, b) => planOf(b.plan).rank - planOf(a.plan).rank || time(b.endsAt) - time(a.endsAt))[0];
  const candidates = [];
  if (subscriptionCounts(subscription) && planOf(subscription.plan).id === subscription.plan && subscription.plan !== 'FREE') {
    candidates.push({ plan: subscription.plan, source: 'STRIPE' });
  }
  if (grant && grant.plan !== 'FREE') candidates.push({ plan: grant.plan, source: 'COMPLIMENTARY' });
  const best = candidates.sort((a, b) => planOf(b.plan).rank - planOf(a.plan).rank)[0];
  return best || { plan: 'FREE', source: 'FREE' };
}

/**
 * The account's trial worth showing: the best one whose membership is in force (each trial
 * carries its `grant`), unless the plan apart from its trials (`basePlan`) is as good.
 * -> `{ plan, endsAt }`, or null
 */
export function runningTrial(trials = [], { basePlan = 'FREE', now = new Date() } = {}) {
  const running = (trials || [])
    .filter((t) => t.grant && grantIsActive(t.grant, now) && planOf(t.plan).rank > planOf(basePlan).rank)
    .sort((a, b) => planOf(b.plan).rank - planOf(a.plan).rank || time(b.grant.endsAt) - time(a.grant.endsAt))[0];
  return running ? { plan: running.plan, endsAt: new Date(time(running.grant.endsAt)) } : null;
}

/** The reminder a trial is due at `now`: 'week', 'day' or null (the server's daily emails). */
export function trialNoticeDue(trial, now = new Date()) {
  const left = trialDaysLeft(trial.endsAt, now);
  if (left === 0 || trial.dayNoticeAt) return null;
  if (left <= TRIAL_NOTICE_DAYS.day) return 'day';
  if (left <= TRIAL_NOTICE_DAYS.week && !trial.weekNoticeAt) return 'week';
  return null;
}

// The site's words

/** A trial's button: "Try Business free". */
export const tryLabel = (planId) => `Try ${planOf(planId).name} free`;

/** Keeping a trial's plan: "Keep First Class". */
export const keepLabel = (planId) => `Keep ${planOf(planId).name}`;

/** "12 days left", "1 day left", or "ends today" (a trial's `daysLeft`). */
export const daysLeftWords = (daysLeft) => (daysLeft > 1 ? `${daysLeft} days left` : daysLeft === 1 ? '1 day left' : 'ends today');

/** The map's note and the account page's line: "First Class trial: 12 days left". */
export const trialNoteText = (trial) => `${planOf(trial.plan).name} trial: ${daysLeftWords(trial.daysLeft)}`;

/** Said once a trial starts: "Business is yours for 30 days, until 6 January 2027." */
export const trialStartedText = (trial) =>
  `${planOf(trial.plan).name} is yours for ${TRIAL_DAYS} days${trial.endsAt ? `, until ${formatDay(trial.endsAt)}` : ''}. No card, and nothing to cancel.`;

/** What happens at the end, said wherever a trial is offered. */
export const TRIAL_PROMISE = `${TRIAL_DAYS} days free, no card needed. When it ends your map goes back to its plan, and nothing you’ve added is deleted.`;
