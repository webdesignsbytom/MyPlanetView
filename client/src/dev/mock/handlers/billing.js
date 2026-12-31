// Mock mode only: plans and billing, leaving, and the admin's memberships and map
// transfers (docs/API.md, "Plans and billing", "Leaving", "Transferring a map").
// There's no Stripe: Checkout applies the plan or the extra maps at once and sends you
// back to /account?billing=success; the billing portal is the account page itself.
import { fail, ok, route } from '../mockAdapter';
import { getDb, me, newId, session } from '../store';
import {
  accountCurrency,
  addMonths,
  billedCurrency,
  billingView,
  currencyAsked,
  effectivePlan,
  grantIsActive,
  grantsOf,
  isLive,
  notePaidForPlan,
  subscriptionOf,
  trialView,
  trialsFor,
  usableInviteOffer,
} from '../plans';
import { transferMapRecord } from './maps';
import { adminRefusalMessage, isAdminSession, staffRefusal } from '../staffAccounts';
import { promoTrialFor } from '../promoCodes';
import { FOR_LIFE_ENDS_AT } from '@/utils/plans/promoCodes';
import { GRANT_MONTHS, MAX_EXTRA_MAPS, PAID_PLAN_IDS, currencyOf, isBillingInterval, isPlanId } from '@/utils/constants/plans';
import { TRIAL_DAYS, trialEndsAt } from '@/utils/plans/trials';
import { claimPlace, dropPlace, hasPlacePrice, publicFoundingView, syncPlace } from '../foundingPlaces';
import { dealFor, keptDealOf, runningDealOf, takeDeal } from '../dealOffers';
import { cardHadTrial, refuseTrial, trialRefusalOf, trialWentThrough } from '../trialCards';
import { DAY_MS, HOUR_MS } from '@/utils/functions/time';
import { tidyEmail } from '@/utils/functions/email';
import { billingCurrency, currentPrice, extraMapPrice } from '@/utils/plans/billing';
import { noteCharged, recordRefund, refundOfferOf } from '../planRefunds';

// Server EVENT_MESSAGES
const M = {
  invalidPlan: 'Plan must be FREE, REGULAR or PREMIUM, and the interval MONTH or YEAR.',
  invalidExtraMaps: 'Extra maps must be a whole number from 0 to 1000.',
  nothingToBuy: 'Choose a plan, or at least one extra map.',
  subscriptionExists: 'You already have a subscription. Change its plan or extra maps instead.',
  noSubscription: 'You don’t have a subscription to change yet. Choose a plan to start one.',
  cancelInPortal: 'To stop paying altogether, cancel from the billing portal.',
  noBillingAccount: 'There’s no billing account yet. Choose a plan first.',
  invalidPortalFlow: 'The billing page opens as it is, or with flow "cancel" to stop your plan.',
  alreadyStopping: 'Your plan already stops at the end of the time you’ve paid for.',
  leavingPlanInvalid: 'List each map you own once, with TRANSFER (to someone on that map) or DELETE, and say whether to leave your photos.',
  invalidGrant: 'Give a plan of REGULAR or PREMIUM, a number of months from 1 to 36 or for life, and 0 or more extra maps.',
  grantNotFound: 'That membership doesn’t exist.',
  grantAlreadyEnded: 'That membership has already ended.',
  cannotGrantSelf: 'You can’t give yourself a membership.',
  mapNotFound: 'That map doesn’t exist, or it hasn’t been shared with you.',
  invalidEmail: 'Enter a valid email address.',
  transferTargetNoAccount: 'That address has no active account to move the map to.',
  transferToSelf: 'You already own this map.',
  extraMapsAfterFreeMonth: 'Extra maps can be added once your free trial ends.',
  cannotTransferToSelfAdmin: 'You can’t move a map to your own account from the admin panel.',
  transferTargetNotReady: 'The new owner needs an active account with a verified email address.',
  invalidTrialPlan: 'A trial is of REGULAR (Business) or PREMIUM (First Class).',
  trialNotAvailable: "You can't try that plan: you have it or a better one already, or you've tried it before.",
  refundNotOffered: 'Your first payment can only be refunded here in the 14 days after it. For anything else, please contact us.',
};

