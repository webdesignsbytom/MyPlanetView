// Free trials (docs/API.md "Free trials"): what an account may try, recording a trial Stripe
// has started, and the two reminders before its first payment. The rules are pure
// (utils/trials.js); this reads their inputs. Starting one is Stripe's (controllers/billing.js).
import { findTrialNoticeCandidates, findTrialsForUser, claimTrialNoticeInDB, endTrialInDB, recordTrialInDB, releaseTrialNoticeInDB } from '../../domain/trials.js';
import { trialEndedAt, trialEnding } from '../../utils/priceNumbers.js';
import { loadUserPlan } from '../travel/plans.js';
import { hasPaidRunInDB } from '../../domain/subscriptionRuns.js';
import { TRIAL_NOTICE_BUDGET_MS, hasPaidForPlan, runningTrial, trialChoices, trialDaysLeft, trialNoticeDue, trialNoticeWords, trialOfSubscription } from '../../utils/trials.js';
import { isQuotaError } from '../../utils/onThisDay.js';
import { placeIsLive } from '../../utils/foundingPlaces.js';
import { currencyOf, planOf } from '../../utils/constants/plans.js';
import { sendBillingEmail } from '../email/emailHandler.js';
import { findTakenDealOffers } from '../../domain/dealOffers.js';
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, FrontendUrl, LogoUrl } from '../../utils/constants/siteConstants.js';

const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;

/**
 * An account's trials, from its plan state (loadUserPlan's) and its trial rows:
 * `{ choices, running }`. `choices`: the plans it may try now, none while a trial (or a promo
 * code's free month) runs, so free days never follow free days, and none once it has paid for a
 * plan (`paidRun`: one of its subscriptions' records was paid; utils/trials.js hasPaidForPlan);
 * `running`: `{ plan, endsAt, interval, cancelling, daysLeft }` or null.
 */
export function trialsFrom(state, trials, now = new Date(), { paidRun = false } = {}) {
  const running = runningTrial(state.subscription, now);
  return {
    choices: running ? [] : trialChoices({
      plan: state.plan,
      triedPlans: trials.map((t) => t.plan),
      subscriptionPlan: state.subscription?.plan ?? null,
      paidBefore: hasPaidForPlan({ paidRun, subscription: state.subscription }),
    }),
    running: running && { ...running, daysLeft: trialDaysLeft(running.endsAt, now) },
  };
}

/** An account's plan state and trials, read side by side. */
export async function loadTrials(userId, now = new Date()) {
  const [state, trials, paidRun] = await Promise.all([loadUserPlan(userId, now), findTrialsForUser(userId), hasPaidRunInDB(userId)]);
  return { state, trials: trialsFrom(state, trials, now, { paidRun }) };
}

/**
 * A Stripe subscription in its trial (from Checkout, a Business member's move to First Class,
 * or a promo code's free month): the plan is recorded as tried, so it's never offered again.
 * `state` is subscriptionStateFrom's view of it. -> the row, or null when it isn't in a trial
 */
export async function recordTrialFromStripe(userId, sub, state, now = new Date()) {
  const trial = trialOfSubscription(sub, state, now);
  return trial ? recordTrialInDB({ userId, ...trial }) : null;
}

/**
 * The account's trials that have ended, by what its subscription now is (`state`,
 * subscriptionStateFrom's; docs/history/HISTORY.md job 21): PAID once its first payment is taken, CANCELLED
 * once it ended or left the plan (utils/priceNumbers.js trialEnding). -> `[{ plan, outcome }]`
 * of those closed now
 */
export async function closeTrialsFromStripe(userId, state, { deleted = false, now = new Date() } = {}) {
  const closed = [];
  for (const trial of await findTrialsForUser(userId)) {
    const outcome = trialEnding(trial, state, { deleted });
    if (outcome && (await endTrialInDB({ id: trial.id, endedAt: trialEndedAt(trial, now), outcome }))) closed.push({ plan: trial.plan, outcome });
  }
  return closed;
}

