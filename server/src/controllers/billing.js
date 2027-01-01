// Plans and billing (docs/API.md, "Plans and billing"): the account's plan, Stripe
// Checkout, plan and extra-map changes, the customer portal, and the webhook.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createBillingEvent } from '../event/travelUtils.js';
import { OtherErrorEvent } from '../event/errorUtils.js';
import { FRONTEND_ORIGINS } from '../utils/config.js';
import { FrontendUrl } from '../utils/constants/siteConstants.js';
import {
  FREE_ECONOMY_MAPS, INCLUDED_MAPS,
  MAX_EXTRA_MAPS,
  PAID_PLAN_IDS,
  isBillingInterval,
  currencyOf,
  foundingPricesView,
  isPlanId,
  planOf,
  pricesView,
} from '../utils/constants/plans.js';
import { accountCurrency, currencyAsked } from '../services/billing/currency.js';
import { saveProfileCurrency } from '../domain/profiles.js';
import { hasLiveSubscription, liveStripeSubscription } from '../utils/stripeState.js';
import { isPortalFlow, portalSessionParams } from '../utils/billingPortal.js';
import { findSubscription, forgetStripeEvent, recordStripeEvent } from '../domain/billing.js';
import { ensureStripeCustomer } from '../services/billing/customers.js';
import { paymentsEnabled, planPriceId, stripeClient, verifyWebhookEvent } from '../services/billing/stripe.js';
import { applyStripeSubscription, latestSubscription, linkCheckoutSession, syncSubscriptionFromStripe } from '../services/billing/subscriptions.js';
import { extraMapsPriceFor, remoteLines } from '../services/billing/extraMapsPrice.js';
import { accountFoundingView, claimFoundingPrice, hasFoundingPrice, publicFoundingView } from '../services/billing/founding.js';
import { FOUNDING_COUNT_KEPT_SECONDS, checkoutExpiresAt } from '../utils/foundingPlaces.js';
import { checkoutReturnUrls } from '../utils/checkoutReturn.js';
import { promoTrialFor } from '../services/billing/promo.js';
import { loadTrials } from '../services/billing/trials.js';
import { latestTrialCard } from '../services/billing/trialCards.js';
import { FREE_DAYS_METADATA, trialRefusalView } from '../utils/trialCards.js';
import { TRIAL_DAYS, trialEndsAt } from '../utils/trials.js';
import { inviteOfferCouponId, inviteOfferFor } from '../services/billing/inviteOffer.js';
import { changeEndsInviteOffer } from '../utils/inviteOffer.js';
import { CHECKOUT_EVENTS } from '../utils/checkoutPayments.js';
import { dealCouponId, dealFor, dealViewFor, keptDealView } from '../services/billing/dealOffers.js';
import { badRequest, conflict, handler, reply } from './helpers/travel.js';
import { handleGiftCheckout, handleGiftRefund } from './gifts.js';
import { handleShopCheckout, handleShopRefund } from '../services/shop/orders.js';
import { cancelBountiesForRefund, countCreatorPayment } from '../services/billing/creatorBounties.js';
import { refundFirstPayment, refundOfferFor } from '../services/billing/planRefunds.js';

const D = DOMAINS.billing;

// Checkout and the portal come back to the account page, on the first FRONTEND_ORIGIN
const siteOrigin = () => FRONTEND_ORIGINS[0] ?? FrontendUrl;
const accountUrl = (query = '') => `${siteOrigin()}/account${query}`;

const paymentsOff = (req, res) => reply(res, new OtherErrorEvent(req.user, D, 503, EVENT_MESSAGES.paymentsOff, 'payments-off'));

const isQuantity = (value) => Number.isInteger(value) && value >= 0 && value <= MAX_EXTRA_MAPS;

/**
 * A running trial as replies show it: `{ plan, planName, endsAt, daysLeft, interval,
 * cancelling, founding, percentOff, currency }` (the first payment is on `endsAt`, at the plan's
 * price for `interval` in `currency`, the founding members' price when `founding`, else that much
 * off when `percentOff`, the special offer its subscription took, unless `cancelling`), or null. A
 * trial is a Stripe subscription, so `currency` is the one it's billed in.
 */
const trialView = (running, founding = false, currency = null, percentOff = null) =>
  running && {
    plan: running.plan,
    planName: planOf(running.plan).name,
    endsAt: running.endsAt,
    daysLeft: running.daysLeft,
    interval: running.interval,
    cancelling: running.cancelling,
    founding: Boolean(founding),
    // 31 Dec 2026, the bug hunt: a trial with a special offer said its usual price
    percentOff: !founding && percentOff > 0 ? percentOff : null,
    currency: currencyOf(currency) ?? 'GBP',
  };

/**
 * What GET /billing answers (also the reply to a plan or extra-map change, or a trial). `ask`: what
 * the request asks for (services/billing/currency.js currencyAsked), so every price is in the
 * currency the account sees (docs/API.md "Prices in your currency").
 */
