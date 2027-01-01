// Free trials of the paid plans (docs/API.md "Free trials"; 7 Dec 2026, the user's wishes: an
// Economy account sees "Try Business" and "Try First Class", a Business one only "Try First
// Class"; and a trial takes a card: "the whole point is they sign up and forget to cancel").
// A trial is a Stripe subscription in its 30-day trial: Checkout takes the card, and Stripe
// charges the plan's price when the 30 days end unless it was cancelled. A Business member's
// subscription moves to First Class with a trial of its own. Stripe's `trialing` status
// already counts (utils/plans.js), so the plan in force needs no new rule. Each plan is tried
// once per account (the `PlanTrial` rows). Pure: callers load the account's plan, its trials
// and its subscription row. The client keeps a copy (utils/plans/trials.js), compared by a test.
import { PAID_PLAN_IDS, formatPrice, planOf, planPrice } from './constants/plans.js';
import { dealPricePence } from './dealOffers.js';
import { DAY_MS } from './time.js';
import { formatDay } from './dates.js';

export const TRIAL_DAYS = 30;
// The reminders before a trial's first payment (the daily emails run)
export const TRIAL_NOTICE_DAYS = Object.freeze({ week: 7, day: 1 });

// The daily emails run's time for the trials' reminders, soonest-ending first; what's left goes the
// next day (1 Jan 2027, the bug hunt: with none, a slow Resend ran the whole run past Vercel's 60
// seconds, and nothing after them went or was recorded)
export const TRIAL_NOTICE_BUDGET_MS = 15_000;

const time = (value) => (value instanceof Date ? value.getTime() : new Date(value).getTime());

/** When a trial started at `now` ends: 30 days on, to the second. */
export const trialEndsAt = (now = new Date()) => new Date(time(now) + TRIAL_DAYS * DAY_MS);

/**
 * The plans an account may try now, cheapest first: every paid plan above the plan in force
 * (`plan`: a Business member, paying or given it, tries First Class only; someone on a First
 * Class trial tries nothing), never one it has tried (`triedPlans`), and never the plan of its
 * subscription row or one below it, whatever the row's status (`subscriptionPlan`: an account
 * that has paid for Business, or had a promo code's free month of it, doesn't try it again).
 * An account that has ever paid for Business or First Class (`paidBefore`, hasPaidForPlan) tries
 * nothing (28 Dec 2026, the user's wish: "once they purchase an account they cant have another
 * offer. but free members can try business and first class upgrades for free"): a paying member
 * is offered the upgrade alone.
 */
export function trialChoices({ plan = 'FREE', triedPlans = [], subscriptionPlan = null, paidBefore = false } = {}) {
  if (paidBefore) return [];
  const floor = Math.max(planOf(plan).rank, subscriptionPlan ? planOf(subscriptionPlan).rank : 0);
  return PAID_PLAN_IDS.filter((id) => planOf(id).rank > floor && !triedPlans.includes(id));
}

/**
 * Whether an account has ever paid for Business or First Class: one of its subscriptions' records
 * was paid on one (`paidRun`: a SubscriptionRun's `paidAt`), or its subscription pays for one now
 * (`subscription`: its row; a free trial's `trialing` hasn't paid, extra maps alone aren't a plan).
 */
export const hasPaidForPlan = ({ paidRun = false, subscription = null } = {}) =>
  Boolean(paidRun) || (['active', 'past_due'].includes(subscription?.status) && PAID_PLAN_IDS.includes(subscription?.plan));

/** Whole days left, rounded up (a trial ending in 3 hours has 1 left); 0 once it's ended. */
export const trialDaysLeft = (endsAt, now = new Date()) => Math.max(0, Math.ceil((time(endsAt) - time(now)) / DAY_MS));

/**
 * The account's trial, from its Subscription row: a paid plan in Stripe's trial, until the
 * first payment (`currentPeriodEnd`). A promo code's free month is one too.
 * -> `{ plan, endsAt, interval, cancelling }` (`cancelling`: it was cancelled, so nothing will
 * be charged and the plan goes when the trial ends), or null
 */
