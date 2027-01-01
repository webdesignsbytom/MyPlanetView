import { prisma } from '../prisma.js';

// "Cancel and refund" (docs/API.md "Refunds"; utils/planRefunds.js): an account's first payment
// given back, once per account and once per card.

const REFUND_SELECT = { id: true, userId: true, stripeSubscriptionId: true, cardHash: true, amount: true, currency: true, refundedAt: true };

/** The account's refund, claimed or made, or null. */
export const findPlanRefund = (userId) =>
  userId ? prisma.planRefund.findUnique({ where: { userId }, select: REFUND_SELECT }) : Promise.resolve(null);

/** The account's subscriptions' records, for the first payment (`chargedAt`). */
export const findChargedRuns = (userId) =>
  userId
    ? prisma.subscriptionRun.findMany({ where: { userId, chargedAt: { not: null } }, select: { stripeSubscriptionId: true, chargedAt: true } })
    : Promise.resolve([]);

/**
 * The refund claimed for this subscription before Stripe is asked, under a lock on the card, so two
 * presses or two accounts with one card can't both have it. A card that had a refund on another
 * account (or one since deleted) is refused; with no card to tell by (`cardHash` null), only the
 * account's own once counts. -> `{ refund }`, or `{ error: 'card' | 'used' | 'busy' }`
 */
export async function claimPlanRefundInDB({ userId, stripeSubscriptionId, cardHash }) {
  try {
    return await claimInTransaction({ userId, stripeSubscriptionId, cardHash });
  } catch (err) {
    // Claimed at the same moment by another press (the account's own row, unique)
    if (err?.code === 'P2002') return { error: 'busy' };
    throw err;
  }
}

const claimInTransaction = ({ userId, stripeSubscriptionId, cardHash }) =>
  prisma.$transaction(async (tx) => {
    if (cardHash) await tx.$executeRaw`SELECT pg_advisory_xact_lock(hashtext(${`plan-refund:${cardHash}`}))`;
    const own = await tx.planRefund.findUnique({ where: { userId }, select: REFUND_SELECT });
    if (own) return own.stripeSubscriptionId === stripeSubscriptionId ? { refund: own } : { error: 'used' };
    if (cardHash) {
      const other = await tx.planRefund.findFirst({ where: { cardHash, OR: [{ userId: null }, { userId: { not: userId } }] }, select: { id: true } });
      if (other) return { error: 'card' };
    }
    return { refund: await tx.planRefund.create({ data: { userId, stripeSubscriptionId, cardHash }, select: REFUND_SELECT }) };
  });

/** Stripe has given it back: the amount and when (the first time only). */
export const markPlanRefundedInDB = (id, { amount, currency, now = new Date() }) =>
  prisma.planRefund.updateMany({ where: { id, refundedAt: null }, data: { amount, currency: currency.toUpperCase(), refundedAt: now } });