async function billingView(userId, ask = {}) {
  const [{ state, trials }, offer, latestCard] = await Promise.all([loadTrials(userId), accountFoundingView(userId), latestTrialCard(userId)]);
  const sub = state.subscription;
  const { currency, fixed, saved } = await accountCurrency(userId, { ...ask, subscription: sub });
  const founding = offer && { ...offer, prices: foundingPricesView(currency) };
  const foundingPrice = ['MEMBER', 'HELD'].includes(founding?.standing);
  const dealKept = await keptDealView(userId, sub, { live: hasLiveSubscription(sub) });
  return {
    plan: state.plan,
    // The currency every price here is in, and whether it's fixed (billed in it: no other may be
    // chosen); `savedCurrency`, the one the profile keeps (the picker's last choice), or null
    currency,
    currencyFixed: fixed,
    savedCurrency: saved,
    planName: planOf(state.plan).name,
    source: state.source,
    // Free trials (docs/API.md "Free trials"): the plans it may try now (none with payments off:
    // a trial takes a card), and the one running
    trials: paymentsEnabled() ? trials.choices : [],
    trial: trialView(trials.running, foundingPrice, sub?.currency, dealKept?.percentOff),
    // `{ at }` when the latest Checkout's free days were refused today, as the card had a free trial
    // on another account (services/billing/trialCards.js); null otherwise
    trialRefused: trialRefusalView(latestCard, new Date(), { hasSubscription: hasLiveSubscription(sub) }),
    // The founding members' price (docs/API.md "Founding members' price"): `{ places, left,
    // standing, since, applies, prices }`, or null while the offer's off. `prices.plans` below
    // stay the usual prices; a member pays `founding.prices`, and so does the next plan chosen
    // while `applies`
    founding,
    // The subscription row's own plan, whatever's in force (FREE for extra maps alone)
    subscriptionPlan: sub?.plan ?? null,
    interval: sub?.interval ?? null,
    status: sub?.status ?? null,
    renewsAt: sub?.currentPeriodEnd ?? null,
    cancelAtPeriodEnd: sub?.cancelAtPeriodEnd ?? false,
    grant: state.grant ? { plan: state.grant.plan, endsAt: state.grant.endsAt } : null,
    // A promo code's free days not yet used, `{ code, days }`: the next paid Checkout gets them
    promoTrial: hasLiveSubscription(sub) ? null : await promoTrialFor(userId),
    // The invite offer, `{ plan, endsAt }`: half price for 3 months on that plan or a lower paid one
    inviteOffer: await inviteOfferFor(userId, { hasSubscription: hasLiveSubscription(sub) }),
    // A special offer (HISTORY.md job 22), `{ id, percentOff, endsAt, prices }`: its percentage off a
    // paid plan for as long as they keep it, if they subscribe before `endsAt`
    deal: await dealViewFor(userId, { hasSubscription: hasLiveSubscription(sub), currency }),
    // The offer this subscription took, `{ percentOff, since }`: what they pay is that much off
    dealKept,
    // "Cancel and refund" (docs/API.md "Refunds"), `{ until }`: the first payment given back and the
    // subscription ended now, offered until 14 days after that payment; null otherwise
    refund: await refundOfferFor(userId),
    includedMaps: INCLUDED_MAPS,
    // 3 free maps (19 Nov 2026), all on the plan since 25 Dec 2026, so none more on Economy (0)
    freeEconomyMaps: FREE_ECONOMY_MAPS,
    extraMapsPaid: state.extraMapsPaid,
    // Extra maps a complimentary membership gives free (3 Dec 2026), on top of those paid for
    extraMapsGiven: state.extraMapsGiven,
    ownedMaps: state.maps.length,
    // Which owned maps are on Economy (free) and which are locked
    economyMapIds: state.slots.economyIds,
    lockedMapIds: state.slots.lockedIds,
    // Whether a new map fits without paying (utils/mapSlots.js canCreate, the rule POST /maps
    // refuses by with a 402), so the new map form can say a 4th costs money before it's pressed
    // (2 Jan 2027, the browser test run's finding 35)
    canCreateMap: state.slots.canCreate,
    prices: pricesView(currency),
    paymentsEnabled: paymentsEnabled(),
  };
}

/**
 * A Checkout session for a new subscription: the plan line (none on FREE) and the
 * extra-map line. `trial` (`{ days, code, isTrial }`: a free trial, or a promo code's free
 * month) makes the first days free: Stripe still takes a card, and charges when they end unless
 * cancelled; a promo `code` goes in the subscription's metadata, so the webhook records the
 * month as used. A free trial's Checkout comes back to `?billing=trial`, a paid one's to
 * `?billing=success`.
 * One Stripe customer per account (made at the first Checkout and kept on its row), and one
 * open Checkout at a time: any other still open is expired first, so two tabs or a double
 * click can't pay for two subscriptions (17 Nov 2026, the audit). None at all while Stripe has a
 * live subscription for the customer, even one the row doesn't know of yet: it's recorded, and
 * the answer is `{ exists: true }` (the routes' 409); one refused as it's free days on a card that
 * had a free trial elsewhere is ended instead, and this one goes ahead.
 * A plan's line is at the founding members' price while the account has a place or one is left
 * for it (docs/API.md "Founding members' price"): claimed here and held while the Checkout is
 * open, which then expires after an hour instead of Stripe's usual day, so a Checkout never
 * finished gives its place back soon. Extra maps are always their usual price.
 * A special offer (`deal`, HISTORY.md job 22) is a coupon off the plan line for as long as the
 * subscription lives, never with the founding price or the invite offer; the subscription carries
 * its id, so the webhook marks it taken.
 * `currency`: the account's (services/billing/currency.js). Each Price has every currency as a
 * currency option (scripts/stripe-currencies.mjs), and the session charges this one.
 * `from: 'sign-up'` (the plan page straight after sign-up) comes back to the map's setup, or to
 * that page when cancelled, instead of the account page (utils/checkoutReturn.js).
 * -> `{ url }`, `{ exists: true }`, or null when a price id isn't configured
 */
