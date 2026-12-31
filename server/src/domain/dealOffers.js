// Special offers for free members (HISTORY.md job 22; docs/API.md "Special offers"): thin queries.
// The rules are utils/dealOffers.js's.
import { prisma } from '../prisma.js';

/**
 * The accounts that may have an offer now: they said yes to special offers, are verified and
 * active, signed up before `signedUpBefore`, have never had a subscription (a row with no
 * Stripe subscription is only a customer from a Checkout never finished, or a gift bought), have
 * no complimentary plan running, and had no offer after `gapStart`. Those waiting longest first.
 */
export const findDealCandidates = ({ now, signedUpBefore, gapStart, limit = 500 }) =>
  prisma.$queryRaw`
    SELECT u."id" AS "userId", u."email", u."name", pr."currency"
    FROM "user" u
    JOIN "profile" pr ON pr."userId" = u."id" AND pr."offerEmails" = true
    WHERE u."emailVerified" = true AND u."isActive" = true AND u."createdAt" <= ${signedUpBefore}
      AND (u."bouncedEmail" IS NULL OR lower(u."bouncedEmail") <> lower(u."email"))
      AND NOT EXISTS (SELECT 1 FROM "subscription" s WHERE s."userId" = u."id" AND s."stripeSubscriptionId" IS NOT NULL)
      AND NOT EXISTS (SELECT 1 FROM "plan_grant" g WHERE g."userId" = u."id" AND g."startsAt" <= ${now} AND g."endsAt" > ${now})
      AND NOT EXISTS (SELECT 1 FROM "deal_offer" d WHERE d."userId" = u."id" AND d."sentAt" > ${gapStart})
    ORDER BY (SELECT MAX(d."sentAt") FROM "deal_offer" d WHERE d."userId" = u."id") ASC NULLS FIRST, u."createdAt", u."id"
    LIMIT ${limit}`;

/**
 * Claim an offer for one account: made only while it has none after `gapStart`, under a lock of
 * its own, so two runs at once never both send. -> the new offer, or null
 */
export const claimDealOfferInDB = ({ userId, percentOff, sentAt, endsAt, gapStart }) =>
  prisma.$transaction(async (tx) => {
    await tx.$executeRaw`SELECT pg_advisory_xact_lock(hashtext(${`deal-offer:${userId}`}))`;
    const recent = await tx.dealOffer.findFirst({ where: { userId, sentAt: { gt: gapStart } }, select: { id: true } });
    if (recent) return null;
    return tx.dealOffer.create({ data: { userId, percentOff, sentAt, endsAt } });
  });

/** An offer whose email didn't go: removed, so it's tried another day. */
export const deleteDealOfferInDB = (id) => prisma.dealOffer.deleteMany({ where: { id, takenAt: null } });

/** The account's newest offer not taken that hasn't ended, or null. */
export const findRunningDealOffer = (userId, now = new Date()) =>
  prisma.dealOffer.findFirst({ where: { userId, takenAt: null, endsAt: { gt: now } }, orderBy: { sentAt: 'desc' } });

/**
 * The webhook saw a subscription a Checkout with the offer started: taken, once (a Checkout
 * begun on its last day counts though it's paid after). -> whether it changed
 */
export async function markDealOfferTakenInDB({ id, userId, plan, subscriptionRef = null, now = new Date() }) {
  const { count } = await prisma.dealOffer.updateMany({ where: { id, userId, takenAt: null }, data: { takenAt: now, plan, subscriptionRef } });
  return count > 0;
}

/**
 * The offer the account's subscription `subscriptionRef` took, if any: its discount stands for as
 * long as that subscription lives (a coupon `forever`, kept through changes of plan).
 */
export const findKeptDealOffer = (userId, subscriptionRef) =>
  subscriptionRef
    ? prisma.dealOffer.findFirst({ where: { userId, subscriptionRef, takenAt: { not: null } }, select: { percentOff: true, takenAt: true } })
    : null;

/** The offers these accounts' subscriptions took, for the trial reminders: `[{ userId, subscriptionRef, percentOff }]`. */
export const findTakenDealOffers = (userIds) =>
  prisma.dealOffer.findMany({ where: { userId: { in: userIds }, takenAt: { not: null } }, select: { userId: true, subscriptionRef: true, percentOff: true } });
