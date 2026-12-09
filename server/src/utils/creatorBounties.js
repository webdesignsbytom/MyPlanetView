// Creator payouts (docs/API.md "Creator payouts"; job 6, 9 Dec 2026): what a creator earns for
// a follower who pays. The user's decisions (7 Dec 2026): $5 for each follower who pays for
// Business and $10 for First Class, on top of the creator's free First Class, paid only once
// we've earned it back. So a bounty is earned at two monthly payments or one yearly payment,
// and payable once the last of them is past its 14-day refund window; a trial's $0 invoice never
// counts. One bounty per follower, ever; never on the creator's own account (`creatorId`, 9 Dec
// 2026, the user's choice); a follower paying with the same card as another follower of the
// code is held for an admin (the user's choice: a couple may share a card). Pure.
import { sanitizeText } from './sanitize.js';

// In US cents, by the plan paid for
export const BOUNTY_CENTS = Object.freeze({ REGULAR: 500, PREMIUM: 1000 });
export const BOUNTY_CURRENCY = 'usd';
// Payments that earn it, and the refund window after the last of them (the terms' 14 days)
export const MONTHLY_PAYMENTS_NEEDED = 2;
export const YEARLY_PAYMENTS_NEEDED = 1;
export const BOUNTY_REFUND_DAYS = 14;
const DAY_MS = 24 * 60 * 60 * 1000;

export const BOUNTY_STATUSES = Object.freeze(['EARNING', 'WAITING', 'PAYABLE', 'HELD', 'PAID', 'CANCELLED']);
export const HOLD_REASONS = Object.freeze({ sameCard: 'SAME_CARD' });
export const CANCEL_REASONS = Object.freeze({ refunded: 'REFUNDED', admin: 'ADMIN' });
// A payment's note: its PayPal or Wise reference
export const PAID_NOTE_MAX = 200;
// Bounties marked paid at once (one creator's month)
export const MARK_PAID_MAX = 500;

/**
 * Why a code's follower earns nothing for its creator, or null when they can:
 * `NO_CODE` (signed up without one), `MEMBER_CODE` (a member's invite code, "Give a month, get
 * a month", has its own reward), `LIFE_CODE` (the user's own codes, a plan for life), `CODE_OFF`
 * (turned off: bounties stop with the code), `CREATOR` (the creator's own account).
 */
export function bountyCodeProblem(promo, followerId) {
  if (!promo) return 'NO_CODE';
  if (promo.ownerId) return 'MEMBER_CODE';
  if (promo.freePlan) return 'LIFE_CODE';
  if (!promo.active) return 'CODE_OFF';
  if (promo.creatorId && promo.creatorId === followerId) return 'CREATOR';
  return null;
}

const idOf = (value) => (typeof value === 'string' ? value : typeof value?.id === 'string' ? value.id : null);

// A line's price id, and whether it's a proration: Stripe's shape since 2025 (`pricing`,
// `parent.subscription_item_details`), else the older one
const linePrice = (line) => idOf(line?.pricing?.price_details?.price) ?? idOf(line?.price);
const lineIsProration = (line) => Boolean(line?.parent?.subscription_item_details?.proration ?? line?.proration);

/**
 * What a paid invoice (`invoice.paid`) counts as, or null when it counts for nothing: nothing
 * paid (a trial's $0 invoice, a credit that covered it), or no full period of a paid plan on it
 * (only extra maps, or only a change of plan's prorations). `kindOf` is services/billing/
 * stripe.js priceKind. -> `{ invoiceId, customerId, plan, interval, amountPaid, currency,
 * paidAt, paymentIntentIds }`
 */
export function invoicePayment(invoice, kindOf, now = new Date()) {
  const invoiceId = idOf(invoice);
  const customerId = idOf(invoice?.customer);
  if (!invoiceId || !customerId) return null;
  if (invoice.status && invoice.status !== 'paid') return null;
  const amountPaid = Number(invoice.amount_paid);
  if (!Number.isInteger(amountPaid) || amountPaid <= 0) return null;
  const lines = Array.isArray(invoice.lines?.data) ? invoice.lines.data : [];
  const planLine = lines
    .filter((line) => !lineIsProration(line) && Number(line?.amount) > 0)
    .map((line) => kindOf(linePrice(line)))
    .find((kind) => kind?.kind === 'plan' && BOUNTY_CENTS[kind.plan]);
  if (!planLine) return null;
  const paidSeconds = Number(invoice.status_transitions?.paid_at);
  const paidAt = Number.isFinite(paidSeconds) && paidSeconds > 0 ? new Date(paidSeconds * 1000) : now;
  const intents = (Array.isArray(invoice.payments?.data) ? invoice.payments.data : [])
    .map((p) => idOf(p?.payment?.payment_intent))
    .concat(idOf(invoice.payment_intent))
    .filter(Boolean);
  return {
    invoiceId,
    customerId,
    plan: planLine.plan,
    interval: planLine.interval,
    amountPaid,
    currency: String(invoice.currency || '').toLowerCase() || null,
    paidAt,
    paymentIntentIds: [...new Set(intents)],
  };
}