async function createCheckout(user, { plan, interval, extraMaps, customerId, currency, trial = null, inviteOffer = null, deal = null, from = null }) {
  const lineItems = [];
  if (plan !== 'FREE') lineItems.push({ price: planPriceId(plan, interval), quantity: 1 });
  // At the price for the plan the account will be on, a free one counted (docs/API.md "Extra maps")
  if (extraMaps > 0) lineItems.push({ price: await extraMapsPriceFor(user.id, plan, interval), quantity: extraMaps });
  if (lineItems.some((item) => !item.price)) return null;
  const now = new Date();
  const stripe = await stripeClient();
  // Shared with a double click's Checkout, whose open session goes below
  const customer = await ensureStripeCustomer(stripe, user, customerId);
  // A Checkout already paid whose news hasn't arrived yet (Back from Stripe straight after paying,
  // then a plan chosen again; 26 Dec 2026): Stripe has its subscription, so it's recorded now and
  // no second one is started
  const live = liveStripeSubscription((await stripe.subscriptions.list({ customer, status: 'all', limit: 10 }))?.data);
  // Unless it's free days on a card that had a free trial on another account, refused (and
  // ended) just now: then this Checkout goes ahead (services/billing/trialCards.js)
  if (live && !(await applyStripeSubscription(live))?.trialRefused) return { exists: true };
  const founding = plan !== 'FREE' && (await claimFoundingPrice(user.id, { now }));
  if (founding) lineItems[0].price = planPriceId(plan, interval, { founding: true });
  const open = await stripe.checkout.sessions.list({ customer, status: 'open', limit: 10 });
  for (const session of open?.data ?? []) await stripe.checkout.sessions.expire(session.id);
  // The invite offer: half price for 3 months (a fixed amount off a yearly plan's first year)
  const inviteCoupon = inviteOffer ? await inviteOfferCouponId(stripe, plan, interval, currency) : null;
  // A special offer: its percentage off for as long as they keep the plan, on a plan line at its
  // usual price only (the founding price is the same discount already), and one offer at a time
  const dealTaken = deal && plan !== 'FREE' && !founding && !inviteCoupon ? deal : null;
  const coupon = inviteCoupon ?? (dealTaken ? await dealCouponId(stripe, dealTaken.percentOff) : null);
  const session = await stripe.checkout.sessions.create({
    mode: 'subscription',
    currency: (currencyOf(currency) ?? 'GBP').toLowerCase(),
    line_items: lineItems,
    client_reference_id: user.id,
    metadata: { userId: user.id },
    ...(coupon ? { discounts: [{ coupon }] } : {}),
    subscription_data: {
      metadata: {
        userId: user.id,
        ...(trial?.code ? { promoCode: trial.code } : {}),
        ...(inviteCoupon ? { inviteOffer: inviteOffer.plan } : {}),
        ...(dealTaken ? { deal: dealTaken.id } : {}),
        ...(founding ? { founding: '1' } : {}),
        // Free days: its card is checked, one free trial per card (services/billing/trialCards.js)
        ...(trial ? { [FREE_DAYS_METADATA]: '1' } : {}),
      },
      ...(trial ? { trial_period_days: trial.days } : {}),
    },
    ...(trial ? { payment_method_collection: 'always' } : {}),
    ...(founding ? { expires_at: Math.floor(checkoutExpiresAt(now).getTime() / 1000) } : {}),
    customer,
    // Any free days, a promo code's free month too, come back as a trial: nothing was paid
    ...checkoutReturnUrls(siteOrigin(), { from, isTrial: Boolean(trial) }),
  });
  return { url: session.url };
}

/** The live subscription's two lines, as Stripe has them now, and its metadata. */
/**
 * A change on a paying subscription is invoiced at once (28 Dec 2026, the user's decision): a move
 * up or more extra maps charged today for the time left, a move down's credit kept by Stripe for
 * the next payment. Left to Stripe, it all waited for the next invoice, up to a year away, so a
 * yearly member could move up, cancel and never pay. A free trial carries on unpaid.
 */
const billedNow = (sub) => (sub.status === 'trialing' ? {} : { proration_behavior: 'always_invoice' });

/** Change the live subscription's lines (prorated), then record what Stripe answers. */
async function updateSubscription(stripe, sub, items, extra = {}) {
  const updated = await stripe.subscriptions.update(sub.stripeSubscriptionId, {
    items,
    proration_behavior: 'create_prorations',
    ...extra,
  });
  await applyStripeSubscription(updated);
  return updated;
}

