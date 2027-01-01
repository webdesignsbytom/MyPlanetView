// Special offers for free members (HISTORY.md job 22; docs/API.md "Special offers"): the offer an
// account can use now, its Stripe coupon, and the daily run's emails. The rules are pure
// (utils/dealOffers.js) and the rows are domain/dealOffers.js's.
import { PAID_PLAN_IDS } from '../../utils/constants/plans.js';
import {
  DEAL_BUDGET_MS,
  DEAL_MAX_EMAILS,
  DEAL_PERCENT_OFF,
  dealCoupon,
  dealEmailWords,
  dealEndsAt,
  dealGapStart,
  dealSignedUpBefore,
  dealView,
  dealsMayGo,
} from '../../utils/dealOffers.js';
import { EMAIL_LISTS, isQuotaError, unsubscribeToken } from '../../utils/onThisDay.js';
import { claimDealOfferInDB, deleteDealOfferInDB, findDealCandidates, findKeptDealOffer, findRunningDealOffer } from '../../domain/dealOffers.js';
import { countPlacesLeft } from './founding.js';
import { planPriceId } from './stripe.js';
import { sendMemoryEmail } from '../email/emailHandler.js';
import { FRONTEND_ORIGINS } from '../../utils/config.js';
import { BusinessName, BusinessSiteUrl, BusinessUrl, FrontendUrl, LogoUrl } from '../../utils/constants/siteConstants.js';

const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;
// The API's own address (better-auth's), for the one-click unsubscribe link
const apiOrigin = () => (process.env.BETTER_AUTH_URL || siteOrigin()).replace(/\/+$/, '');
const secret = () => process.env.BETTER_AUTH_SECRET;

/** The offer the account can use now (never with a live subscription), or null. */
export const dealFor = async (userId, { hasSubscription = false, now = new Date() } = {}) =>
  hasSubscription ? null : findRunningDealOffer(userId, now);

/** GET /billing's `deal` (utils/dealOffers.js dealView, its prices in `currency`), or null. */
export const dealViewFor = async (userId, { hasSubscription = false, now = new Date(), currency } = {}) =>
  dealView(await dealFor(userId, { hasSubscription, now }), now, currency);

/**
 * GET /billing's `dealKept`: `{ percentOff, since }` while the account's live subscription is the
 * one that took an offer (its discount stands), else null.
 */
export async function keptDealView(userId, subscription, { live = false } = {}) {
  if (!live || !subscription?.stripeSubscriptionId) return null;
  const kept = await findKeptDealOffer(userId, subscription.stripeSubscriptionId);
  return kept ? { percentOff: kept.percentOff, since: kept.takenAt.toISOString() } : null;
}

const isMissing = (err) => err?.code === 'resource_missing' || err?.statusCode === 404;
const productOf = (price) => (typeof price?.product === 'string' ? price.product : price?.product?.id) || null;

/**
 * The Stripe coupon for the offer (`duration: forever`), made the first time it's needed: on the
 * paid plans' products only, so extra maps stay at their usual price (their products are read
 * from the four plan prices). Fixed id, so every Checkout shares it. -> its id
 */
export async function dealCouponId(stripe, percentOff = DEAL_PERCENT_OFF) {
  const { id, create } = dealCoupon(percentOff);
  try {
    await stripe.coupons.retrieve(id);
    return id;
  } catch (err) {
    if (!isMissing(err)) throw err;
  }
  const priceIds = PAID_PLAN_IDS.flatMap((plan) => ['MONTH', 'YEAR'].map((interval) => planPriceId(plan, interval))).filter(Boolean);
  const products = [...new Set((await Promise.all(priceIds.map((priceId) => stripe.prices.retrieve(priceId)))).map(productOf).filter(Boolean))];
  try {
    await stripe.coupons.create({ id, ...create, ...(products.length ? { applies_to: { products } } : {}) });
  } catch (err) {
    // Another Checkout made it a moment ago: the same coupon
    if (err?.code !== 'resource_already_exists') throw err;
  }
  return id;
}

