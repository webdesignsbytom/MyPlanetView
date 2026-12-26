// Mock mode only: special offers for free members (HISTORY.md job 22; docs/API.md "Special offers").
// `db.dealOffers` holds the offers sent, as the server's `deal_offer` rows; nothing sends them
// here (no emails in mock mode), so a test or the store puts one in. The rules are the server's
// (utils/plans/dealOffers.js). Checkout takes a running one at once, as the server's webhook does,
// and the subscription keeps its id, so GET /billing's `dealKept` says the price paid.
import { getDb } from './store';
import { dealView, isRunningDeal } from '@/utils/plans/dealOffers';

const offers = () => {
  const db = getDb();
  if (!Array.isArray(db.dealOffers)) db.dealOffers = [];
  return db.dealOffers;
};

/** The account's newest offer not taken that hasn't ended, or null. */
export const runningDealOf = (userId, now = new Date()) =>
  offers()
    .filter((offer) => offer.userId === userId && isRunningDeal(offer, now))
    .sort((a, b) => String(b.sentAt).localeCompare(String(a.sentAt)))[0] ?? null;

/** GET /billing's `deal`: null with a live subscription, as the server's; `prices` in `currency`. */
export const dealFor = (userId, { live = false, now = new Date(), currency } = {}) => (live ? null : dealView(runningDealOf(userId, now), now, currency));

/** GET /billing's `dealKept`: the offer the live subscription took, `{ percentOff, since }`, or null. */
export function keptDealOf(sub, { live = false } = {}) {
  if (!live || !sub?.dealOfferId) return null;
  const offer = offers().find((each) => each.id === sub.dealOfferId && each.takenAt);
  return offer ? { percentOff: offer.percentOff, since: offer.takenAt } : null;
}

/** A Checkout with the offer, paid: taken on `plan`. -> its id */
export function takeDeal(offer, plan, now = new Date()) {
  Object.assign(offer, { takenAt: now.toISOString(), plan });
  return offer.id;
}
