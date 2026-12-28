// Plans and billing, leaving, and the admin's plan tools (docs/API.md, "Plans and
// billing", "Leaving", "Transferring a map"). Each returns the payload (`res.data.data`);
// errors keep the client's `friendlyMessage`.
import client from './client';
import { currencyParams } from '@/utils/plans/currency';
import {
  ADMIN_END_PLAN_GRANT_API,
  ADMIN_PLAN_GRANTS_API,
  ADMIN_TRANSFER_MAP_API,
  BILLING_API,
  LEAVING_OPTIONS_API,
  LEAVING_PLAN_API,
} from '@/utils/constants/apiRoutes';

const data = (promise) => promise.then((res) => res.data?.data ?? {});
const enc = encodeURIComponent;

// Every billing request says this browser's currency pick and guess (docs/API.md "Prices in your
// currency"), so the server prices it, and a Checkout charges it, as GET /billing showed it
const withCurrency = (body) => ({ ...body, ...currencyParams({ post: true }) });

// The account's plan, extra maps and prices, in its currency. Asked for by two parts of a page at
// once (the Pricing page's plans and its currency), it's one request: the second shares the first's.
let billingOnItsWay = null;
export const getBilling = () => {
  billingOnItsWay ??= data(client.get(BILLING_API, true, { params: currencyParams() })).finally(() => {
    billingOnItsWay = null;
  });
  return billingOnItsWay;
};
// Back from Stripe's Checkout (27 Dec 2026): the server asks Stripe for what was paid for and
// records it, rather than waiting for Stripe's notice -> the billing view, as getBilling. One
// request however many times it's asked while it's on its way.
let syncOnItsWay = null;
// "Cancel and refund" (docs/API.md "Refunds"): the first payment back, the plan ended now.
// -> `{ billing, refunded: { amount, currency } }`
export const refundPlan = () => data(client.post(`${BILLING_API}/refund`, withCurrency({})));

export const syncBilling = () => {
  syncOnItsWay ??= data(client.post(`${BILLING_API}/sync`, withCurrency({}))).finally(() => {
    syncOnItsWay = null;
  });
  return syncOnItsWay;
};

// Where Stripe's Checkout comes back to (the server's utils/checkoutReturn.js): the plan page after
// sign-up says `from: 'sign-up'`, back to the map's setup; else the account page
export const CHECKOUT_FROM_SIGN_UP = 'sign-up';
const fromField = (from) => (from ? { from } : {});

// A new subscription -> { url } (Stripe Checkout). `plan: 'FREE'` buys extra maps only.
export const startCheckout = ({ plan, interval, extraMaps = 0, from = null }) =>
  data(client.post(`${BILLING_API}/checkout`, withCurrency({ plan, interval, extraMaps, ...fromField(from) })));
// The live subscription's plan line -> { billing }
export const changePlan = ({ plan, interval }) => data(client.post(`${BILLING_API}/change-plan`, withCurrency({ plan, interval })));
// How many extra maps to pay for -> { billing } (a subscription changed), or { url } (a Checkout)
export const setExtraMaps = ({ quantity, interval }) =>
  data(client.post(`${BILLING_API}/extra-maps`, withCurrency({ quantity, ...(interval ? { interval } : {}) })));
// The currency the account sees prices in, kept on it (docs/API.md "Prices in your currency") ->
// { currency, fixed }: once it's billed in one, that one stays
export const saveCurrency = (currency) => data(client.put(`${BILLING_API}/currency`, { currency }));
// Stripe's customer portal -> { url }; `{ flow: 'cancel' }` opens it on cancelling the subscription
export const openBillingPortal = (body = {}) => data(client.post(`${BILLING_API}/portal`, body));
// A free trial of a paid plan, 30 days with a card (docs/API.md "Free trials"): `{ url }`,
// Stripe's Checkout to go to, or `{ billing }` when a Business subscription moved to it at once
export const startTrial = (plan, interval = 'MONTH', { from = null } = {}) =>
  data(client.post(`${BILLING_API}/trials`, withCurrency({ plan, interval, ...fromField(from) })));
// The account's running trial -> { trial }: `{ plan, planName, endsAt, daysLeft, interval,
// cancelling, founding }` or null
export const getTrial = () => data(client.get(`${BILLING_API}/trial`, true, { params: currencyParams() }));

// A special offer running (HISTORY.md job 22): `{ deal }`, `{ id, percentOff, endsAt, currency, prices }` or null
export const getDeal = () => data(client.get(`${BILLING_API}/deal`, true, { params: currencyParams() }));
// The founding members' price as the Pricing page shows it, for anyone (docs/API.md "Founding
// members' price") -> { founding }: `{ places, left, currency, prices }`, or null while it's off.
// The page works its prices out in the currency it shows, so this asks for the count alone.
export const getFoundingOffer = () => data(client.get(`${BILLING_API}/founding`));

// Leaving: the maps you own (with everyone on them) and the photos you added elsewhere
export const getLeavingOptions = () => data(client.get(LEAVING_OPTIONS_API));
export const putLeavingPlan = (plan) => data(client.put(LEAVING_PLAN_API, plan));

// Admin
export const getPlanGrants = (userId) => data(client.get(`${ADMIN_PLAN_GRANTS_API}/${enc(userId)}`));
// `{ plan, months | forLife: true, extraMaps, reason? }` (docs/API.md "Plans and billing")
export const createPlanGrant = (userId, { plan, months, forLife, extraMaps, reason }) =>
  data(client.post(`${ADMIN_PLAN_GRANTS_API}/${enc(userId)}`, { plan, months, forLife, extraMaps, reason: reason || undefined }));
export const endPlanGrant = (grantId) => data(client.patch(`${ADMIN_END_PLAN_GRANT_API}/${enc(grantId)}`, {}));
export const adminTransferMap = ({ mapId, toEmail, keepOldOwnerAsEditor }) =>
  data(client.post(ADMIN_TRANSFER_MAP_API, { mapId, toEmail, keepOldOwnerAsEditor }));
