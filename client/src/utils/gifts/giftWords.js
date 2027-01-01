// Gifts of a year of a plan (docs/API.md "Gifts"): the words for them.
import { formatPrice } from '@/utils/constants/plans';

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
