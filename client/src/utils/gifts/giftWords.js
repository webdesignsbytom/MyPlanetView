// Gifts of a year of a plan (docs/API.md "Gifts"): the words for them.
import { formatPrice, planOf } from '@/utils/constants/plans';

export const GIFT_TO_NAME_MAX = 60;
export const GIFT_MESSAGE_MAX = 300;

/** Where a gift stands, as its buyer reads it: the rubber stamp on its ticket (the gifts list). */
export const GIFT_STATUS_WORDS = Object.freeze({
  // Paid by a bank debit, its money still on its way (docs/API.md "Late payments", 31 Dec 2026)
  PENDING: 'Payment on its way',
  READY: 'Ready to give',
  REDEEMED: 'Redeemed',
  REFUNDED: 'Refunded',
});

/** Under a gift paid by a bank debit, on its ticket until its money's through. */
export const GIFT_PENDING_NOTE = 'Bank payments take a few days to clear, then its code comes by email.';

/** "A year of First Class", "6 months of Business" */
export const giftTitle = (gift) => `${gift.months === 12 ? 'A year' : `${gift.months} months`} of ${gift.planName ?? gift.name}`;

/** "£63.99", "$79.99": a gift on offer, in its currency (GET /api/gifts' `offers`) */
export const giftPrice = (offer) => formatPrice(offer.pence, offer.currency || 'GBP');

/**
 * The gift page's question before a gift ends a free trial (2 Jan 2027, the browser test run's
 * finding 54; the user: "let them use a gift"): `trial` the redeem's 409 (`{ plan, planName }`),
 * `gift` the gift's page. A gift of a lower plan than the one being tried says so plainly.
 * -> `{ header, message, confirmLabel, cancelLabel }`, ConfirmModal's
 */
export function giftTrialQuestion({ trial, gift }) {
  const trialName = trial?.planName ?? planOf(trial?.plan).name;
  const giftName = gift.planName ?? planOf(gift.plan).name;
  const length = `${gift.months || 12} months`;
  const lower = planOf(gift.plan).rank < planOf(trial?.plan).rank;
  return {
    header: 'End your free trial?',
    message: `Using this gift ends your ${trialName} free trial now, so you won’t be charged for it. You’ll have ${giftName} for ${length}${lower ? ` instead of ${trialName}` : ''}.`,
    confirmLabel: 'Use the gift',
    cancelLabel: 'Keep my trial',
  };
}
