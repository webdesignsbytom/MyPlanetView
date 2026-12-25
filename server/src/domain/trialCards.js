// The cards free days were started on (TrialCard; docs/API.md "Free trials"): thin queries. The
// rules are in utils/trialCards.js.
import { prisma } from '../prisma.js';
import { cardHadFreeDaysElsewhere } from '../utils/trialCards.js';

/** The row of a free-days subscription already checked, or null. */
export const findTrialCard = (stripeSubscriptionId) =>
  prisma.trialCard.findUnique({ where: { stripeSubscriptionId }, select: { userId: true, refusedAt: true } });

/** Who to email about a refused trial. */
export const findTrialCardOwner = (userId) => prisma.user.findUnique({ where: { id: userId }, select: { email: true, name: true } });

/** The account's latest free-days subscription (the pages' notice), or null. */
export const findLatestTrialCard = (userId) =>
  // Never without an account: `userId: undefined` would be no filter at all
  userId ? prisma.trialCard.findFirst({ where: { userId }, orderBy: { createdAt: 'desc' }, select: { refusedAt: true } }) : null;

/**
 * Record a free-days subscription's card, refused (`refusedAt`) when the card had free days on
 * another account. Under a lock on the card, so two accounts starting free days on it at once
 * can't both go through. One row per subscription: a later event about it finds the row and
 * changes nothing. -> `{ row: { userId, refusedAt }, created }`
 */
export function recordTrialCardInDB({ stripeSubscriptionId, userId, cardHash, now = new Date() }) {
  return prisma.$transaction(async (tx) => {
    await tx.$executeRaw`SELECT pg_advisory_xact_lock(hashtext(${`trial-card:${cardHash}`}))`;
    const known = await tx.trialCard.findUnique({ where: { stripeSubscriptionId }, select: { userId: true, refusedAt: true } });
    if (known) return { row: known, created: false };
    const earlier = await tx.trialCard.findMany({ where: { cardHash, refusedAt: null }, select: { userId: true, refusedAt: true }, take: 20 });
    const refusedAt = cardHadFreeDaysElsewhere(earlier, userId) ? now : null;
    const row = await tx.trialCard.create({
      data: { stripeSubscriptionId, userId, cardHash, refusedAt },
      select: { userId: true, refusedAt: true },
    });
    return { row, created: true };
  });
}
