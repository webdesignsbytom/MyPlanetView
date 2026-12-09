// Mock mode only. Creator payouts (docs/API.md "Creator payouts"), as the server's
// utils/creatorBounties.js (where a bounty stands, the totals, an admin's "Mark paid"),
// domain/creatorBounties.js (marking paid, paying or cancelling a held one) and
// controllers/creatorPayouts.js (the page's view). The mock has no Stripe, so no payment ever
// earns one here: the store's bounties are the seed's (db.creatorBounties), each a row as the
// server keeps it, the seed's followers stand-ins with a `followerName` and no account.
import { getDb } from './store';
import { sanitizeText } from './moments';
import { promoCodeView } from './promoCodes';

// In US cents, by the plan paid for (the server's)
export const BOUNTY_CENTS = Object.freeze({ REGULAR: 500, PREMIUM: 1000 });
export const BOUNTY_CURRENCY = 'usd';
export const MONTHLY_PAYMENTS_NEEDED = 2;
export const YEARLY_PAYMENTS_NEEDED = 1;
export const BOUNTY_REFUND_DAYS = 14;
export const BOUNTY_STATUSES = Object.freeze(['EARNING', 'WAITING', 'PAYABLE', 'HELD', 'PAID', 'CANCELLED']);
export const PAID_NOTE_MAX = 200;
export const MARK_PAID_MAX = 500;

// Server EVENT_MESSAGES
export const BOUNTY_MESSAGES = {
  bountyNotFound: "That bounty doesn't exist.",
  bountiesInvalid: 'Choose the bounties to mark paid.',
  bountyNoteMissing: "Add the payment's reference (PayPal or Wise), up to 200 characters.",
  bountiesNotPayable: "Some of these aren't payable any more. Reload the page and try again.",
  bountyNotHeld: "That bounty isn't held any more. Reload the page.",
};

/** Where a bounty stands (the server's bountyStatus) */
export function bountyStatus(bounty, now = new Date()) {
  if (bounty.cancelledAt) return 'CANCELLED';
  if (bounty.paidAt) return 'PAID';
  if (bounty.heldAt) return 'HELD';
  if (!bounty.earnedAt) return 'EARNING';
  return new Date(bounty.payableAt).getTime() > now.getTime() ? 'WAITING' : 'PAYABLE';
}

/** A code's totals (the server's bountyTotals) */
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

/** An admin's "Mark paid" (the server's parseMarkPaid) */
export function parseMarkPaid(body, isId) {
  const ids = body?.bountyIds;
  if (!Array.isArray(ids) || !ids.length || ids.length > MARK_PAID_MAX || !ids.every((id) => typeof id === 'string' && isId(id))) {
    return { ok: false, message: 'bountiesInvalid' };
  }
  const note = sanitizeText(body?.note, PAID_NOTE_MAX);
  if (!note) return { ok: false, message: 'bountyNoteMissing' };
  return { ok: true, data: { bountyIds: [...new Set(ids)], note } };
}

const bounties = () => getDb().creatorBounties || [];

// What the page shows of a bounty (the server's bountyView): never the card
function bountyView(bounty, now) {
  const follower = bounty.followerId ? getDb().users.find((u) => u.id === bounty.followerId) : null;
  return {
    id: bounty.id,
    follower: follower?.name ?? bounty.followerName ?? null,
    plan: bounty.plan,
    monthlyPayments: bounty.monthlyPayments,
    yearlyPayments: bounty.yearlyPayments,
    amountCents: bounty.amountCents ?? BOUNTY_CENTS[bounty.plan],
    currency: bounty.currency || BOUNTY_CURRENCY,
    status: bountyStatus(bounty, now),
    lastPaymentAt: bounty.lastPaymentAt ?? null,
    earnedAt: bounty.earnedAt ?? null,
    payableAt: bounty.payableAt ?? null,
    holdReason: bounty.holdReason ?? null,
    paidAt: bounty.paidAt ?? null,
    paidNote: bounty.paidNote ?? null,
    cancelledAt: bounty.cancelledAt ?? null,
    cancelReason: bounty.cancelReason ?? null,
    createdAt: bounty.createdAt,
  };
}

const newestFirst = (a, b) => String(b.createdAt).localeCompare(String(a.createdAt)) || String(b.id).localeCompare(String(a.id));

/** GET /api/users/admin/creator-payouts: each admin's code but a code for life, newest first */
export function creatorPayouts(now = new Date()) {
  const codes = (getDb().promoCodes || []).filter((p) => !p.ownerId && !p.freePlan).sort(newestFirst);
  const creators = codes.map((promo) => {
    const view = promoCodeView(promo);
    const own = bounties()
      .filter((b) => b.promoCodeId === promo.id)
      .sort(newestFirst);
    return {
      id: promo.id,
      code: promo.code,
      label: promo.label,
      active: promo.active,
      creator: view.creator,
      signUps: view.signUps,
      paying: view.paying,
      ...bountyTotals(own, now),
      bounties: own.map((bounty) => bountyView(bounty, now)),
    };
  });
  return {
    creators,
    rules: {
      cents: BOUNTY_CENTS,
      currency: BOUNTY_CURRENCY,
      monthlyPayments: MONTHLY_PAYMENTS_NEEDED,
      yearlyPayments: YEARLY_PAYMENTS_NEEDED,
      refundDays: BOUNTY_REFUND_DAYS,
    },
  };
}

/** Marks them paid, all or none: every one must be payable now. -> `{ ok, count, cents }` */
export function markBountiesPaid({ bountyIds, note, paidById, now = new Date() }) {
  const rows = bountyIds.map((id) => bounties().find((b) => b.id === id));
  if (rows.some((row) => !row || bountyStatus(row, now) !== 'PAYABLE')) return { ok: false };
  const paidAt = now.toISOString();
  for (const row of rows) Object.assign(row, { paidAt, paidNote: note, paidById });
  return { ok: true, count: rows.length, cents: rows.reduce((sum, row) => sum + (row.amountCents ?? 0), 0) };
}

/** A held bounty paid as any other (`pay`) or cancelled. -> the row, null, or `{ notHeld: true }` */
export function decideHeldBounty(id, { pay, now = new Date() }) {
  const row = bounties().find((b) => b.id === id);
  if (!row) return null;
  if (!row.heldAt || row.paidAt || row.cancelledAt) return { notHeld: true };
  // As the server, the reason stays: it was held once
  if (pay) row.heldAt = null;
  else Object.assign(row, { cancelledAt: now.toISOString(), cancelReason: 'ADMIN' });
  return row;
}