// Where Checkout and the portal send you in mock mode: from the plan page after sign-up
// (`from: 'sign-up'`), on to the map's setup, as the server's utils/checkoutReturn.js
const CHECKOUT_DONE_URL = '/account?billing=success';
const TRIAL_DONE_URL = '/account?billing=trial';
const doneUrl = (body, url) => (body?.from === 'sign-up' ? url.replace('/account', '/welcome') : url);
// Back on the account page's plan, as the server's portal return (28 Dec 2026)
const PORTAL_URL = '/account?billing=portal';
const LEAVING_PLAN_TTL_MS = HOUR_MS;

const signedOut = () => fail(401, 'No valid session. Please sign in.');
const isQuantity = (value) => Number.isInteger(value) && value >= 0 && value <= MAX_EXTRA_MAPS;
const periodEnd = (interval) => new Date(Date.now() + (interval === 'YEAR' ? 365 : 30) * DAY_MS).toISOString();
const isAdmin = isAdminSession;
const notAdmin = () => (session.signedIn ? fail(403, adminRefusalMessage()) : signedOut());

/**
 * A paid Checkout, applied at once: the account's subscription, with its two lines.
 * `trialDays` (a free trial, or a promo code's free days): in its trial, the period ending when it does.
 * Its plan line is at the founding members' price while the account has a place or one is left
 * (`claimPlace`, as the server's Checkout), and the place then follows the subscription at once
 * (`syncPlace`: paid, or held through the trial), as the server's webhook does. A running special
 * offer (`deal`, HISTORY.md job 22) is taken by it, unless the founding price is. `currency`: the
 * account's (`accountCurrency`), kept on the subscription as the webhook keeps Stripe's.
 */
function subscribe(userId, { plan, interval, extraMaps, currency, trialDays = 0, deal = null }) {
  const db = getDb();
  const founding = plan !== 'FREE' && Boolean(claimPlace(userId));
  db.subscriptions = db.subscriptions.filter((s) => s.userId !== userId);
  db.subscriptions.push({
    userId,
    plan,
    interval,
    status: trialDays ? 'trialing' : 'active',
    currentPeriodEnd: trialDays ? new Date(Date.now() + trialDays * DAY_MS).toISOString() : periodEnd(interval),
    cancelAtPeriodEnd: false,
    extraMaps,
    stripeCustomerId: `cus_mock_${userId}`,
    currency: (currencyOf(currency) ?? 'GBP').toLowerCase(),
    founding,
    // A special offer, taken as the webhook would: never with the founding price
    dealOfferId: deal && !founding ? takeDeal(deal, plan) : null,
  });
  syncPlace(userId, db.subscriptions.at(-1));
  notePaidForPlan(userId);
  noteCharged(userId, db.subscriptions.at(-1));
}

// Owned maps, the default first, with everyone on them (longest-standing first)
function ownedMapsWithMembers(userId) {
  const db = getDb();
  return db.maps
    .filter((m) => m.ownerId === userId)
    .sort((a, b) => Number(b.isDefault) - Number(a.isDefault) || String(a.createdAt).localeCompare(String(b.createdAt)))
    .map((map) => ({
      id: map.id,
      name: map.name,
      members: db.mapMembers
        .filter((m) => m.mapId === map.id)
        .sort((a, b) => String(a.createdAt).localeCompare(String(b.createdAt)))
        .map((m) => {
          const user = db.users.find((u) => u.id === m.userId);
          return { userId: m.userId, name: user?.name ?? null, role: m.role, isActive: user?.isActive !== false };
        }),
    }));
}

// As the server's parseLeavingPlan: every owned map once, TRANSFER to someone on it or DELETE
function parseLeavingPlan(body, owned) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) return null;
  const { maps, leavePhotos = true } = body;
  if (!Array.isArray(maps) || typeof leavePhotos !== 'boolean') return null;
  const byId = new Map(owned.map((m) => [m.id, new Set(m.members.map((x) => x.userId))]));
  const seen = new Set();
  const out = [];
  for (const entry of maps) {
    const members = entry && typeof entry.mapId === 'string' ? byId.get(entry.mapId) : null;
    if (!members || seen.has(entry.mapId) || !['TRANSFER', 'DELETE'].includes(entry.action)) return null;
    seen.add(entry.mapId);
    if (entry.action === 'TRANSFER') {
      if (typeof entry.toUserId !== 'string' || !members.has(entry.toUserId)) return null;
      out.push({ mapId: entry.mapId, action: 'TRANSFER', toUserId: entry.toUserId });
    } else {
      if (entry.toUserId !== undefined && entry.toUserId !== null) return null;
      out.push({ mapId: entry.mapId, action: 'DELETE' });
    }
  }
  return seen.size === byId.size ? { maps: out, leavePhotos } : null;
}

