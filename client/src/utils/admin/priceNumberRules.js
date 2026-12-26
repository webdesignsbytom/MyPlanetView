// The admin overview's price numbers (docs/history/HISTORY.md job 21): the server's counting
// (server/src/utils/priceNumbers.js membersNow, trialOutcomes, runMonths, priceNumbersView),
// copied for mock mode, so its card shows what the server would. A test gives both the same
// inputs and compares the answers: change both together.
import { PAID_PLAN_IDS } from '@/utils/constants/plans';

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

const emptyPlan = () => ({ MONTH: 0, YEAR: 0, total: 0, ending: 0 });

/** The paying members now by plan and interval, those set to end, and those in a free trial. */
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

/** The trials by plan: started, still running, paid and cancelled. */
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

/** Month by month, newest first: paying on its first day, joined and left (by plan and interval). */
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

/** The admin overview's price numbers, as GET /api/users/admin/price-numbers gives them. */
export function priceNumbersView({ subscriptions = [], trials = {}, runs = [] } = {}, now = new Date()) {
  return {
    members: membersNow(subscriptions),
    trials: { recent: trialOutcomes(trials.recent), allTime: trialOutcomes(trials.allTime) },
    months: runMonths(runs, now),
    leavingAim: LEAVING_AIM,
  };
}
