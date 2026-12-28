// "Cancel and refund" (docs/API.md "Refunds"; 28 Dec 2026, the user's wish): the account page's
// words. In the 14 days after the account's first payment (REFUND_DAYS), it gives that payment back
// and ends the plan at once; once per account and per card. Pure.
import { formatPrice, planOf } from '@/utils/constants/plans';
import { formatDay } from '@/utils/functions/dates';

export const REFUND_TITLE = 'Changed your mind?';
export const REFUND_BUTTON = 'Cancel and refund';

const ECONOMY = () => planOf('FREE').name;

/** The row's note: until when it's offered, and what it does. */
export const refundOfferText = (refund) =>
  `Until ${formatDay(refund.until)}, you can have your first payment back in full. Your plan ends at once and you move to ${ECONOMY()}; nothing is deleted.`;

/** The confirm box's words: a founding member's place goes back too. */
export function refundConfirmText(billing) {
  const founding = billing?.founding?.standing === 'MEMBER' ? ' Your founding members’ place goes back to the others, and its price with it.' : '';
  return `Your plan ends now and you move to ${ECONOMY()}. Your first payment, and anything else charged on this plan since, goes back in full to the card you paid with.${founding} You can only do this once.`;
}

/** Once it's done: how much is on its way back. */
export const refundedText = (refunded) =>
  refunded?.amount > 0
    ? `Done: ${formatPrice(refunded.amount, refunded.currency)} is on its way back to your card, and you’re on ${ECONOMY()}. Your bank may take a few days to show it.`
    : `Done: your payment is on its way back to your card, and you’re on ${ECONOMY()}.`;