const grantView = (grant) => ({
  id: grant.id,
  plan: grant.plan,
  startsAt: grant.startsAt,
  endsAt: grant.endsAt,
  extraMaps: grant.extraMaps ?? 0,
  reason: grant.reason,
  grantedById: grant.grantedById,
  createdAt: grant.createdAt,
  active: grantIsActive(grant),
});

const isMonths = (value) => Number.isInteger(value) && value >= GRANT_MONTHS.min && value <= GRANT_MONTHS.max;
const isExtraMaps = (value) => Number.isInteger(value) && value >= 0 && value <= MAX_EXTRA_MAPS;

export function registerBillingRoutes() {
  // ── Plans and billing ──
  route('GET', '/api/billing', (req) => (session.signedIn ? ok(billingView(me().id, currencyAsked(req))) : signedOut()));
  // Back from Checkout (docs/API.md "Plans and billing"): the server records what Stripe has; here
  // Checkout made it at once, so it's the billing view as it is
  route('POST', '/api/billing/sync', ({ body, query }) => (session.signedIn ? ok(billingView(me().id, currencyAsked({ body, query }))) : signedOut()));
  // The founding members' price as the Pricing page shows it, for anyone (docs/API.md "Founding
  // members' price"); counted on every request here
  route('GET', '/api/billing/founding', ({ query }) => ok({ founding: publicFoundingView(new Date(), currencyOf(query?.currency) ?? undefined) }));
  // The currency the account sees prices in (docs/API.md "Prices in your currency"), kept on it
  route('PUT', '/api/billing/currency', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const chosen = currencyOf(body?.currency);
    if (!chosen) return fail(400, 'Currency must be GBP, USD, EUR, CAD or AUD.');
    me().currency = chosen.toLowerCase();
    const { currency, fixed } = accountCurrency(me().id, { asked: chosen });
    return ok({ currency, fixed });
  });

  route('POST', '/api/billing/checkout', ({ body, query }) => {
    if (!session.signedIn) return signedOut();
    const extraMaps = body.extraMaps ?? 0;
    if (!isPlanId(body.plan) || !isBillingInterval(body.interval)) return fail(400, M.invalidPlan);
    if (!isQuantity(extraMaps)) return fail(400, M.invalidExtraMaps);
    if (body.plan === 'FREE' && extraMaps === 0) return fail(400, M.nothingToBuy);
    if (isLive(subscriptionOf(me().id))) return fail(409, M.subscriptionExists);
    // A promo code's free month, on a paid plan; as the webhook, it's then used. Never with
    // extra maps in the same Checkout: the month would cover them too (the server's rule)
    const trial = extraMaps > 0 ? null : promoTrialFor(me(), body.plan);
    // The invite offer, as its coupon would (never with a free month or extra maps): decided
    // before the subscription exists, as the server's Checkout does, since a live
    // subscription makes it unusable
    const inviteOffer = !trial && extraMaps === 0 && usableInviteOffer(me(), { plan: body.plan });
    // A special offer (HISTORY.md job 22), on a paid plan, never with the invite offer
    const deal = body.plan !== 'FREE' && !inviteOffer ? runningDealOf(me().id) : null;
    // A promo month on a card that had a free trial on another account: refused, as the webhook
    // refuses it, so nothing starts and the month isn't used (./trialCards.js)
    if (trial && cardHadTrial(me())) {
      refuseTrial(me());
      return ok({ url: doneUrl(body, TRIAL_DONE_URL) });
    }
    const { currency } = accountCurrency(me().id, currencyAsked({ body, query }));
    subscribe(me().id, { plan: body.plan, interval: body.interval, extraMaps, currency, trialDays: trial?.days, deal });
    if (trial) {
      me().promoTrialUsedAt = new Date().toISOString();
      trialWentThrough(me());
    }
    if (inviteOffer) me().inviteOfferUsedAt = new Date().toISOString();
    // Free days, a promo code's month too, come back as a trial (the server's return address)
    return ok({ url: doneUrl(body, trial ? TRIAL_DONE_URL : CHECKOUT_DONE_URL) });
  });

  route('POST', '/api/billing/change-plan', ({ body, query }) => {
    if (!session.signedIn) return signedOut();
    if (!isPlanId(body.plan) || !isBillingInterval(body.interval)) return fail(400, M.invalidPlan);
    const sub = subscriptionOf(me().id);
    if (!isLive(sub)) return fail(409, M.noSubscription);
    if (body.plan === 'FREE' && !(sub.extraMaps > 0)) return fail(409, M.cancelInPortal);
    // A new plan ends a free month: paid from now (the server's trial_end: 'now')
    if (sub.status === 'trialing' && body.plan !== sub.plan) {
      Object.assign(sub, { status: 'active', currentPeriodEnd: periodEnd(body.interval) });
      noteCharged(me().id, sub);
    }
    // A founding member keeps the price on any plan; anyone else gets it while places are left
    const founding = body.plan !== 'FREE' && Boolean(claimPlace(me().id));
    Object.assign(sub, { plan: body.plan, interval: body.interval, founding });
    syncPlace(me().id, sub);
    notePaidForPlan(me().id);
    return ok({ billing: billingView(me().id, currencyAsked({ body, query })) });
  });

  route('POST', '/api/billing/extra-maps', ({ body, query }) => {
    if (!session.signedIn) return signedOut();
    const { quantity } = body;
    if (!isQuantity(quantity)) return fail(400, M.invalidExtraMaps);
    const sub = subscriptionOf(me().id);
    if (!isLive(sub)) {
      const interval = body.interval ?? 'MONTH';
      if (!isBillingInterval(interval)) return fail(400, M.invalidPlan);
      if (quantity === 0) return fail(400, M.nothingToBuy);
      subscribe(me().id, { plan: 'FREE', interval, extraMaps: quantity, currency: accountCurrency(me().id, currencyAsked({ body, query })).currency });
      return ok({ url: CHECKOUT_DONE_URL });
    }
    // A free month covers every line: extra maps wait until it ends (the server's rule)
    if (sub.status === 'trialing' && quantity > (sub.extraMaps ?? 0)) return fail(409, M.extraMapsAfterFreeMonth);
    if (quantity === 0 && sub.plan === 'FREE' && sub.extraMaps > 0) return fail(409, M.cancelInPortal);
    sub.extraMaps = quantity;
    return ok({ billing: billingView(me().id, currencyAsked({ body, query })) });
  });

  // Free trials (docs/API.md "Free trials"; 7 Dec 2026, the user: a trial takes a card): the
  // subscription in its 30-day trial, then the plan's price unless cancelled. As Checkout here,
  // the card is "taken" at once: a new subscription in its trial, back to the account page, which
  // says the trial has started (the server's `?billing=trial`). A
  // Business member's subscription moves to First Class in a trial of its own. Each plan is
  // recorded as tried (`db.planTrials`), as the server's webhook does.
  // A special offer running (HISTORY.md job 22), for the map's note
  route('GET', '/api/billing/deal', (req) =>
    session.signedIn
      ? ok({ deal: dealFor(me().id, { live: isLive(subscriptionOf(me().id)), currency: accountCurrency(me().id, currencyAsked(req)).currency }) })
      : signedOut(),
  );

  route('GET', '/api/billing/trial', () => {
    if (!session.signedIn) return signedOut();
    const { running } = trialsFor(me().id);
    const sub = subscriptionOf(me().id);
    return ok({
      trial: trialView(running, running && hasPlacePrice(me().id), billedCurrency(sub), keptDealOf(sub, { live: isLive(sub) })?.percentOff),
      trialRefused: trialRefusalOf(me(), { hasSubscription: isLive(sub) }),
    });
  });

  route('POST', '/api/billing/trials', ({ body, query }) => {
    if (!session.signedIn) return signedOut();
    const interval = body?.interval ?? 'MONTH';
    if (!PAID_PLAN_IDS.includes(body?.plan)) return fail(400, M.invalidTrialPlan);
    if (!isBillingInterval(interval)) return fail(400, M.invalidPlan);
    if (!trialsFor(me().id).choices.includes(body.plan)) return fail(409, M.trialNotAvailable);
    const now = new Date();
    // A promo code's free days not yet used are this trial, when longer (a creator's 60), as the server's
    const promo = promoTrialFor(me(), body.plan);
    const days = Math.max(TRIAL_DAYS, promo?.days ?? 0);
    const endsAt = (days === TRIAL_DAYS ? trialEndsAt(now) : new Date(now.getTime() + days * DAY_MS)).toISOString();
    const recordTried = () =>
      getDb().planTrials.push({ id: newId(), userId: me().id, plan: body.plan, startedAt: now.toISOString(), endsAt, weekNoticeAt: null, dayNoticeAt: null });
    const sub = subscriptionOf(me().id);
    if (isLive(sub)) {
      // A trial started while places are left ends in the founding members' price
      const founding = Boolean(claimPlace(me().id));
      Object.assign(sub, { plan: body.plan, status: 'trialing', currentPeriodEnd: endsAt, cancelAtPeriodEnd: false, founding });
      syncPlace(me().id, sub);
      recordTried();
      return ok({ billing: billingView(me().id, currencyAsked({ body, query })) });
    }
    // On a card that had a free trial on another account: back from "Checkout", refused as the
    // webhook refuses it (./trialCards.js)
    if (cardHadTrial(me())) {
      refuseTrial(me(), now);
      return ok({ url: doneUrl(body, TRIAL_DONE_URL) });
    }
    trialWentThrough(me());
    // Marked used with it (the server's webhook does the same)
    if (promo) me().promoTrialUsedAt = now.toISOString();
    const { currency } = accountCurrency(me().id, currencyAsked({ body, query }));
    subscribe(me().id, { plan: body.plan, interval, extraMaps: 0, currency, trialDays: days, deal: runningDealOf(me().id) });
    recordTried();
    return ok({ url: doneUrl(body, TRIAL_DONE_URL) });
  });

  // "Cancel and refund" (docs/API.md "Refunds"): in the 14 days after the account's first payment,
  // the plan and extra maps paid are given back and the subscription ends now, as the server does;
  // the founding place goes back. -> `{ billing, refunded: { amount, currency } }`
  route('POST', '/api/billing/refund', ({ body, query }) => {
    if (!session.signedIn) return signedOut();
    const userId = me().id;
    const sub = subscriptionOf(userId);
    if (!refundOfferOf(userId, sub)) return fail(409, M.refundNotOffered);
    const before = billingView(userId);
    const interval = before.interval || 'MONTH';
    const amount = (before.subscriptionPlan === 'FREE' ? 0 : currentPrice(before, interval)) + (before.extraMapsPaid || 0) * extraMapPrice(before, interval);
    const currency = billingCurrency(before);
    Object.assign(sub, { status: 'canceled', plan: 'FREE', extraMaps: 0, cancelAtPeriodEnd: false, currentPeriodEnd: null, founding: false });
    dropPlace(userId);
    recordRefund(userId, { amount, currency });
    return ok({ billing: billingView(userId, currencyAsked({ body, query })), refunded: { amount, currency } });
  });

  // `{ flow: 'cancel' }`: Stripe's cancel page, done at once here, as Checkout is: the subscription
  // stops at the end of its period (the server's webhook records Stripe's cancel_at_period_end)
  route('POST', '/api/billing/portal', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const flow = body?.flow;
    if (flow !== undefined && flow !== 'cancel') return fail(400, M.invalidPortalFlow);
    const sub = subscriptionOf(me().id);
    if (!sub?.stripeCustomerId) return fail(409, M.noBillingAccount);
    if (flow === 'cancel') {
      if (!isLive(sub)) return fail(409, M.noSubscription);
      if (sub.cancelAtPeriodEnd) return fail(409, M.alreadyStopping);
      sub.cancelAtPeriodEnd = true;
    }
    return ok({ url: PORTAL_URL });
  });

  // ── Leaving ──
  route('GET', '/api/users/leaving-options', () => {
    if (!session.signedIn) return signedOut();
    const db = getDb();
    const photosOnOtherMaps = db.photos.filter(
      (p) => p.uploaderId === me().id && db.maps.find((m) => m.id === p.mapId)?.ownerId !== me().id,
    ).length;
    return ok({ maps: ownedMapsWithMembers(me().id), photosOnOtherMaps });
  });

  route('PUT', '/api/users/leaving-plan', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const plan = parseLeavingPlan(body, ownedMapsWithMembers(me().id));
    if (!plan) return fail(400, M.leavingPlanInvalid);
    const savedAt = new Date();
    getDb().leavingPlan = { plan, savedAt: savedAt.toISOString() };
    // Deleting the account resets the demo, so this is how the choice can be seen
    console.info('[mock] leaving plan saved', JSON.stringify(plan));
    return ok({ leavingPlan: plan, savedAt: savedAt.toISOString(), expiresAt: new Date(savedAt.getTime() + LEAVING_PLAN_TTL_MS).toISOString() });
  });

  // ── Admin: complimentary memberships ──
  route('GET', '/api/users/admin/plan-grants/:userId', ({ params }) => {
    if (!isAdmin()) return notAdmin();
    const user = getDb().users.find((u) => u.id === params.userId);
    if (!user) return fail(404, 'Failed to find user(s).');
    const { plan, source } = effectivePlan(user.id);
    const grants = [...grantsOf(user.id)].sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
    return ok({ grants: grants.map(grantView), plan, source });
  });

  route('POST', '/api/users/admin/plan-grants/:userId', ({ params, body }) => {
    if (!isAdmin()) return notAdmin();
    const user = getDb().users.find((u) => u.id === params.userId);
    if (!user) return fail(404, 'Failed to find user(s).');
    if (user.id === me().id) return fail(403, M.cannotGrantSelf);
    // As the server: only a developer gives one to a developer (25 Dec 2026) or an admin (31 Dec)
    const refusal = staffRefusal(user, me());
    if (refusal) return fail(403, refusal);
    // As the server: months or for life, and extra maps on the plan (3 Dec 2026)
    const { plan, months, forLife = false, extraMaps = 0, reason } = body;
    const length = forLife === true ? months === undefined || months === null : forLife === false && isMonths(months);
    if (!PAID_PLAN_IDS.includes(plan) || !length || !isExtraMaps(extraMaps)) {
      return fail(400, M.invalidGrant);
    }
    const now = new Date();
    const grant = {
      id: newId(),
      userId: user.id,
      plan,
      startsAt: now.toISOString(),
      endsAt: forLife ? FOR_LIFE_ENDS_AT.toISOString() : addMonths(now, months).toISOString(),
      extraMaps,
      reason: typeof reason === 'string' && reason.trim() ? reason.trim().slice(0, 200) : null,
      grantedById: me().id,
      createdAt: now.toISOString(),
    };
    getDb().planGrants.push(grant);
    return ok({ grant: grantView(grant) }, 201);
  });

  route('PATCH', '/api/users/admin/end-plan-grant/:grantId', ({ params }) => {
    if (!isAdmin()) return notAdmin();
    const grant = getDb().planGrants.find((g) => g.id === params.grantId);
    if (!grant) return fail(404, M.grantNotFound);
    // As the server: only a developer ends one on a staff account, a developer's (25 Dec 2026)
    // or an admin's (31 Dec 2026)
    const refusal = staffRefusal(getDb().users.find((u) => u.id === grant.userId), me());
    if (refusal) return fail(403, refusal);
    if (new Date(grant.endsAt).getTime() <= Date.now()) return fail(409, M.grantAlreadyEnded);
    grant.endsAt = new Date().toISOString();
    return ok({ grant: grantView(grant) });
  });

  // ── Admin: moving a map whose owner can't ──
  route('POST', '/api/users/admin/transfer-map', ({ body }) => {
    if (!isAdmin()) return notAdmin();
    const db = getDb();
    const keepOldOwnerAsEditor = body.keepOldOwnerAsEditor ?? false;
    if (typeof keepOldOwnerAsEditor !== 'boolean') return fail(400, 'Malformed data.');
    const map = db.maps.find((m) => m.id === body.mapId);
    if (!map) return fail(404, M.mapNotFound);
    const email = typeof body.toEmail === 'string' ? tidyEmail(body.toEmail) : '';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return fail(400, M.invalidEmail);
    const target = db.users.find((u) => u.email.toLowerCase() === email);
    if (!target || target.isActive === false) return fail(400, M.transferTargetNoAccount);
    if (target.id === map.ownerId) return fail(400, M.transferToSelf);
    // The server's admin rules: not to yourself, a staff member's map (a developer's or another
    // admin's) by a developer only, and a verified new owner
    if (target.id === me().id) return fail(403, M.cannotTransferToSelfAdmin);
    const owner = db.users.find((u) => u.id === map.ownerId);
    const refusal = owner?.id === me().id ? null : staffRefusal(owner, me());
    if (refusal) return fail(403, refusal);
    if (target.emailVerified === false) return fail(400, M.transferTargetNotReady);
    const result = transferMapRecord(map, target.id, { keepOldOwnerAsEditor });
    return ok({ map: { id: map.id, name: map.name, ownerId: target.id, previousOwnerId: result.fromUserId, graceUntil: result.graceUntil } });
  });
}