export function runningTrial(subscription, now = new Date()) {
  const sub = subscription;
  if (sub?.status !== 'trialing' || !PAID_PLAN_IDS.includes(sub.plan) || !sub.currentPeriodEnd) return null;
  if (time(sub.currentPeriodEnd) <= time(now)) return null;
  return {
    plan: sub.plan,
    endsAt: new Date(time(sub.currentPeriodEnd)),
    interval: sub.interval ?? 'MONTH',
    cancelling: Boolean(sub.cancelAtPeriodEnd),
  };
}

/**
 * The trial a Stripe subscription is in, to record as tried (`sub`: Stripe's subscription;
 * `state`: subscriptionStateFrom's view of it). Only while it's `trialing` on a paid plan:
 * Stripe keeps `trial_end` on a subscription long after, whatever its plan by then.
 * -> `{ plan, startedAt, endsAt }`, or null
 */
export function trialOfSubscription(sub, state, now = new Date()) {
  if (state?.status !== 'trialing' || !PAID_PLAN_IDS.includes(state.plan) || !Number.isFinite(sub?.trial_end)) return null;
  const startedAt = Number.isFinite(sub.trial_start) ? new Date(sub.trial_start * 1000) : now;
  return { plan: state.plan, startedAt, endsAt: new Date(sub.trial_end * 1000) };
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

/**
 * A plan's price as the trial's end charges it, in the trial's `currency`: "£7.99 a month",
 * "$79.99 a year"; the founding members' price when `founding` (a trial started while places
 * were left: "£5.99 a month"), else a special offer's when `percentOff` (a trial started while one
 * ran, its coupon on the subscription: "£5.99 a month" for 25% off; 31 Dec 2026, the bug hunt).
 */
export const trialPriceText = (plan, interval = 'MONTH', founding = false, currency = 'GBP', percentOff = null) => {
  const amount = !founding && percentOff > 0 ? dealPricePence(plan, interval, percentOff, currency) : planPrice(plan, interval, currency, { founding });
  return amount == null ? null : `${formatPrice(amount, currency)} a ${interval === 'YEAR' ? 'year' : 'month'}`;
};

const dayWords = (date) => formatDay(date, { weekday: 'long', month: 'long', year: false });

/**
 * The reminder's words: `{ subject, headline, charge, manage }` ("Your First Class trial ends in
 * 7 days", "From Monday 6 January, First Class is £7.99 a month.", "Manage billing"). A trial
 * on the founding members' price (`founding`) says so: "…is £7.99 a month, your founding
 * member's price for as long as you keep paying, paid with the card you gave."; one with a special
 * offer's coupon (`percentOff`) gives that price: "…is £5.99 a month, 25% off for as long as you
 * keep paying…" (31 Dec 2026, the bug hunt: it gave the usual price). The week's reminder says
 * the days there are (`daysLeft`): one that failed to send goes again the next day, "in 6 days"
 * (1 Jan 2027, the bug hunt).
 */
export function trialNoticeWords({ plan, endsAt, kind, interval = 'MONTH', founding = false, currency = 'GBP', percentOff = null, daysLeft = TRIAL_NOTICE_DAYS.week }) {
  const name = planOf(plan).name;
  const when = kind === 'day' ? 'tomorrow' : `in ${daysLeft} days`;
  const price = trialPriceText(plan, interval, founding, currency, percentOff);
  const offer = !founding && percentOff > 0 && price;
  const kept = founding ? ', your founding member’s price for as long as you keep paying' : offer ? `, ${percentOff}% off for as long as you keep paying` : '';
  return {
    subject: `Your ${name} trial ends ${when}`,
    headline: `Your ${name} trial ends ${when}`,
    charge: `From ${dayWords(endsAt)}, ${name} is ${price ?? 'its usual price'}${kept}, paid with the card you gave.`,
    manage: 'Manage billing',
  };
}
