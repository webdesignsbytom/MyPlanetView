// Gifts of a year of a paid plan (docs/API.md "Gifts"): thin queries.
import { prisma } from '../prisma.js';
import { generateShareCode } from '../utils/shareCodes.js';
import { GIFT_REASON, giftWindow, lifetimeCoversGift, subscriptionCoversGift } from '../utils/gifts.js';

const GIFT_SELECT = {
  id: true,
  code: true,
  plan: true,
  months: true,
  amountPence: true,
  currency: true,
  toName: true,
  message: true,
  paidAt: true,
  paymentPendingAt: true,
  refundedAt: true,
  redeemedAt: true,
  createdAt: true,
};

/** A new, unpaid gift with a fresh code (a clash, vanishingly rare, tries another). */
export async function createGiftInDB({ plan, months, amountPence, currency = 'gbp', buyerId, toName, message }) {
  for (let attempt = 0; ; attempt++) {
    try {
      return await prisma.giftCode.create({
        data: { code: generateShareCode(), plan, months, amountPence, currency, buyerId, toName, message },
        select: GIFT_SELECT,
      });
    } catch (err) {
      if (err?.code !== 'P2002' || attempt >= 4) throw err;
    }
  }
}

/** The Checkout session that pays for it. */
export const setGiftSessionInDB = (giftId, stripeSessionId) =>
  prisma.giftCode.update({ where: { id: giftId }, data: { stripeSessionId } });

/** Forget an unpaid gift whose Checkout couldn't be made. */
export const deleteUnpaidGiftInDB = (giftId) => prisma.giftCode.deleteMany({ where: { id: giftId, paidAt: null } });

/**
 * Stripe says it's paid (its Checkout session, once): set `paidAt` and the payment. -> the
 * gift with its buyer's address and name, for the email, or null (already paid, or not this
 * session's).
 */
export async function markGiftPaidInDB({ giftId, stripeSessionId, stripePaymentIntentId, now = new Date() }) {
  const { count } = await prisma.giftCode.updateMany({
    where: { id: giftId, stripeSessionId, paidAt: null },
    data: { paidAt: now, paymentPendingAt: null, stripePaymentIntentId: stripePaymentIntentId || null },
  });
  if (!count) return null;
  return prisma.giftCode.findUnique({
    where: { id: giftId },
    select: { ...GIFT_SELECT, buyer: { select: { email: true, name: true, isActive: true } } },
  });
}

/**
 * Its Checkout completed with the money still on its way (a bank debit; docs/API.md "Late
 * payments"): kept from the clean-up until Stripe says. -> whether it was marked
 */
export async function markGiftPaymentPendingInDB({ giftId, stripeSessionId, now = new Date() }) {
  const { count } = await prisma.giftCode.updateMany({ where: { id: giftId, stripeSessionId, paidAt: null }, data: { paymentPendingAt: now } });
  return count > 0;
}

/** Its late payment failed: the clean-up's again. -> the gift with its buyer, or null */
export async function markGiftPaymentFailedInDB({ giftId, stripeSessionId }) {
  const { count } = await prisma.giftCode.updateMany({
    where: { id: giftId, stripeSessionId, paidAt: null, paymentPendingAt: { not: null } },
    data: { paymentPendingAt: null },
  });
  if (!count) return null;
  return prisma.giftCode.findUnique({
    where: { id: giftId },
    select: { ...GIFT_SELECT, buyer: { select: { email: true, name: true, isActive: true } } },
  });
}

/**
 * Stripe says its payment was refunded: a gift not yet redeemed can't be any more.
 * -> `{ gift, redeemed }` (redeemed: it was used already, so its year runs on), or null.
 */
export async function markGiftRefundedInDB(stripePaymentIntentId, now = new Date()) {
  const gift = await prisma.giftCode.findUnique({
    where: { stripePaymentIntentId },
    select: { id: true, redeemedAt: true, refundedAt: true, grantId: true },
  });
  if (!gift || gift.refundedAt) return null;
  if (gift.redeemedAt) return { gift, redeemed: true };
  await prisma.giftCode.updateMany({ where: { id: gift.id, redeemedAt: null, refundedAt: null }, data: { refundedAt: now } });
  return { gift, redeemed: false };
}