/**
 * The reminder's parts, for the template (`founding`: the trial ends in the founding members'
 * price; `percentOff`: a special offer's coupon it took; `currency`: the one its subscription is
 * billed in).
 */
export function trialNoticeEmail({ plan, endsAt, kind, name, interval = 'MONTH', founding = false, currency = 'GBP', percentOff = null }, now = new Date()) {
  const words = trialNoticeWords({ plan, endsAt, kind, interval, founding, currency, percentOff, daysLeft: trialDaysLeft(endsAt, now) });
  return {
    subject: words.subject,
    context: {
      title: words.subject,
      preheader: `${words.charge} To stop it, cancel before then.`,
      headline: words.headline,
      greeting: name ? `Hello ${name},` : 'Hello,',
      charge: words.charge,
      planName: planOf(plan).name,
      manage: words.manage,
      manageUrl: `${siteOrigin()}/account#account-plan-heading`,
      businessName: BusinessName,
      businessUrl: BusinessUrl,
      businessSiteUrl: BusinessSiteUrl,
      logoUrl: LogoUrl,
      year: now.getUTCFullYear(),
    },
  };
}

/**
 * Send today's reminders: 7 days and 1 day before a trial's first payment, each claimed before
 * it's sent and given back if it doesn't go, so the next day's run sends it. Only while the trial
 * still runs: the subscription in its trial on that plan, not cancelled (nothing will be charged
 * then). Soonest-ending first.
 * -> `{ trials, sent, skipped, complete, quotaReached }`: it stops at `maxEmails`, at its time
 * budget (`complete` false: the rest go the next day), or once Resend says the account's quota is
 * used up
 */
export async function sendTrialNotices({ now = new Date(), maxEmails = Infinity, budgetMs = TRIAL_NOTICE_BUDGET_MS } = {}) {
  const startedAt = Date.now();
  const rows = await findTrialNoticeCandidates(now);
  const totals = { trials: rows.length, sent: 0, skipped: 0, complete: true, quotaReached: false };
  // The special offers their subscriptions took (HISTORY.md job 22), read once for them all: each
  // reminder names the offer's price, as its first payment is charged at it (31 Dec 2026, the bug hunt)
  const taken = rows.length ? await findTakenDealOffers([...new Set(rows.map((row) => row.userId))]) : [];
  const offerOf = (userId, subscriptionRef) => taken.find((offer) => offer.userId === userId && offer.subscriptionRef === subscriptionRef)?.percentOff ?? null;
  for (const trial of rows) {
    if (totals.sent >= maxEmails || Date.now() - startedAt > budgetMs) {
      totals.complete = false;
      break;
    }
    const kind = trialNoticeDue(trial, now);
    if (!kind) continue;
    const sub = trial.user?.subscription;
    if (sub?.status !== 'trialing' || sub.plan !== trial.plan || sub.cancelAtPeriodEnd) continue;
    if (!(await claimTrialNoticeInDB(trial.id, kind, now))) {
      totals.skipped += 1;
      continue;
    }
    // A trial on the founding members' price holds its place until then (docs/API.md "Founding
    // members' price"), and its reminder names that price
    const founding = placeIsLive(trial.user?.foundingPlace, now);
    const email = trialNoticeEmail(
      {
        plan: trial.plan,
        endsAt: trial.endsAt,
        kind,
        name: trial.user?.name,
        interval: sub.interval ?? 'MONTH',
        founding,
        currency: currencyOf(sub.currency) ?? 'GBP',
        percentOff: offerOf(trial.userId, sub.stripeSubscriptionId),
      },
      now
    );
    const report = {};
    const sent = await sendBillingEmail(trial.user.email, email.subject, 'trialEndingEmail', email.context, { report });
    if (sent) {
      totals.sent += 1;
      continue;
    }
    // Not sent: the claim goes back, so the next day's run sends it (1 Jan 2027, the bug hunt)
    totals.skipped += 1;
    await releaseTrialNoticeInDB(trial.id, kind, now);
    if (isQuotaError(report.error)) {
      totals.quotaReached = true;
      totals.complete = false;
      break;
    }
  }
  return totals;
}
