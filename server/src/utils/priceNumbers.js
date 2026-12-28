// The numbers that show whether the prices are right (docs/history/HISTORY.md job 21; 19 Dec 2026, the
// user's wish: "Price numbers on the admin overview: members by plan, how free trials end, and
// cancellations by month"; docs/API.md "Admin"). Pure: the queries are domain/admin.js
// findPriceNumbers, the records services/billing/subscriptionRuns.js and trials.js. The mock's
// copy is client/src/utils/admin/priceNumberRules.js (compared by a test).
import { PAID_PLAN_IDS } from './constants/plans.js';
import { DAY_MS } from './time.js';

/** Stripe's statuses for a subscription that has ended (a deleted one is `canceled`). */
export const ENDED_STATUSES = Object.freeze(['canceled', 'unpaid', 'incomplete_expired']);
/** Paying members: up to date, or behind with a payment Stripe is still trying. */
export const PAYING_STATUSES = Object.freeze(['active', 'past_due']);
/** The months the overview shows, this one included. */
export const PRICE_NUMBER_MONTHS = 12;
/** "The last 30 days" of the trials' numbers. */
export const RECENT_TRIAL_DAYS = 30;
/** The business review's aim: under 5% of paying members leaving a month. */
export const LEAVING_AIM = 0.05;

const INTERVALS = ['MONTH', 'YEAR'];
const n = (row) => Number(row?._count?._all ?? row?.count ?? 0) || 0;
const time = (value) => (value instanceof Date ? value.getTime() : value ? Date.parse(value) : NaN);

/**
 * How an open trial ended, from its account's subscription as the webhook now has it (`state`,
 * subscriptionStateFrom's): 'PAID' once the subscription is `active` on the trial's plan, its
 * first payment taken; 'CANCELLED' once it has ended, or moved off the trial's plan; null while
 * it's still in its trial or waiting on its first payment (`past_due`, `incomplete`).
 */
export function trialEnding(trial, state, { deleted = false } = {}) {
  if (!trial || trial.endedAt) return null;
  if (deleted || !state) return 'CANCELLED';
  if (state.plan !== trial.plan) return 'CANCELLED';
  if (state.status === 'active') return 'PAID';
  if (ENDED_STATUSES.includes(state.status)) return 'CANCELLED';
  return null;
}

/**
 * When an ending trial ended: now, or its own end when the news is late; never before it
 * started (Stripe's clock may be a second ahead of ours).
 */
export function trialEndedAt(trial, now = new Date()) {
  const ends = time(trial?.endsAt);
  const at = Number.isFinite(ends) && ends < now.getTime() ? ends : now.getTime();
  const started = time(trial?.startedAt);
  return new Date(Number.isFinite(started) ? Math.max(at, started) : at);
}

/**
 * A subscription's own record (SubscriptionRun) after an event about it (`state`:
 * subscriptionStateFrom's; `run`: the record so far, or null): its plan and interval while it
 * lives (an ended one keeps the last), `paidAt` the first time it's `active` on a paid plan,
 * `chargedAt` the first time it's `active` at all (extra maps alone too: its first payment, which
 * "Cancel and refund" gives back for 14 days, utils/planRefunds.js), `endedAt` once it has ended (Stripe's `endedAt` when it says, else now; cleared should Stripe
 * revive it). -> the fields to write, or null for an ending never seen alive (nothing to record)
 */
export function runAfterEvent(run, state, { deleted = false, now = new Date(), endedAt = null } = {}) {
  const ended = deleted || ENDED_STATUSES.includes(state?.status);
  if (!run && ended) return null;
  const plan = ended ? run.plan : state.plan;
  const interval = ended ? run.interval : state.interval ?? run?.interval ?? null;
  const active = !ended && state.status === 'active';
  const paysNow = active && PAID_PLAN_IDS.includes(state.plan);
  return {
    plan,
    interval,
    paidAt: run?.paidAt ?? (paysNow ? now : null),
    chargedAt: run?.chargedAt ?? (active ? now : null),
    endedAt: ended ? run.endedAt ?? endedAt ?? now : null,
  };
}

const emptyPlan = () => ({ MONTH: 0, YEAR: 0, total: 0, ending: 0 });

/**
 * The paying members now, from the subscriptions grouped by plan, interval, status and
 * cancel flag: each paid plan's monthly, yearly and total, and how many are set to end
 * (`ending`); and those in a free trial, by plan.
 */