/** The email's parts for one account's offer (for the template and the headers). */
export function dealEmail({ userId, name, offer, currency }, now = new Date()) {
  // Never billed (findDealCandidates), so the currency their profile keeps: the one they signed up
  // seeing, or picked since (docs/API.md "Prices in your currency")
  const words = dealEmailWords({ endsAt: offer.endsAt, percentOff: offer.percentOff, currency });
  const list = EMAIL_LISTS.offers;
  const u = encodeURIComponent(userId);
  const t = unsubscribeToken(userId, secret(), list);
  const oneClick = `${apiOrigin()}/api/emails/unsubscribe?u=${u}&t=${t}&l=${list}`;
  const firstName = String(name || '').trim().split(/\s+/)[0];
  return {
    subject: words.subject,
    context: {
      title: words.subject,
      preheader: words.preheader,
      headline: words.headline,
      greeting: firstName ? `Hello ${firstName},` : 'Hello,',
      percentOff: offer.percentOff,
      plans: words.plans,
      endsText: words.endsText,
      // The account page's plans; only the campaign tags, which the site's analytics keep
      offerUrl: `${siteOrigin()}/account?utm_source=email&utm_medium=email&utm_campaign=special-offer#account-plan`,
      unsubscribeUrl: `${siteOrigin()}/unsubscribe?u=${u}&t=${t}&l=${list}`,
      businessName: BusinessName,
      businessUrl: BusinessUrl,
      businessSiteUrl: BusinessSiteUrl,
      logoUrl: LogoUrl,
      year: now.getUTCFullYear(),
    },
    // One click in Gmail, Yahoo and others stops them (RFC 8058)
    headers: { 'List-Unsubscribe': `<${oneClick}>`, 'List-Unsubscribe-Post': 'List-Unsubscribe=One-Click' },
  };
}

/**
 * Send today's offers (the daily emails run). None while a founding place is left (`waiting`).
 * Each is claimed (its row made) before its email goes, and removed if the email doesn't, so it's
 * tried another day. -> `{ waiting, accounts, sent, skipped, complete, quotaReached }`: it stops at
 * `maxEmails`, at its time budget, or once Resend says the account's quota is used up.
 */
export async function sendDealEmails({ now = new Date(), budgetMs = DEAL_BUDGET_MS, maxEmails = DEAL_MAX_EMAILS } = {}) {
  const startedAt = Date.now();
  const totals = { waiting: false, accounts: 0, sent: 0, skipped: 0, complete: true, quotaReached: false };
  if (!dealsMayGo(await countPlacesLeft(now))) return { ...totals, waiting: true };
  const rows = await findDealCandidates({ now, signedUpBefore: dealSignedUpBefore(now), gapStart: dealGapStart(now) });
  totals.accounts = rows.length;
  for (const row of rows) {
    if (Date.now() - startedAt > budgetMs || totals.sent >= maxEmails) {
      totals.complete = false;
      break;
    }
    const offer = await claimDealOfferInDB({ userId: row.userId, percentOff: DEAL_PERCENT_OFF, sentAt: now, endsAt: dealEndsAt(now), gapStart: dealGapStart(now) });
    if (!offer) {
      totals.skipped += 1;
      continue;
    }
    const email = dealEmail({ userId: row.userId, name: row.name, offer, currency: row.currency }, now);
    const report = {};
    const sent = await sendMemoryEmail(row.email, email.subject, 'dealEmail', email.context, { headers: email.headers, report });
    if (sent) {
      totals.sent += 1;
      continue;
    }
    totals.skipped += 1;
    await deleteDealOfferInDB(offer.id);
    if (isQuotaError(report.error)) {
      totals.quotaReached = true;
      totals.complete = false;
      break;
    }
  }
  return totals;
}
