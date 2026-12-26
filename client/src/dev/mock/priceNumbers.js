// Mock mode only: the admin overview's price numbers (docs/history/HISTORY.md job 21), as the server's
// GET /api/users/admin/price-numbers gives them (utils/admin/priceNumberRules.js, the server's
// counting copied). The store's own subscriptions and trials, plus a made-up year of other
// members (the community count's way: `othersColouredIn`), so the card has something to show.
// Its months follow today's date; the made-up history never changes.
import { RECENT_TRIAL_DAYS, priceNumbersView } from '@/utils/admin/priceNumberRules';
import { DAY_MS } from '@/utils/functions/time';

// Other people's paid subscriptions: [days ago they started paying, plan, interval, days ago they
// ended or null]. About three a month, a few leaving.
const OTHER_RUNS = [
  [3, 'REGULAR', 'MONTH', null],
  [6, 'PREMIUM', 'YEAR', null],
  [11, 'REGULAR', 'YEAR', null],
  [19, 'REGULAR', 'MONTH', null],
  [27, 'PREMIUM', 'MONTH', null],
  [34, 'REGULAR', 'MONTH', 5],
  [41, 'REGULAR', 'YEAR', null],
  [48, 'PREMIUM', 'YEAR', null],
  [57, 'REGULAR', 'MONTH', null],
  [66, 'REGULAR', 'MONTH', 31],
  [74, 'PREMIUM', 'MONTH', null],
  [88, 'REGULAR', 'YEAR', null],
  [97, 'REGULAR', 'MONTH', null],
  [110, 'PREMIUM', 'YEAR', null],
  [126, 'REGULAR', 'MONTH', 60],
  [141, 'REGULAR', 'MONTH', null],
  [163, 'PREMIUM', 'MONTH', null],
  [187, 'REGULAR', 'YEAR', null],
  [214, 'REGULAR', 'MONTH', 95],
  [240, 'PREMIUM', 'YEAR', null],
  [268, 'REGULAR', 'MONTH', null],
  [301, 'REGULAR', 'YEAR', null],
  [330, 'PREMIUM', 'MONTH', 150],
];

// Other people's free trials: [days ago started, plan, outcome]
const OTHER_TRIALS = [
  [2, 'REGULAR', null],
  [5, 'PREMIUM', null],
  [9, 'REGULAR', null],
  [12, 'REGULAR', 'CANCELLED'],
  [16, 'PREMIUM', 'CANCELLED'],
  [24, 'REGULAR', null],
  [33, 'REGULAR', 'PAID'],
  [36, 'PREMIUM', 'PAID'],
  [40, 'REGULAR', 'CANCELLED'],
  [52, 'REGULAR', 'PAID'],
  [63, 'PREMIUM', 'CANCELLED'],
  [79, 'REGULAR', 'PAID'],
  [95, 'REGULAR', 'CANCELLED'],
  [120, 'PREMIUM', 'PAID'],
  [150, 'REGULAR', 'PAID'],
];

// Other people paying now: [plan, interval, status, set to end, count]
const OTHER_MEMBERS = [
  ['REGULAR', 'MONTH', 'active', false, 9],
  ['REGULAR', 'MONTH', 'active', true, 1],
  ['REGULAR', 'YEAR', 'active', false, 4],
  ['REGULAR', 'MONTH', 'past_due', false, 1],
  ['PREMIUM', 'MONTH', 'active', false, 3],
  ['PREMIUM', 'YEAR', 'active', false, 4],
  ['REGULAR', 'MONTH', 'trialing', false, 4],
  ['PREMIUM', 'MONTH', 'trialing', false, 1],
];

const ago = (now, days) => new Date(now.getTime() - days * DAY_MS);

/** The price numbers, from the store `db` at `now`. */
export function mockPriceNumbers(db, now = new Date()) {
  const subscriptions = [
    ...OTHER_MEMBERS.map(([plan, interval, status, cancelAtPeriodEnd, count]) => ({ plan, interval, status, cancelAtPeriodEnd, count })),
    ...(db.subscriptions || []).map((sub) => ({ plan: sub.plan, interval: sub.interval, status: sub.status, cancelAtPeriodEnd: Boolean(sub.cancelAtPeriodEnd), count: 1 })),
  ];
  const trialRows = [
    ...OTHER_TRIALS.map(([days, plan, outcome]) => ({ plan, outcome, startedAt: ago(now, days), count: 1 })),
    ...(db.planTrials || []).map((trial) => ({ plan: trial.plan, outcome: trial.outcome ?? null, startedAt: new Date(trial.startedAt), count: 1 })),
  ];
  const since = ago(now, RECENT_TRIAL_DAYS).getTime();
  const runs = OTHER_RUNS.map(([paid, plan, interval, ended]) => ({ plan, interval, paidAt: ago(now, paid), endedAt: ended === null ? null : ago(now, ended) }));
  return priceNumbersView(
    { subscriptions, trials: { allTime: trialRows, recent: trialRows.filter((row) => row.startedAt.getTime() >= since) }, runs },
    now,
  );
}
