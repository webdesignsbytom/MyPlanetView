import { describe, expect, it } from 'vitest';
import { REFUND_BUTTON, refundConfirmText, refundOfferText, refundedText } from '@/utils/plans/planRefunds';

describe('"Cancel and refund" words', () => {
  it('says until when, and what it does', () => {
    expect(REFUND_BUTTON).toBe('Cancel and refund');
    expect(refundOfferText({ until: '2027-01-11T10:00:00.000Z' })).toBe(
      'Until 11 Jan 2027, you can have your first payment back in full. Your plan ends at once and you move to Economy; nothing is deleted.',
    );
  });

  it('asks first, and says a founding member’s place goes back', () => {
    expect(refundConfirmText({})).toBe(
      'Your plan ends now and you move to Economy. Your first payment, and anything else charged on this plan since, goes back in full to the card you paid with. You can only do this once.',
    );
    expect(refundConfirmText({ founding: { standing: 'MEMBER' } })).toContain('Your founding members’ place goes back to the others, and its price with it.');
    expect(refundConfirmText({ founding: { standing: 'HELD' } })).not.toContain('founding');
  });

  it('says how much is on its way back', () => {
    expect(refundedText({ amount: 898, currency: 'GBP' })).toBe(
      'Done: £8.98 is on its way back to your card, and you’re on Economy. Your bank may take a few days to show it.',
    );
    expect(refundedText({ amount: 799, currency: 'USD' })).toContain('$7.99');
    expect(refundedText(null)).toBe('Done: your payment is on its way back to your card, and you’re on Economy.');
  });
});