// GET /billing?currency=&guess= (docs/API.md "Prices in your currency"): `currency` the picker's
// choice in this browser, `guess` the browser's own from its time zone
export const getBillingHandler = handler(D, 'Get billing', async (req, res) =>
  sendDataResponse(res, 200, await billingView(req.user.id, currencyAsked(req)))
);

// POST /billing/sync `{ currency?, currencyGuess? }` (27 Dec 2026): back from Checkout, the
// subscription Stripe has for the account, recorded now rather than when Stripe's notice comes
// (services/billing/subscriptions.js syncSubscriptionFromStripe). -> the billing view, as GET /billing
export const syncBillingHandler = handler(D, 'Sync billing', async (req, res) => {
  const applied = await syncSubscriptionFromStripe(req.user.id);
  if (applied?.subscription) {
    const s = applied.subscription;
    logEvent(createBillingEvent({ user: req.user, action: 'Subscription Synced', detail: `plan=${s.plan} extraMaps=${s.extraMaps} status=${s.status}` }));
  }
  return sendDataResponse(res, 200, await billingView(req.user.id, currencyAsked(req)));
});

const REFUND_ERRORS = {
  none: EVENT_MESSAGES.refundNotOffered,
  used: EVENT_MESSAGES.refundNotOffered,
  card: EVENT_MESSAGES.refundCardUsed,
  busy: EVENT_MESSAGES.refundBusy,
  nothing: EVENT_MESSAGES.refundNothing,
};

// POST /billing/refund `{ currency?, currencyGuess? }` (docs/API.md "Refunds"; 28 Dec 2026): within 14
// days of the account's first payment, its subscription's payments are given back and it ends now,
// so the account is on Economy (services/billing/planRefunds.js). No verified email, as whoever paid
// can always cancel. -> `{ billing, refunded: { amount, currency } }` (`amount` in the currency's
// smallest unit); 409 when it isn't offered, or the card had a refund on another account
export const refundPlanHandler = handler(D, 'Refund plan', async (req, res) => {
  if (!paymentsEnabled()) return paymentsOff(req, res);
  const result = await refundFirstPayment(req.user.id);
  if (result.error) return conflict(req, res, D, REFUND_ERRORS[result.error] ?? EVENT_MESSAGES.refundNotOffered);
  const { amount, currency } = result.refunded;
  logEvent(createBillingEvent({ user: req.user, action: 'Plan Refunded', detail: `amount=${amount} currency=${currency}` }));
  return sendDataResponse(res, 200, { billing: await billingView(req.user.id, currencyAsked(req)), refunded: result.refunded });
});

// PUT /billing/currency `{ currency }` (docs/API.md "Prices in your currency"): the currency the
// account sees prices in, kept on its profile, so its other devices and emails follow. Once it's
// billed in one, that one stays whatever it keeps (`fixed`). -> `{ currency, fixed }`
export const setCurrencyHandler = handler(D, 'Set currency', async (req, res) => {
  const chosen = currencyOf(req.body?.currency);
  if (!chosen) return badRequest(req, res, D, EVENT_MESSAGES.invalidCurrency);
  await saveProfileCurrency(req.user.id, chosen.toLowerCase());
  const { currency, fixed } = await accountCurrency(req.user.id, { asked: chosen });
  return sendDataResponse(res, 200, { currency, fixed });
});

// GET /billing/trial -> `{ trial, trialRefused }`: the account's running trial, or null (the map's
// note of the days left reads this alone, not the whole of GET /billing), and `{ at }` when its
// latest Checkout's free days were refused today (the welcome page, back from Checkout)
export const getTrialHandler = handler(D, 'Get trial', async (req, res) => {
  const [{ state, trials }, latestCard] = await Promise.all([loadTrials(req.user.id), latestTrialCard(req.user.id)]);
  const live = hasLiveSubscription(state.subscription);
  const [founding, kept] = trials.running
    ? await Promise.all([hasFoundingPrice(req.user.id), keptDealView(req.user.id, state.subscription, { live })])
    : [false, null];
  const trialRefused = trialRefusalView(latestCard, new Date(), { hasSubscription: live });
  return sendDataResponse(res, 200, { trial: trialView(trials.running, founding, state.subscription?.currency, kept?.percentOff), trialRefused });
});

// GET /billing/deal -> `{ deal }`: the account's running special offer (HISTORY.md job 22), or null
// (the map's note reads this alone, not the whole of GET /billing)
export const getDealHandler = handler(D, 'Get special offer', async (req, res) => {
  const sub = await findSubscription(req.user.id);
  const { currency } = await accountCurrency(req.user.id, { ...currencyAsked(req), subscription: sub });
  return sendDataResponse(res, 200, { deal: await dealViewFor(req.user.id, { hasSubscription: hasLiveSubscription(sub), currency }) });
});

// GET /billing/founding?currency= (anyone, no sign-in; docs/API.md "Founding members' price"):
// the offer as the Pricing page shows it, `{ founding: { places, left, currency, prices } | null }`,
// `prices` in `currency` (US dollars unless given). The count is kept a minute, so the answer is
// too (the same for everyone asking for that currency, so a CDN may keep it).
export const getFoundingHandler = handler(D, 'Get founding offer', async (req, res) => {
  const founding = await publicFoundingView(new Date(), currencyOf(req.query?.currency) ?? undefined);
  // Only once counted: a failure is never kept
  res.set('Cache-Control', `public, max-age=${FOUNDING_COUNT_KEPT_SECONDS}`);
  return sendDataResponse(res, 200, { founding });
});

