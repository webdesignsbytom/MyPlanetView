// Free trials of the paid plans (docs/API.md "Free trials"; 7 Dec 2026, the user's wishes: an
// Economy account sees "Try Business" and "Try First Class", a Business one only "Try First
// Class"; and a trial takes a card). 30 days, once per plan per account: Stripe's Checkout takes
// the card and charges the plan's price when they end, unless cancelled; a Business member's
// subscription moves to First Class in a trial of its own. The rules are a copy of the server's
// (server/src/utils/trials.js; the mock answers with them), compared by a test; the words are
// the site's.
import { DEFAULT_CURRENCY, PAID_PLAN_IDS, formatPrice, planOf, planPrice } from '@/utils/constants/plans';
import { formatDay } from '@/utils/functions/dates';
import { DAY_MS, HOUR_MS } from '@/utils/functions/time';
import { dealPricePence } from '@/utils/plans/dealOffers';

export const TRIAL_DAYS = 30;
export const TRIAL_NOTICE_DAYS = Object.freeze({ week: 7, day: 1 });

const time = (value) => (value instanceof Date ? value.getTime() : new Date(value).getTime());

/** When a trial started at `now` ends: 30 days on, to the second. */
export const trialEndsAt = (now = new Date()) => new Date(time(now) + TRIAL_DAYS * DAY_MS);

/**
 * The plans an account may try now, cheapest first: every paid plan above the plan in force,
 * never one it has tried, and never the plan of its subscription row or one below it, whatever
 * the row's status; none once it has paid for a plan (`paidBefore`, hasPaidForPlan: 28 Dec 2026,
 * the user's wish, a paying member is offered the upgrade alone).
 */
export function trialChoices({ plan = 'FREE', triedPlans = [], subscriptionPlan = null, paidBefore = false } = {}) {
  if (paidBefore) return [];
  const floor = Math.max(planOf(plan).rank, subscriptionPlan ? planOf(subscriptionPlan).rank : 0);
  return PAID_PLAN_IDS.filter((id) => planOf(id).rank > floor && !triedPlans.includes(id));
}

/**
 * Whether an account has ever paid for Business or First Class: one of its subscriptions was
 * paid on one (`paidRun`), or its subscription pays for one now (a free trial hasn't paid, extra
 * maps alone aren't a plan).
 */
export const hasPaidForPlan = ({ paidRun = false, subscription = null } = {}) =>
  Boolean(paidRun) || (['active', 'past_due'].includes(subscription?.status) && PAID_PLAN_IDS.includes(subscription?.plan));

/** Whole days left, rounded up (a trial ending in 3 hours has 1 left); 0 once it's ended. */
export const trialDaysLeft = (endsAt, now = new Date()) => Math.max(0, Math.ceil((time(endsAt) - time(now)) / DAY_MS));

/**
 * The account's trial, from its subscription: a paid plan in Stripe's trial, until the first
 * payment. -> `{ plan, endsAt, interval, cancelling }`, or null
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

/** The reminder a trial is due at `now`: 'week', 'day' or null (the server's daily emails). */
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
 * were left: "£5.99 a month"), else a special offer's when `percentOff` (the trial's `percentOff`:
 * its subscription took one; 31 Dec 2026, the bug hunt). The server's, compared by a test.
 */
export const trialPriceText = (plan, interval = 'MONTH', founding = false, currency = 'GBP', percentOff = null) => {
  const amount = !founding && percentOff > 0 ? dealPricePence(plan, interval, percentOff, currency) : planPrice(plan, interval, currency, { founding });
  return amount == null ? null : `${formatPrice(amount, currency)} a ${interval === 'YEAR' ? 'year' : 'month'}`;
};

// The site's words

/** A trial's button: "Try Business free". */
export const tryLabel = (planId) => `Try ${planOf(planId).name} free`;

/** "12 days left", "1 day left", or "ends today" (a trial's `daysLeft`). */
export const daysLeftWords = (daysLeft) => (daysLeft > 1 ? `${daysLeft} days left` : daysLeft === 1 ? '1 day left' : 'ends today');

