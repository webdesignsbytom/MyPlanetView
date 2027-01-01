import { describe, expect, it } from 'vitest';
import { GIFT_MESSAGE_MAX, GIFT_PENDING_NOTE, GIFT_STATUS_WORDS, GIFT_TO_NAME_MAX, giftPrice, giftTitle, giftTrialQuestion } from '@/utils/gifts/giftWords';

describe('giftWords', () => {
  it('names a year of a plan', () => {
    expect(giftTitle({ months: 12, planName: 'First Class' })).toBe('A year of First Class');
    expect(giftTitle({ months: 12, name: 'Business' })).toBe('A year of Business');
  });

  // Every gift is a year today, so this never shows yet
  it('names some months of a plan without a stray "A"', () => {
    expect(giftTitle({ months: 6, name: 'Business' })).toBe('6 months of Business');
  });

  it('prefers the plan’s name to the gift’s own', () => {
    expect(giftTitle({ months: 12, planName: 'Business', name: 'Something else' })).toBe('A year of Business');
  });

  it('prices an offer in its own currency, pounds when it names none', () => {
    expect(giftPrice({ pence: 6399 })).toBe('£63.99');
    expect(giftPrice({ pence: 4950 })).toBe('£49.50');
    expect(giftPrice({ pence: 7999, currency: 'USD' })).toBe('$79.99');
    expect(giftPrice({ pence: 11999, currency: 'AUD' })).toBe('A$119.99');
  });

  it('words every state a gift can be in, and keeps its limits', () => {
    expect(GIFT_STATUS_WORDS).toEqual({
      PENDING: 'Payment on its way',
      READY: 'Ready to give',
      REDEEMED: 'Redeemed',
      REFUNDED: 'Refunded',
    });
    expect(Object.isFrozen(GIFT_STATUS_WORDS)).toBe(true);
    expect(GIFT_PENDING_NOTE).toBe('Bank payments take a few days to clear, then its code comes by email.');
    expect([GIFT_TO_NAME_MAX, GIFT_MESSAGE_MAX]).toEqual([60, 300]);
  });

  // 2 Jan 2027, the browser test run's finding 54: the question before a gift ends a free trial
  it('asks before a gift ends a free trial, saying plainly when the gift is the lower plan', () => {
    const lower = giftTrialQuestion({ trial: { plan: 'PREMIUM', planName: 'First Class' }, gift: { plan: 'REGULAR', planName: 'Business', months: 12 } });
    expect(lower).toEqual({
      header: 'End your free trial?',
      message: 'Using this gift ends your First Class free trial now, so you won’t be charged for it. You’ll have Business for 12 months instead of First Class.',
      confirmLabel: 'Use the gift',
      cancelLabel: 'Keep my trial',
    });
    const higher = giftTrialQuestion({ trial: { plan: 'REGULAR' }, gift: { plan: 'PREMIUM', planName: 'First Class', months: 12 } });
    expect(higher.message).toBe('Using this gift ends your Business free trial now, so you won’t be charged for it. You’ll have First Class for 12 months.');
    const same = giftTrialQuestion({ trial: { plan: 'PREMIUM', planName: 'First Class' }, gift: { plan: 'PREMIUM', planName: 'First Class', months: 12 } });
    expect(same.message).not.toContain('instead');
  });
});