// POST /billing/trials `{ plan, interval, from? }` (docs/API.md "Free trials"; 7 Dec 2026, the user:
// a trial takes a card): 30 days of Business or First Class, then the plan's price at
// `interval` (MONTH unless given) unless cancelled. With no live subscription, a Checkout with
// the trial -> 200 `{ url }`: Stripe takes the card, and the webhook records the trial. A live
// subscription (extra maps alone: an account that has paid for a plan tries nothing, 28 Dec
// 2026) moves to the plan at once, in a trial of its own -> 200 `{ billing }`. 409 when the
// account may not try it now: it has the plan or a better one, has tried it, or has paid for a
// plan before (utils/trials.js trialChoices).
export const startTrialHandler = handler(D, 'Start trial', async (req, res) => {
  if (!paymentsEnabled()) return paymentsOff(req, res);
  const plan = req.body?.plan;
  const interval = req.body?.interval ?? 'MONTH';
  if (!PAID_PLAN_IDS.includes(plan)) return badRequest(req, res, D, EVENT_MESSAGES.invalidTrialPlan);
  if (!isBillingInterval(interval)) return badRequest(req, res, D, EVENT_MESSAGES.invalidPlan);
  const { trials } = await loadTrials(req.user.id);
  if (!trials.choices.includes(plan)) return conflict(req, res, D, EVENT_MESSAGES.trialNotAvailable);

  const sub = await findSubscription(req.user.id);
  if (hasLiveSubscription(sub)) {
    if (sub.status === 'paused') return conflict(req, res, D, EVENT_MESSAGES.subscriptionPaused);
    // Paid on the subscription's own interval, as its other lines are
    const paidEvery = sub.interval ?? interval;
    if (!planPriceId(plan, paidEvery)) return paymentsOff(req, res);
    // A trial started while places are left ends in the founding members' price, and a founding
    // member's keeps theirs (docs/API.md "Founding members' price")
    const founding = await claimFoundingPrice(req.user.id);
    const price = planPriceId(plan, paidEvery, { founding });
    const stripe = await stripeClient();
    const { planItem, extraItem } = await remoteLines(stripe, sub.stripeSubscriptionId);
    const items = [planItem ? { id: planItem.id, price, quantity: 1 } : { price, quantity: 1 }];
    if (extraItem) {
      const extraPrice = await extraMapsPriceFor(req.user.id, plan, paidEvery);
      if (!extraPrice) return paymentsOff(req, res);
      items.push({ id: extraItem.id, price: extraPrice, quantity: extraItem.quantity });
    }
    await updateSubscription(stripe, sub, items, { trial_end: Math.floor(trialEndsAt().getTime() / 1000) });
    logEvent(createBillingEvent({ user: req.user, action: 'Trial Started', detail: `plan=${plan} interval=${paidEvery} subscription` }));
    return sendDataResponse(res, 200, { billing: await billingView(req.user.id, currencyAsked(req)) });
  }

  // A promo code's free days not yet used are this trial, marked used with it: a creator's code
  // gives 60, longer than the trial's 30 (9 Dec 2026, the user's decision), a member's 30
  const promo = await promoTrialFor(req.user.id, plan);
  // A trial started while a special offer runs ends in the offer's price (HISTORY.md job 22)
  const deal = await dealFor(req.user.id);
  const { currency } = await accountCurrency(req.user.id, { ...currencyAsked(req), subscription: sub });
  const checkout = await createCheckout(req.user, {
    plan,
    interval,
    extraMaps: 0,
    customerId: sub?.stripeCustomerId,
    currency,
    trial: { days: Math.max(TRIAL_DAYS, promo?.days ?? 0), code: promo?.code ?? null, isTrial: true },
    deal,
    from: req.body?.from,
  });
  if (!checkout) return paymentsOff(req, res);
  if (checkout.exists) return conflict(req, res, D, EVENT_MESSAGES.subscriptionExists);
  logEvent(createBillingEvent({ user: req.user, action: 'Trial Checkout Started', detail: `plan=${plan} interval=${interval} currency=${currency}${deal ? ' deal' : ''}` }));
  return sendDataResponse(res, 200, checkout);
});

