import { describe, expect, it } from 'vitest';
import {
  INVITE_OFFER_DAYS,
  INVITE_OFFER_MONTHS,
  INVITE_OFFER_PERCENT_OFF,
  inviteOfferText,
  invitePageOfferText,
  offerCovers,
  offerMonthlyPrice,
  yearlyInviteSaving,
} from '@/utils/plans/inviteOffer';
import * as server from '../../../../../server/src/utils/inviteOffer.js';

describe('the invite offer’s numbers', () => {
  it('are the server’s', () => {
    expect(INVITE_OFFER_DAYS).toBe(server.INVITE_OFFER_DAYS);
    expect(INVITE_OFFER_MONTHS).toBe(server.INVITE_OFFER_MONTHS);
    expect(INVITE_OFFER_PERCENT_OFF).toBe(server.INVITE_OFFER_PERCENT_OFF);
    for (const plan of ['REGULAR', 'PREMIUM']) {
      for (const currency of ['GBP', 'USD', 'EUR', 'CAD', 'AUD', undefined]) {
        expect(yearlyInviteSaving(plan, currency)).toBe(server.yearlyInviteSaving(plan, currency));
      }
    }
  });

  it('save three half-price months, in pence', () => {
    expect(yearlyInviteSaving('REGULAR', 'GBP')).toBe(899);
    expect(yearlyInviteSaving('PREMIUM', 'GBP')).toBe(1199);
    expect(yearlyInviteSaving('REGULAR', 'USD')).toBe(1199);
    expect(offerMonthlyPrice('REGULAR', 599)).toBe(299);
    expect(offerMonthlyPrice('PREMIUM', 799)).toBe(399);
    // No price given: the default currency's ($7.99 half off)
    expect(offerMonthlyPrice('REGULAR')).toBe(399);
  });
});

describe('offerCovers', () => {
  it('covers the offer’s own plan and a lower paid one, never Economy', () => {
    const premium = { plan: 'PREMIUM' };
    expect(offerCovers(premium, 'PREMIUM')).toBe(true);
    expect(offerCovers(premium, 'REGULAR')).toBe(true);
    expect(offerCovers(premium, 'FREE')).toBe(false);
    expect(offerCovers({ plan: 'REGULAR' }, 'PREMIUM')).toBe(false);
    expect(offerCovers(null, 'REGULAR')).toBe(false);
  });
});

describe('the offer’s words', () => {
  it('tells the account page what the offer gives and until when', () => {
    expect(inviteOfferText({ plan: 'PREMIUM', endsAt: '2026-11-29T10:00:00Z' }, 'GBP')).toBe(
      'A welcome offer from your invite: First Class or Business at half price for your first 3 months, or £11.99 off a year of First Class. Choose it by 29 Nov 2026.',
    );
    expect(inviteOfferText({ plan: 'REGULAR', endsAt: '2026-11-29' }, 'GBP')).toBe(
      'A welcome offer from your invite: Business at half price for your first 3 months, or £8.99 off a year of Business. Choose it by 29 Nov 2026.',
    );
  });

  it('tells the invite page before signing up', () => {
    expect(invitePageOfferText({ plan: 'REGULAR', planName: 'Business' }, 'GBP')).toBe(
      'Join within 7 days and get Business at half price for your first 3 months (or £8.99 off your first year).',
    );
    expect(invitePageOfferText({ plan: 'REGULAR', planName: 'Business' }, 'AUD')).toContain('(or A$17.99 off your first year)');
  });
});
