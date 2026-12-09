import { Prisma } from '@prisma/client';
import { prisma } from '../prisma.js';
import { CANCEL_REASONS, HOLD_REASONS, bountyStatus, countBountyPayment } from '../utils/creatorBounties.js';

// Creator payouts (docs/API.md "Creator payouts"): one bounty per follower who pays

const BOUNTY_SELECT = {
  id: true,
  promoCodeId: true,
  followerId: true,
  plan: true,
  monthlyPayments: true,
  yearlyPayments: true,
  invoiceIds: true,
  paymentIntentIds: true,
  cardFingerprint: true,
  lastPaymentAt: true,
  earnedAt: true,
  payableAt: true,
  amountCents: true,
  currency: true,
  heldAt: true,
  holdReason: true,
  paidAt: true,
  paidNote: true,
  cancelledAt: true,
  cancelReason: true,
  createdAt: true,
};

/** The code an account signed up with, as the bounty rules read it (utils/creatorBounties.js), or null. */
export const findFollowerPromo = async (userId) =>
  (
    await prisma.profile.findUnique({
      where: { userId },
      select: { promoCode: { select: { id: true, ownerId: true, freePlan: true, active: true, creatorId: true } } },
    })
  )?.promoCode ?? null;

/**
 * A follower's paid invoice counted on their bounty (utils/creatorBounties.js countBountyPayment),
 * in one transaction with the code's row locked: so the same invoice twice, two invoices at once,
 * or two followers with the same card at once are each judged after the other. Newly earned with
 * a card that an earlier bounty of the code (not cancelled) has: held for an admin.
 * -> `{ bounty, changed }`
 */
export const countBountyPaymentInDB = ({ promoCodeId, followerId, payment, fingerprint = null, now = new Date() }) =>
  prisma.$transaction(async (tx) => {
    await tx.$queryRaw`SELECT 1 FROM "promo_code" WHERE "id" = ${promoCodeId} FOR UPDATE`;
    const bounty = await tx.creatorBounty.findUnique({ where: { followerId }, select: BOUNTY_SELECT });
    // One bounty per follower, ever: theirs stays with the code it began with
    if (bounty && bounty.promoCodeId !== promoCodeId) return { bounty, changed: false };
    const next = countBountyPayment(bounty, payment, { fingerprint, now });
    if (!next) return { bounty, changed: false };
    if (next.earnedAt && next.cardFingerprint) {
      const twin = await tx.creatorBounty.findFirst({
        where: {
          promoCodeId,
          cardFingerprint: next.cardFingerprint,
          cancelledAt: null,
          ...(bounty ? { id: { not: bounty.id }, createdAt: { lt: bounty.createdAt } } : {}),
        },
        select: { id: true },
      });
      if (twin) Object.assign(next, { heldAt: now, holdReason: HOLD_REASONS.sameCard });
    }
    const saved = bounty
      ? await tx.creatorBounty.update({ where: { id: bounty.id }, data: next, select: BOUNTY_SELECT })
      : await tx.creatorBounty.create({ data: { promoCodeId, followerId, ...next }, select: BOUNTY_SELECT });
    return { bounty: saved, changed: true };
  });

/**
 * A refund of a counted payment (`charge.refunded`'s payment intent): its bounty, unless paid
 * already, is cancelled for good. -> the bounties cancelled (`{ id, promoCodeId }`)
 */
export const cancelRefundedBountiesInDB = (paymentIntentId, now = new Date()) =>
  prisma.$transaction(async (tx) => {
    const found = await tx.creatorBounty.findMany({
      where: { paymentIntentIds: { has: paymentIntentId }, paidAt: null, cancelledAt: null },
      select: { id: true, promoCodeId: true },
    });
    if (!found.length) return [];
    await tx.creatorBounty.updateMany({
      where: { id: { in: found.map((b) => b.id) }, paidAt: null, cancelledAt: null },
      data: { cancelledAt: now, cancelReason: CANCEL_REASONS.refunded },
    });
    return found;
  });

/** Every bounty of these codes, newest first, with the follower's name (null once their account has gone). */
export const findBountiesForCodes = (promoCodeIds) =>
  promoCodeIds.length
    ? prisma.creatorBounty.findMany({
        where: { promoCodeId: { in: promoCodeIds } },
        select: { ...BOUNTY_SELECT, follower: { select: { name: true } } },
        orderBy: [{ createdAt: 'desc' }, { id: 'desc' }],
      })
    : Promise.resolve([]);

/**
 * "Mark paid": the bounties given, paid together with one reference, in one transaction with
 * their rows locked. All or nothing: any that isn't PAYABLE now (paid meanwhile, cancelled by a
 * refund, held, or not found) changes nothing. -> `{ ok: true, count, cents }` or `{ ok: false }`
 */
export const markBountiesPaidInDB = ({ bountyIds, note, paidById, now = new Date() }) =>
  prisma.$transaction(async (tx) => {
    await tx.$queryRaw`SELECT 1 FROM "creator_bounty" WHERE "id" IN (${Prisma.join(bountyIds)}) FOR UPDATE`;
    const rows = await tx.creatorBounty.findMany({ where: { id: { in: bountyIds } }, select: BOUNTY_SELECT });
    if (rows.length !== bountyIds.length || rows.some((row) => bountyStatus(row, now) !== 'PAYABLE')) return { ok: false };
    await tx.creatorBounty.updateMany({ where: { id: { in: bountyIds } }, data: { paidAt: now, paidNote: note, paidById } });
    return { ok: true, count: rows.length, cents: rows.reduce((sum, row) => sum + (row.amountCents ?? 0), 0) };
  });

/**
 * A held bounty decided: `pay` lets it go on as any other (paid once payable), else it's
 * cancelled. Only while it's held. -> the bounty, null when there's none, or `{ notHeld: true }`
 */
export async function decideHeldBountyInDB(id, { pay, now = new Date() }) {
  const changed = await prisma.creatorBounty.updateMany({
    where: { id, heldAt: { not: null }, paidAt: null, cancelledAt: null },
    data: pay ? { heldAt: null } : { cancelledAt: now, cancelReason: CANCEL_REASONS.admin },
  });
  const bounty = await prisma.creatorBounty.findUnique({ where: { id }, select: BOUNTY_SELECT });
  if (!bounty) return null;
  return changed.count ? bounty : { notHeld: true };
}