// `{ plan, interval, extraMaps, from? }`: FREE means extra maps only. 409 when the account
// already has a subscription (change-plan and extra-maps change it).
export const checkoutHandler = handler(D, 'Checkout', async (req, res) => {
  if (!paymentsEnabled()) return paymentsOff(req, res);
  const body = req.body || {};
  const extraMaps = body.extraMaps ?? 0;
  if (!isPlanId(body.plan) || !isBillingInterval(body.interval)) return badRequest(req, res, D, EVENT_MESSAGES.invalidPlan);
  if (!isQuantity(extraMaps)) return badRequest(req, res, D, EVENT_MESSAGES.invalidExtraMaps);
  if (body.plan === 'FREE' && extraMaps === 0) return badRequest(req, res, D, EVENT_MESSAGES.nothingToBuy);

  const sub = await findSubscription(req.user.id);
  if (hasLiveSubscription(sub)) return conflict(req, res, D, EVENT_MESSAGES.subscriptionExists);

  // A promo code's free days (a creator's 60, a member's 30), on a paid plan (docs/API.md,
  // "Promo codes"). Not with extra maps in the same Checkout: a trial covers every line, so
  // they'd be free too; the days stay for a later Checkout of the plan alone.
  const trial = extraMaps > 0 ? null : await promoTrialFor(req.user.id, body.plan);
  // The invite offer, on its plan or a lower paid one, likewise not with extra maps (a coupon
  // would halve them too) and never with a free month (utils/inviteOffer.js)
  const inviteOffer = extraMaps > 0 || trial ? null : await inviteOfferFor(req.user.id, { plan: body.plan });
  // A special offer (HISTORY.md job 22) on a paid plan: off the plan line only, so extra maps in the
  // same Checkout stay at their usual price
  const deal = body.plan === 'FREE' ? null : await dealFor(req.user.id);
  const { currency } = await accountCurrency(req.user.id, { ...currencyAsked(req), subscription: sub });
  const checkout = await createCheckout(req.user, {
    plan: body.plan,
    interval: body.interval,
    extraMaps,
    customerId: sub?.stripeCustomerId,
    currency,
    trial,
    inviteOffer,
    deal,
    from: body.from,
  });
  if (!checkout) return paymentsOff(req, res);
  if (checkout.exists) return conflict(req, res, D, EVENT_MESSAGES.subscriptionExists);
  const trialDetail = (trial ? ` trialDays=${trial.days}` : '') + (inviteOffer ? ' inviteOffer' : '') + (deal ? ' deal' : '');
  logEvent(createBillingEvent({ user: req.user, action: 'Checkout Started', detail: `plan=${body.plan} interval=${body.interval} extraMaps=${extraMaps} currency=${currency}${trialDetail}` }));
  return sendDataResponse(res, 200, checkout);
});

// `{ plan, interval }`: the plan line changes (prorated); the extra-map line keeps its
// quantity, on the new interval and the new plan's extra-map price. FREE drops the plan
// line, which needs extra maps to keep the subscription (else cancel in the portal).
export const changePlanHandler = handler(D, 'Change plan', async (req, res) => {
  if (!paymentsEnabled()) return paymentsOff(req, res);
  const { plan, interval } = req.body || {};
  if (!isPlanId(plan) || !isBillingInterval(interval)) return badRequest(req, res, D, EVENT_MESSAGES.invalidPlan);
  const sub = await findSubscription(req.user.id);
  if (!hasLiveSubscription(sub)) return conflict(req, res, D, EVENT_MESSAGES.noSubscription);
  // A paused subscription charges nothing, so nothing on it changes until it's resumed
  if (sub.status === 'paused') return conflict(req, res, D, EVENT_MESSAGES.subscriptionPaused);

  const stripe = await stripeClient();
  const { planItem, extraItem, metadata } = await remoteLines(stripe, sub.stripeSubscriptionId);
  if (plan === 'FREE' && !(extraItem?.quantity > 0)) return conflict(req, res, D, EVENT_MESSAGES.cancelInPortal);

  const items = [];
  if (plan === 'FREE') {
    if (planItem) items.push({ id: planItem.id, deleted: true });
  } else {
    if (!planPriceId(plan, interval)) return paymentsOff(req, res);
    // A founding member keeps the founding price on any change of plan while the subscription
    // lives; anyone else gets it while places are left (docs/API.md "Founding members' price")
    const founding = await claimFoundingPrice(req.user.id);
    const price = planPriceId(plan, interval, { founding });
    items.push(planItem ? { id: planItem.id, price, quantity: 1 } : { price, quantity: 1 });
  }
  if (extraItem) {
    const price = await extraMapsPriceFor(req.user.id, plan, interval);
    if (!price) return paymentsOff(req, res);
    items.push({ id: extraItem.id, price, quantity: extraItem.quantity });
  }

  // A new plan ends a promo code's free month: paid from now (17 Nov 2026, the audit: the
  // rest of a Business free month could be had on First Class)
  const endsTrial = sub.status === 'trialing' && plan !== sub.plan;
  // The invite offer's half price ends on a change it doesn't cover: to yearly, to a plan above
  // its own, or to extra maps alone (31 Dec 2026, the bug hunt: its coupon halved a whole year).
  // Its subscription carries no other discount (one offer at a time), so all of them go.
  const endsOffer = changeEndsInviteOffer({ offerPlan: metadata.inviteOffer, plan, interval });
  await updateSubscription(stripe, sub, items, {
    ...(endsTrial ? { trial_end: 'now' } : {}),
    ...(endsOffer ? { discounts: '' } : {}),
    ...billedNow(sub),
  });
  logEvent(createBillingEvent({ user: req.user, action: 'Plan Change Success', detail: `plan=${plan} interval=${interval}` }));
  return sendDataResponse(res, 200, { billing: await billingView(req.user.id, currencyAsked(req)) });
});