/** The map's note and the account page's line: "First Class trial: 12 days left". */
export const trialNoteText = (trial) => `${planOf(trial.plan).name} trial: ${daysLeftWords(trial.daysLeft)}`;

/**
 * What happens when a running trial ends: "Then £7.99 a month from 6 January 2027." (a founding
 * trial adds ", your founding member’s price", one with a special offer ", your special offer’s
 * price"), or once cancelled, "It ends on 6 January 2027, and nothing will be charged."
 */
export const trialThenText = (trial) => {
  const day = trial.endsAt ? formatDay(trial.endsAt) : null;
  if (trial.cancelling) return `It ends${day ? ` on ${day}` : ''}, and nothing will be charged.`;
  const price = trialPriceText(trial.plan, trial.interval || 'MONTH', trial.founding, trial.currency || DEFAULT_CURRENCY, trial.percentOff);
  const kept = !price ? '' : trial.founding ? ', your founding member’s price' : trial.percentOff > 0 ? ', your special offer’s price' : '';
  return `Then ${price ?? 'its usual price'}${day ? ` from ${day}` : ''}${kept}.`;
};

/**
 * Said once a trial starts on the site (a Business member's move to First Class; any other
 * starts in Stripe's Checkout): "First Class is yours free until 6 January 2027. Then £7.99 a
 * month, unless you change plan or cancel before then."
 */
export const trialStartedText = (trial) => {
  const name = planOf(trial.plan).name;
  const until = trial.endsAt ? ` until ${formatDay(trial.endsAt)}` : ` for ${TRIAL_DAYS} days`;
  const price = trialPriceText(trial.plan, trial.interval || 'MONTH', trial.founding, trial.currency || DEFAULT_CURRENCY, trial.percentOff);
  return `${name} is yours free${until}. Then ${price ?? 'its usual price'}, unless you change plan or cancel before then.`;
};

/** A plan's trial, said where it's offered: "30 days free, then £5.99 a month. Cancel any time before then." */
export const trialPromise = (planId, interval = 'MONTH', currency = DEFAULT_CURRENCY) =>
  `${TRIAL_DAYS} days free, then ${trialPriceText(planId, interval, false, currency) ?? 'its usual price'}. Cancel any time before then.`;

/**
 * The free days a trial started now gives: a promo code's not yet used (GET /billing's
 * `promoTrial`) when longer, as a creator's 60 (the server's startTrialHandler), else 30.
 */
export const trialDaysFor = (billing) => Math.max(TRIAL_DAYS, billing?.promoTrial?.days ?? 0);

/** What a trial of `days` asks and promises, said wherever one is offered. */
export const trialPromiseText = (days = TRIAL_DAYS) =>
  `${days} days free, then the plan’s price, charged to your card when they end unless you cancel first. We email you a week before. Nothing you’ve added is ever deleted.`;

export const TRIAL_PROMISE = trialPromiseText();

// One free trial per card (26 Dec 2026, the user's wish; the server's utils/trialCards.js, compared
// by a test): a Checkout's free days on a card that had a free trial on another account are
// cancelled before anything is charged. How long the pages say so, and when (the mock answers with it)
export const TRIAL_REFUSAL_SHOWN_HOURS = 24;

/**
 * GET /billing's and GET /billing/trial's `trialRefused`: `{ at }` while the account's latest
 * free days were refused within the day and no plan has been paid for since, else null.
 */
export function trialRefusalView(latest, now = new Date(), { hasSubscription = false } = {}) {
  if (hasSubscription) return null;
  const at = latest?.refusedAt ? new Date(latest.refusedAt) : null;
  if (!at || Number.isNaN(at.getTime())) return null;
  const age = now.getTime() - at.getTime();
  return age >= 0 && age <= TRIAL_REFUSAL_SHOWN_HOURS * HOUR_MS ? { at: at.toISOString() } : null;
}

/** Said where Checkout comes back to, and on the account page, when a trial was refused. */
export const TRIAL_REFUSED_TEXT =
  'This card has had a free trial already, on another account, so this one wasn’t started and nothing was charged. Each card has one free trial; you can still choose a plan and pay from the first day.';
