// One free trial per card (docs/API.md "Free trials"; 26 Dec 2026, the user's wish: a new email
// with the same card gets no second free trial). Stripe gives each card a fingerprint, the same
// whatever account gives it; a Checkout's free days on a card that had them on another account are
// cancelled before anything is charged, and the account is emailed. Rules in utils/trialCards.js.
import { findLatestTrialCard, findTrialCard, findTrialCardOwner, recordTrialCardInDB } from '../../domain/trialCards.js';
import { cardHashOf, paymentMethodFingerprint, startedWithFreeDays, trialRefusalView } from '../../utils/trialCards.js';
import { isEndedStatus, stripeIdOf } from '../../utils/stripeState.js';
import { runAfterResponse } from '../../utils/background.js';
import { stripeClient } from './stripe.js';
import { sendBillingEmail } from '../email/emailHandler.js';
import { planOf } from '../../utils/constants/plans.js';
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, FrontendUrl, LogoUrl } from '../../utils/constants/siteConstants.js';

const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;

/** The card the subscription was started on: its own default, else the customer's first card. */
async function paymentMethodOf(stripe, sub) {
  const own = sub.default_payment_method;
  if (own && typeof own === 'object') return own;
  if (typeof own === 'string' && own) return stripe.paymentMethods.retrieve(own);
  const customer = stripeIdOf(sub.customer);
  if (!customer) return null;
  const list = await stripe.customers.listPaymentMethods(customer, { limit: 1 });
  return list?.data?.[0] ?? null;
}

/** Ended at once: still in its free days, so nothing has been charged and nothing will be. */
async function cancelRefused(stripe, sub) {
  try {
    return await stripe.subscriptions.cancel(sub.id);
  } catch (err) {
    if (err?.code === 'resource_missing') return { ...sub, status: 'canceled' };
    // Another event's cancel got there first
    const now = await stripe.subscriptions.retrieve(sub.id).catch(() => null);
    if (isEndedStatus(now?.status)) return now;
    throw err;
  }
}

/** The email's parts, for the template. */
export function trialRefusedEmail({ name }, now = new Date()) {
  const subject = 'Your free trial wasn’t started';
  return {
    subject,
    context: {
      title: subject,
      preheader: 'This card has had a free trial already, so nothing was charged.',
      headline: subject,
      greeting: name ? `Hello ${name},` : 'Hello,',
      paidPlans: `${planOf('REGULAR').name} or ${planOf('PREMIUM').name}`,
      manageUrl: `${siteOrigin()}/account#account-plan-heading`,
      businessName: BusinessName,
      businessUrl: BusinessUrl,
      businessSiteUrl: BusinessSiteUrl,
      logoUrl: LogoUrl,
      year: now.getUTCFullYear(),
    },
  };
}

async function emailTrialRefused(userId) {
  const user = await findTrialCardOwner(userId);
  if (!user?.email) return false;
  const email = trialRefusedEmail({ name: user.name });
  return sendBillingEmail(user.email, email.subject, 'trialRefusedEmail', email.context);
}

/**
 * A subscription event's check (services/billing/subscriptions.js applyStripeSubscription): a
 * Checkout's free days on a card that had them on another account, or on one since deleted, are
 * refused. The subscription is cancelled at once, while nothing has been charged, and the account
 * emailed (once). The first event in its free days checks the card and records it; later events
 * find the record, so Stripe is asked once. A card Stripe gives no fingerprint for can't be told
 * apart, so it goes through. -> `{ subscription }`, the ended subscription, when refused; else null
 */
export async function refuseRepeatTrial(userId, sub, { deleted = false } = {}) {
  if (!userId || !startedWithFreeDays(sub)) return null;
  const known = await findTrialCard(sub.id);
  if (known && !known.refusedAt) return null;
  if (known) {
    // Refused before: kept ended, whatever this event says
    if (deleted || isEndedStatus(sub.status)) return { subscription: sub };
    return { subscription: await cancelRefused(await stripeClient(), sub) };
  }
  if (deleted || sub.status !== 'trialing') return null;
  const stripe = await stripeClient();
  const cardHash = cardHashOf(paymentMethodFingerprint(await paymentMethodOf(stripe, sub)));
  if (!cardHash) return null;
  const { row, created } = await recordTrialCardInDB({ stripeSubscriptionId: sub.id, userId, cardHash });
  if (!row.refusedAt) return null;
  const subscription = await cancelRefused(stripe, sub);
  if (created) runAfterResponse(emailTrialRefused(userId));
  return { subscription };
}

/** The pages' notice for an account: `{ at }` when its latest free days were refused today, else null. */
export async function trialRefusalFor(userId, now = new Date()) {
  return trialRefusalView(await findLatestTrialCard(userId), now);
}