// `{ quantity, interval? }`: how many extra maps the live subscription pays for
// (prorated). With no subscription, a Checkout for them (`interval`, MONTH by default).
export const extraMapsHandler = handler(D, 'Extra maps', async (req, res) => {
  if (!paymentsEnabled()) return paymentsOff(req, res);
  const body = req.body || {};
  const { quantity } = body;
  if (!isQuantity(quantity)) return badRequest(req, res, D, EVENT_MESSAGES.invalidExtraMaps);
  const sub = await findSubscription(req.user.id);

  if (!hasLiveSubscription(sub)) {
    const interval = body.interval ?? 'MONTH';
    if (!isBillingInterval(interval)) return badRequest(req, res, D, EVENT_MESSAGES.invalidPlan);
    if (quantity === 0) return badRequest(req, res, D, EVENT_MESSAGES.nothingToBuy);
    const { currency } = await accountCurrency(req.user.id, { ...currencyAsked(req), subscription: sub });
    const checkout = await createCheckout(req.user, { plan: 'FREE', interval, extraMaps: quantity, customerId: sub?.stripeCustomerId, currency });
    if (!checkout) return paymentsOff(req, res);
    if (checkout.exists) return conflict(req, res, D, EVENT_MESSAGES.subscriptionExists);
    logEvent(createBillingEvent({ user: req.user, action: 'Checkout Started', detail: `plan=FREE interval=${interval} extraMaps=${quantity} currency=${currency}` }));
    return sendDataResponse(res, 200, checkout);
  }

  if (sub.status === 'paused') return conflict(req, res, D, EVENT_MESSAGES.subscriptionPaused);
  // A free month covers every line: extra maps wait until it ends (17 Nov 2026, the audit)
  if (sub.status === 'trialing' && quantity > (sub.extraMaps ?? 0)) return conflict(req, res, D, EVENT_MESSAGES.extraMapsAfterFreeMonth);

  const stripe = await stripeClient();
  const { planItem, extraItem } = await remoteLines(stripe, sub.stripeSubscriptionId);
  let items = null;
  if (quantity === 0) {
    if (extraItem && !planItem) return conflict(req, res, D, EVENT_MESSAGES.cancelInPortal);
    if (extraItem) items = [{ id: extraItem.id, deleted: true }];
  } else if (extraItem) {
    items = [{ id: extraItem.id, quantity }];
  } else {
    const price = await extraMapsPriceFor(req.user.id, sub.plan, sub.interval ?? 'MONTH');
    if (!price) return paymentsOff(req, res);
    items = [{ price, quantity }];
  }

  if (items) {
    await updateSubscription(stripe, sub, items, billedNow(sub));
    logEvent(createBillingEvent({ user: req.user, action: 'Extra Maps Success', detail: `extraMaps=${quantity}` }));
  }
  return sendDataResponse(res, 200, { billing: await billingView(req.user.id, currencyAsked(req)) });
});

// Stripe's customer portal: payment method, invoices, cancelling. `{ flow: 'cancel' }` opens it
// on cancelling the subscription (the account page's Economy ticket, 24 Dec 2026, the user's
// wish): Stripe stops it at the end of the time paid for, then the account is on Economy, and
// comes back to the account page (utils/billingPortal.js)
export const portalHandler = handler(D, 'Billing portal', async (req, res) => {
  if (!paymentsEnabled()) return paymentsOff(req, res);
  const flow = req.body?.flow;
  if (!isPortalFlow(flow)) return badRequest(req, res, D, EVENT_MESSAGES.invalidPortalFlow);
  const sub = await findSubscription(req.user.id);
  if (!sub?.stripeCustomerId) return conflict(req, res, D, EVENT_MESSAGES.noBillingAccount);
  if (flow === 'cancel') {
    if (!hasLiveSubscription(sub)) return conflict(req, res, D, EVENT_MESSAGES.noSubscription);
    if (sub.cancelAtPeriodEnd) return conflict(req, res, D, EVENT_MESSAGES.alreadyStopping);
  }
  const stripe = await stripeClient();
  const session = await stripe.billingPortal.sessions.create(
    // Back on the account page's plan, with what was changed there recorded (28 Dec 2026: it came
    // back at the page's top)
    portalSessionParams({ customerId: sub.stripeCustomerId, subscriptionId: sub.stripeSubscriptionId, returnUrl: accountUrl('?billing=portal'), flow }),
  );
  return sendDataResponse(res, 200, { url: session.url });
});

// ── Webhook ──────────────────────────────────────────────────────────────────

const SUBSCRIPTION_EVENTS = new Set([
  'customer.subscription.created',
  'customer.subscription.updated',
  'customer.subscription.deleted',
]);