export function membersNow(rows = []) {
  const plans = Object.fromEntries(PAID_PLAN_IDS.map((plan) => [plan, emptyPlan()]));
  const trialing = Object.fromEntries(PAID_PLAN_IDS.map((plan) => [plan, 0]));
  for (const row of rows) {
    if (!PAID_PLAN_IDS.includes(row.plan)) continue;
    const count = n(row);
    if (row.status === 'trialing') {
      trialing[row.plan] += count;
      continue;
    }
    if (!PAYING_STATUSES.includes(row.status)) continue;
    const entry = plans[row.plan];
    if (INTERVALS.includes(row.interval)) entry[row.interval] += count;
    entry.total += count;
    if (row.cancelAtPeriodEnd) entry.ending += count;
  }
  const total = emptyPlan();
  for (const entry of Object.values(plans)) for (const key of Object.keys(total)) total[key] += entry[key];
  return {
    plans: PAID_PLAN_IDS.map((plan) => ({ plan, ...plans[plan] })),
    total,
    trialing: { plans: PAID_PLAN_IDS.map((plan) => ({ plan, count: trialing[plan] })), total: Object.values(trialing).reduce((a, b) => a + b, 0) },
  };
}

const emptyTrials = () => ({ started: 0, running: 0, paid: 0, cancelled: 0 });

/** The trials grouped by plan and outcome: each plan's started, still running, paid and cancelled. */
export function trialOutcomes(rows = []) {
  const plans = Object.fromEntries(PAID_PLAN_IDS.map((plan) => [plan, emptyTrials()]));
  for (const row of rows) {
    if (!PAID_PLAN_IDS.includes(row.plan)) continue;
    const count = n(row);
    const entry = plans[row.plan];
    entry.started += count;
    if (row.outcome === 'PAID') entry.paid += count;
    else if (row.outcome === 'CANCELLED') entry.cancelled += count;
    else entry.running += count;
  }
  const total = emptyTrials();
  for (const entry of Object.values(plans)) for (const key of Object.keys(total)) total[key] += entry[key];
  return { plans: PAID_PLAN_IDS.map((plan) => ({ plan, ...plans[plan] })), total };
}

/** The first day (UTC) of the month `back` months before `now`'s. */
const monthStart = (now, back = 0) => new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() - back, 1));

const split = (runs) => {
  const byPlan = Object.fromEntries(PAID_PLAN_IDS.map((plan) => [plan, 0]));
  const byInterval = { MONTH: 0, YEAR: 0 };
  for (const run of runs) {
    byPlan[run.plan] += 1;
    if (INTERVALS.includes(run.interval)) byInterval[run.interval] += 1;
  }
  return { total: runs.length, byPlan, byInterval };
};

/**
 * Month by month, newest first (`count` months, this one included): those paying on its first
 * day, those who started paying in it and those who stopped (by plan and by monthly or yearly).
 * `runs`: the subscriptions that ever paid, `{ plan, interval, paidAt, endedAt }` (an ended
 * one by the plan it ended on). A subscription that never paid (a trial cancelled) never counts.
 */
export function runMonths(runs = [], now = new Date(), count = PRICE_NUMBER_MONTHS) {
  const paid = runs.filter((run) => PAID_PLAN_IDS.includes(run.plan) && Number.isFinite(time(run.paidAt)));
  return Array.from({ length: count }, (_, back) => {
    const start = monthStart(now, back).getTime();
    const next = monthStart(now, back - 1).getTime();
    const ended = (run) => Number.isFinite(time(run.endedAt));
    const payingAtStart = paid.filter((run) => time(run.paidAt) < start && (!ended(run) || time(run.endedAt) >= start)).length;
    const joined = paid.filter((run) => time(run.paidAt) >= start && time(run.paidAt) < next);
    const left = paid.filter((run) => ended(run) && time(run.endedAt) >= start && time(run.endedAt) < next);
    return { month: new Date(start).toISOString().slice(0, 7), payingAtStart, joined: split(joined), left: split(left) };
  });
}

/** Since when "the last 30 days" of trials counts. */
export const recentTrialsSince = (now = new Date()) => new Date(now.getTime() - RECENT_TRIAL_DAYS * DAY_MS);

/**
 * The admin overview's price numbers (GET /api/users/admin/price-numbers): the paying members
 * now, how the trials started in the last 30 days and of all time ended, and the last 12 months.
 */
export function priceNumbersView({ subscriptions = [], trials = {}, runs = [] } = {}, now = new Date()) {
  return {
    members: membersNow(subscriptions),
    trials: { recent: trialOutcomes(trials.recent), allTime: trialOutcomes(trials.allTime) },
    months: runMonths(runs, now),
    leavingAim: LEAVING_AIM,
  };
}