/** The gifts someone bought and paid for, newest first. */
export const findGiftsBoughtBy = (buyerId) =>
  prisma.giftCode.findMany({
    // Paid, or paid late with the money on its way (docs/API.md "Late payments")
    where: { buyerId, OR: [{ paidAt: { not: null } }, { paymentPendingAt: { not: null } }] },
    select: GIFT_SELECT,
    orderBy: { createdAt: 'desc' },
  });

/** A paid gift by its code, with the buyer's name (its page). */
export const findGiftByCode = (code) =>
  prisma.giftCode.findFirst({
    where: { code, paidAt: { not: null } },
    select: { ...GIFT_SELECT, buyer: { select: { name: true } } },
  });

const REDEEM_GIFT_SELECT = { id: true, plan: true, months: true, redeemedAt: true, refundedAt: true };

/**
 * Whether `userId` may redeem `gift` now, read through `db` (the redeem's transaction, or the check
 * before it). -> `{ grants }` (the account's memberships not yet over, for when the gift runs), or
 * `{ error }` as redeemGiftInDB's
 */
async function redeemCheck(db, gift, userId, now) {
  if (gift.refundedAt) return { error: 'refunded' };
  if (gift.redeemedAt) return { error: 'used' };
  const [subscription, grants] = await Promise.all([
    db.subscription.findUnique({ where: { userId }, select: { plan: true, status: true } }),
    db.planGrant.findMany({ where: { userId, endsAt: { gt: now } }, select: { plan: true, startsAt: true, endsAt: true } }),
  ]);
  if (subscriptionCoversGift(subscription, gift.plan) || lifetimeCoversGift(grants, gift.plan, now)) return { error: 'covered' };
  return { grants };
}

/**
 * Whether `userId` could redeem the gift now, nothing locked or written: asked before a free trial
 * is ended for it (2 Jan 2027, the browser test run's finding 54), so a trial is never ended for a
 * gift that's used, refunded or of no use to the account. -> `{ gift: { id, plan, months } }`, or
 * `{ error }` as redeemGiftInDB's
 */
export async function checkGiftRedeemableInDB({ code, userId, now = new Date() }) {
  const gift = await prisma.giftCode.findFirst({ where: { code, paidAt: { not: null } }, select: REDEEM_GIFT_SELECT });
  if (!gift) return { error: 'notFound' };
  const { error } = await redeemCheck(prisma, gift, userId, now);
  return error ? { error } : { gift: { id: gift.id, plan: gift.plan, months: gift.months } };
}

/**
 * Redeem a gift for `userId`, with its row locked so it's redeemed once: a membership of its
 * plan for its months (after any of the same plan the account has running: gifts stack).
 * -> `{ grant }`, or `{ error }`: 'notFound' (no such paid gift), 'used' (redeemed), 'refunded'
 * (its payment was given back), 'covered' (the account already pays for that plan or better, or has it for life).
 */
export const redeemGiftInDB = ({ code, userId, now = new Date() }) =>
  prisma.$transaction(async (tx) => {
    const [locked] = await tx.$queryRaw`SELECT "id" FROM "gift_code" WHERE "code" = ${code} AND "paidAt" IS NOT NULL FOR UPDATE`;
    if (!locked) return { error: 'notFound' };
    const gift = await tx.giftCode.findUnique({ where: { id: locked.id }, select: REDEEM_GIFT_SELECT });
    const check = await redeemCheck(tx, gift, userId, now);
    if (check.error) return { error: check.error };
    const { grants } = check;

    const { startsAt, endsAt } = giftWindow({ grants, plan: gift.plan, months: gift.months, now });
    const grant = await tx.planGrant.create({
      data: { userId, plan: gift.plan, startsAt, endsAt, reason: GIFT_REASON },
      select: { id: true, plan: true, startsAt: true, endsAt: true },
    });
    await tx.giftCode.update({ where: { id: gift.id }, data: { redeemedById: userId, redeemedAt: now, grantId: grant.id } });
    return { grant };
  });

/**
 * The daily clean-up: gifts whose Checkout was never finished, or whose late payment didn't clear
 * (one still on its way waits until `pendingBefore`: docs/API.md "Late payments"). -> `{ count }`
 */
export const deleteUnpaidGiftsInDB = (olderThan, pendingBefore = olderThan) =>
  prisma.giftCode.deleteMany({
    where: { paidAt: null, createdAt: { lt: olderThan }, OR: [{ paymentPendingAt: null }, { paymentPendingAt: { lt: pendingBefore } }] },
  });