async function handleStripeEvent(event) {
  const object = event.data?.object;
  if (CHECKOUT_EVENTS.includes(event.type)) {
    // A gift's one-off payment (docs/API.md "Gifts"): its own handling, nothing to link. Paid by
    // a bank debit, its money clears days later, or doesn't (docs/API.md "Late payments")
    if (await handleGiftCheckout(object, event.type)) return;
    // A print shop order (docs/API.md "The print shop"): paid, then sent to Printful
    if (await handleShopCheckout(object, event.type)) return;
    // A subscription's late first payment: its own events say what it did
    if (event.type !== 'checkout.session.completed') return;
    const userId = await linkCheckoutSession(object);
    if (userId) logEvent(createBillingEvent({ user: { id: userId }, action: 'Checkout Completed', detail: `event=${event.id}` }));
    return;
  }
  if (SUBSCRIPTION_EVENTS.has(event.type)) {
    // Stripe's subscription as it is now, not as this (perhaps late) event saw it
    const current = await latestSubscription(object);
    const applied = await applyStripeSubscription(current, { deleted: event.type === 'customer.subscription.deleted' });
    if (applied?.trialRefused) {
      const place = applied.founding?.action ? ` founding=${applied.founding.action}` : '';
      logEvent(createBillingEvent({
        user: { id: applied.userId },
        action: 'Trial Refused',
        detail: `${event.type} subscription=${applied.trialRefused} card had a trial${place}`,
      }));
      return;
    }
    if (applied?.duplicate) {
      logEvent(createBillingEvent({
        user: { id: applied.userId },
        action: 'Duplicate Subscription Cancelled',
        detail: `${event.type} subscription=${applied.duplicate} refunded=${applied.refunded ?? 0}`,
      }));
      return;
    }
    if (applied) {
      const s = applied.subscription;
      const place = applied.founding?.action ? ` founding=${applied.founding.action}` : '';
      logEvent(createBillingEvent({
        user: { id: applied.userId },
        action: 'Subscription Updated',
        detail: `${event.type} plan=${s.plan} extraMaps=${s.extraMaps} status=${s.status}${place}`,
      }));
      // A founding price paid or held with every place already taken (a hold that lapsed while
      // its payment went through): honoured, and said, as it makes one more than the 500
      if (applied.founding?.overflow) {
        logEvent(createBillingEvent({ user: { id: applied.userId }, action: 'Founding Place Over The Limit', detail: `${event.type} subscription=${current?.id}` }));
      }
    }
  }
  // A payment: counted towards the bounty of the creator whose code the payer signed up with
  // (docs/API.md "Creator payouts"; add `invoice.paid` to the webhook's events in Stripe)
  if (event.type === 'invoice.paid') {
    const counted = await countCreatorPayment(object);
    if (counted?.changed) {
      const { bounty } = counted;
      const action = bounty.heldAt ? 'Creator Bounty Held' : bounty.earnedAt ? 'Creator Bounty Earned' : 'Creator Bounty Payment Counted';
      logEvent(createBillingEvent({ user: { id: bounty.followerId }, action, id: bounty.id, detail: `code=${bounty.promoCodeId} plan=${bounty.plan}` }));
    }
    return;
  }
  // A refund: a gift not yet redeemed stops working, a print shop order refunded in full is
  // over, and a creator's bounty for one of the payments it counted is cancelled
  // (subscriptions' refunds change nothing else here)
  if (event.type === 'charge.refunded') {
    await handleGiftRefund(object);
    await handleShopRefund(object);
    for (const bounty of await cancelBountiesForRefund(object)) {
      logEvent(createBillingEvent({ user: null, action: 'Creator Bounty Refunded', id: bounty.id, detail: `code=${bounty.promoCodeId}` }));
    }
    return;
  }
  // Anything else is recorded (so a retry is skipped) and ignored
}

/**
 * POST /api/billing/webhook, mounted with a raw body before express.json (server.js):
 * the signature is checked against the exact bytes Stripe sent. The event id is recorded
 * first, so a retried event changes nothing; if handling fails the record is removed
 * and the answer is 500, so Stripe's retry runs it again.
 */
export async function stripeWebhookHandler(req, res) {
  if (!process.env.STRIPE_WEBHOOK_SECRET) return sendMessageResponse(res, 503, EVENT_MESSAGES.paymentsOff);
  let event;
  try {
    if (!Buffer.isBuffer(req.body)) throw new Error('no raw body');
    event = await verifyWebhookEvent(req.body, req.get('stripe-signature'));
  } catch {
    return sendMessageResponse(res, 400, 'Invalid webhook signature.');
  }
  // Every Stripe event has an id (evt_...): it's what makes a retry harmless
  if (typeof event?.id !== 'string' || !event.id || event.id.length > 255) {
    return sendMessageResponse(res, 400, 'Invalid webhook event.');
  }

  try {
    if (!(await recordStripeEvent({ id: event.id, type: String(event.type).slice(0, 100) }))) {
      return sendDataResponse(res, 200, { received: true, duplicate: true });
    }
  } catch (err) {
    console.error('[billing] webhook record failed:', err?.message);
    return sendMessageResponse(res, 500, 'Webhook failed.');
  }

  try {
    await handleStripeEvent(event);
  } catch (err) {
    await forgetStripeEvent(event.id).catch(() => {});
    console.error('[billing] webhook handling failed:', event.type, err?.message);
    logEvent(createBillingEvent({ user: null, action: 'Webhook Failed', detail: `${event.type} event=${event.id}`, statusCode: 500 }));
    return sendMessageResponse(res, 500, 'Webhook failed.');
  }
  return sendDataResponse(res, 200, { received: true });
}