/** Have these payments earned it? Two monthly payments, or one yearly. */
export const bountyEarned = ({ monthlyPayments = 0, yearlyPayments = 0 }) =>
  yearlyPayments >= YEARLY_PAYMENTS_NEEDED || monthlyPayments >= MONTHLY_PAYMENTS_NEEDED;

/** The day it can be paid: the refund window after the payment that earned it. */
export const payableFrom = (paidAt) => new Date(new Date(paidAt).getTime() + BOUNTY_REFUND_DAYS * DAY_MS);

/**
 * A payment counted on a bounty (`bounty` null: the follower's first). Counted once per
 * invoice, and only while it's still being earned: once earned, held, paid or cancelled it
 * stays as it is. The plan is the latest payment's, so its amount is the plan that earned it.
 * `fingerprint`: the payment's card, kept from the first payment that has one.
 * -> the row's new fields, or null when the payment changes nothing
 */
export function countBountyPayment(bounty, payment, { fingerprint = null, now = new Date() } = {}) {
  if (bounty && (bounty.earnedAt || bounty.cancelledAt || bounty.paidAt)) return null;
  const invoiceIds = bounty?.invoiceIds ?? [];
  if (invoiceIds.includes(payment.invoiceId)) return null;
  const yearly = payment.interval === 'YEAR';
  const next = {
    plan: payment.plan,
    monthlyPayments: (bounty?.monthlyPayments ?? 0) + (yearly ? 0 : 1),
    yearlyPayments: (bounty?.yearlyPayments ?? 0) + (yearly ? 1 : 0),
    invoiceIds: [...invoiceIds, payment.invoiceId],
    paymentIntentIds: [...new Set([...(bounty?.paymentIntentIds ?? []), ...payment.paymentIntentIds])],
    cardFingerprint: bounty?.cardFingerprint ?? fingerprint ?? null,
    lastPaymentAt: payment.paidAt ?? now,
  };
  if (bountyEarned(next)) {
    Object.assign(next, {
      earnedAt: now,
      payableAt: payableFrom(next.lastPaymentAt),
      amountCents: BOUNTY_CENTS[payment.plan],
      currency: BOUNTY_CURRENCY,
    });
  }
  return next;
}

/**
 * Where a bounty stands: CANCELLED, PAID, HELD (for an admin), EARNING (payments still being
 * counted), WAITING (earned, in its refund window) or PAYABLE.
 */
export function bountyStatus(bounty, now = new Date()) {
  if (bounty.cancelledAt) return 'CANCELLED';
  if (bounty.paidAt) return 'PAID';
  if (bounty.heldAt) return 'HELD';
  if (!bounty.earnedAt) return 'EARNING';
  return new Date(bounty.payableAt).getTime() > now.getTime() ? 'WAITING' : 'PAYABLE';
}

/** Can a refund of one of its payments still cancel it? Until it's paid. */
export const refundCancels = (bounty) => !bounty.paidAt && !bounty.cancelledAt;

/**
 * A code's totals for the payouts page: how many of its bounties stand where, and the cents
 * payable now and paid. Earned amounts only (an EARNING one has none yet).
 */
export function bountyTotals(bounties, now = new Date()) {
  const counts = Object.fromEntries(BOUNTY_STATUSES.map((status) => [status, 0]));
  let payableCents = 0;
  let paidCents = 0;
  for (const bounty of bounties) {
    const status = bountyStatus(bounty, now);
    counts[status] += 1;
    if (status === 'PAYABLE') payableCents += bounty.amountCents ?? 0;
    if (status === 'PAID') paidCents += bounty.amountCents ?? 0;
  }
  return { counts, payableCents, paidCents };
}

/**
 * An admin's "Mark paid": `{ bountyIds, note }`, the bounties shown payable (one creator's, as
 * they're paid together) and the payment's reference. -> `{ ok, data }` or `{ ok: false, message }`
 */
export function parseMarkPaid(body, isId) {
  const ids = body?.bountyIds;
  if (!Array.isArray(ids) || !ids.length || ids.length > MARK_PAID_MAX || !ids.every((id) => typeof id === 'string' && isId(id))) {
    return { ok: false, message: 'bountiesInvalid' };
  }
  const note = sanitizeText(body?.note, { maxLength: PAID_NOTE_MAX });
  if (!note) return { ok: false, message: 'bountyNoteMissing' };
  return { ok: true, data: { bountyIds: [...new Set(ids)], note } };
}
