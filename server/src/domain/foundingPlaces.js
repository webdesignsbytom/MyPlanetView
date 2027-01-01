import { prisma } from '../prisma.js';
import { FOUNDING_PLACES } from '../utils/constants/plans.js';
import { placeChangeFor, placeCounts } from '../utils/foundingPlaces.js';

// Founding members' places (docs/API.md "Founding members' price"): one per account, counted
// under a lock so two Checkouts at once can't both take the 500th. The rules are pure
// (utils/foundingPlaces.js); these read and write the rows.

const PLACE_SELECT = { id: true, userId: true, subscriptionRef: true, claimedAt: true, holdUntil: true, paidAt: true, endedAt: true };

// Every claim and change of a place runs holding this lock (a transaction-level advisory lock,
// let go when its transaction ends; any number unused elsewhere would do). There's no row to
// lock, as a promo code's claims lock theirs (claimPromoCodeInDB): a place is a row of its own.
const lockPlaces = (tx) => tx.$executeRaw`SELECT pg_advisory_xact_lock(7140500)`;

const time = (value) => (value instanceof Date ? value.getTime() : new Date(value).getTime());

// The places that count: paid for (for good), or held and not lapsed
const countingWhere = (now) => ({ OR: [{ paidAt: { not: null } }, { holdUntil: { gt: now } }] });

/** How many of the FOUNDING_PLACES are taken at `now`. */
export const countTakenPlaces = (now = new Date(), db = prisma) => db.foundingPlace.count({ where: countingWhere(now) });

/** An account's place, or null. */
export const findFoundingPlace = (userId) => prisma.foundingPlace.findUnique({ where: { userId }, select: PLACE_SELECT });

/**
 * Claim a place for `userId`, held until `holdUntil` (a Checkout's hour; a trial's days follow
 * from its subscription), under the lock. The account's own place, paid or held, is kept (a hold
 * only ever moves later); a lost one gives nothing; otherwise one is taken while fewer than
 * FOUNDING_PLACES count. -> the place, or null when there's none for it
 */
export const claimFoundingPlaceInDB = ({ userId, holdUntil, now = new Date() }) =>
  prisma.$transaction(async (tx) => {
    await lockPlaces(tx);
    const own = await tx.foundingPlace.findUnique({ where: { userId }, select: PLACE_SELECT });
    if (own?.endedAt) return null;
    if (placeCounts(own, now)) {
      if (own.paidAt || time(own.holdUntil) >= time(holdUntil)) return own;
      return tx.foundingPlace.update({ where: { id: own.id }, data: { holdUntil }, select: PLACE_SELECT });
    }
    if ((await countTakenPlaces(now, tx)) >= FOUNDING_PLACES) return null;
    // A hold that lapsed (a Checkout never finished) is taken afresh
    const data = { holdUntil, claimedAt: now, subscriptionRef: null };
    return own
      ? tx.foundingPlace.update({ where: { id: own.id }, data, select: PLACE_SELECT })
      : tx.foundingPlace.create({ data: { userId, ...data }, select: PLACE_SELECT });
  });

/**
 * What a subscription's news means for the account's place (utils/foundingPlaces.js
 * placeChangeFor), applied under the lock. A subscription on the founding price with no place
 * (a hold that lapsed while its payment went through) is recorded all the same: the price was
 * this site's to give; `overflow` says it took a place past FOUNDING_PLACES.
 * -> `{ action, place, overflow }` (`place` null once released)
 */
export const applyFoundingChangeInDB = ({ userId, facts, now = new Date() }) =>
  prisma.$transaction(async (tx) => {
    await lockPlaces(tx);
    const place = await tx.foundingPlace.findUnique({ where: { userId }, select: PLACE_SELECT });
    const change = placeChangeFor(place, facts, now);
    if (!change.action) return { action: null, place, overflow: false };
    if (change.action === 'release') {
      await tx.foundingPlace.delete({ where: { id: place.id } });
      return { action: 'release', place: null, overflow: false };
    }
    if (change.action === 'end') {
      const ended = await tx.foundingPlace.update({ where: { id: place.id }, data: { endedAt: now }, select: PLACE_SELECT });
      return { action: 'end', place: ended, overflow: false };
    }
    // pay or hold: the place counts from now, if it didn't already
    const overflow = !placeCounts(place, now) && (await countTakenPlaces(now, tx)) >= FOUNDING_PLACES;
    const data =
      change.action === 'pay'
        ? { paidAt: place?.paidAt ?? now, holdUntil: null, subscriptionRef: facts.ref ?? place?.subscriptionRef ?? null }
        : { holdUntil: change.holdUntil, subscriptionRef: facts.ref ?? place?.subscriptionRef ?? null };
    const saved = place
      ? await tx.foundingPlace.update({ where: { id: place.id }, data, select: PLACE_SELECT })
      : await tx.foundingPlace.create({ data: { userId, claimedAt: now, ...data }, select: PLACE_SELECT });
    return { action: change.action, place: saved, overflow };
  });

/**
 * Retention, for the daily cron: places never paid for whose hold lapsed before `before` (a
 * Checkout never finished, an unpaid account deleted). They count for nothing already. -> `{ count }`
 */
export const deleteLapsedFoundingHoldsInDB = (before) =>
  prisma.foundingPlace.deleteMany({ where: { paidAt: null, OR: [{ holdUntil: null }, { holdUntil: { lt: before } }] } });

/**
 * A first payment refunded with "Cancel and refund" (docs/API.md "Refunds"): the place that
 * subscription took goes back to the 250, paid or not, under the lock. Its later events find no
 * place and change nothing (utils/foundingPlaces.js placeChangeFor). -> `{ count }`
 */
export const releaseRefundedFoundingPlaceInDB = ({ userId, subscriptionRef }) =>
  prisma.$transaction(async (tx) => {
    await lockPlaces(tx);
    return tx.foundingPlace.deleteMany({ where: { userId, subscriptionRef } });
  });
