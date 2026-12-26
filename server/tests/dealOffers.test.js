// Special offers for free members (HISTORY.md job 22; utils/dealOffers.js): the prices, the window,
// when they may go, the coupon and the email's words.
import { describe, expect, it } from 'vitest';
import {
  DEAL_DAYS,
  DEAL_EVERY_DAYS,
  DEAL_FIRST_AFTER_DAYS,
  DEAL_PERCENT_OFF,
  dealCoupon,
  dealEmailWords,
  dealEndsAt,
  dealGapStart,
  dealPricePence,
  dealPricesView,
  dealSignedUpBefore,
  dealView,
  dealsMayGo,
  isRunningDeal,
} from '../src/utils/dealOffers.js';
import { CURRENCIES, foundingPricesView } from '../src/utils/constants/plans.js';

const NOW = new Date('2027-03-10T12:00:00Z');
const DAY = 24 * 60 * 60 * 1000;

describe('the offer', () => {
  it('is 25% off for 7 days, one every 90, never in the first 30', () => {
    expect([DEAL_PERCENT_OFF, DEAL_DAYS, DEAL_EVERY_DAYS, DEAL_FIRST_AFTER_DAYS]).toEqual([25, 7, 90, 30]);
    // Sent at noon on Wednesday the 10th: the 10th to the 16th, all of the 16th
    expect(dealEndsAt(NOW)).toEqual(new Date('2027-03-17T00:00:00Z'));
    expect(dealEndsAt(new Date('2027-03-10T23:59:00Z'))).toEqual(new Date('2027-03-17T00:00:00Z'));
    expect(NOW.getTime() - dealGapStart(NOW).getTime()).toBe(90 * DAY);
    expect(NOW.getTime() - dealSignedUpBefore(NOW).getTime()).toBe(30 * DAY);
  });

  it('prices each paid plan at the founding price to the penny, as Stripe rounds 25% off', () => {
    // Every price ends in 99, so Stripe's rounded 25% off lands on the founding price in each
    // currency (docs/API.md "Prices in your currency")
    for (const currency of CURRENCIES) expect(dealPricesView(25, currency), currency).toEqual(foundingPricesView(currency));
    expect(dealPricesView()).toEqual(foundingPricesView());
    expect(dealPricePence('REGULAR', 'MONTH', 25, 'GBP')).toBe(449);
    expect(dealPricePence('PREMIUM', 'YEAR', 25, 'GBP')).toBe(4799);
    expect(dealPricePence('REGULAR', 'MONTH', 50, 'GBP')).toBe(299);
    expect(dealPricePence('REGULAR', 'MONTH')).toBe(599);
    expect(dealPricePence('FREE', 'MONTH')).toBe(0);
  });

  it('goes only once every founding place is taken', () => {
    expect(dealsMayGo(0)).toBe(true);
    expect(dealsMayGo(1)).toBe(false);
    expect(dealsMayGo(250)).toBe(false);
    expect(dealsMayGo(null)).toBe(false);
  });

  it('runs until it ends or is taken', () => {
    const offer = { id: 'd1', percentOff: 25, endsAt: new Date(NOW.getTime() + DAY), takenAt: null };
    expect(isRunningDeal(offer, NOW)).toBe(true);
    expect(isRunningDeal({ ...offer, endsAt: NOW }, NOW)).toBe(false);
    expect(isRunningDeal({ ...offer, takenAt: NOW }, NOW)).toBe(false);
    expect(isRunningDeal(null, NOW)).toBe(false);
    expect(dealView(offer, NOW)).toEqual({ id: 'd1', percentOff: 25, endsAt: offer.endsAt.toISOString(), currency: 'USD', prices: foundingPricesView() });
    expect(dealView(offer, NOW, 'gbp')).toMatchObject({ currency: 'GBP', prices: foundingPricesView('GBP') });
    expect(dealView({ ...offer, takenAt: NOW }, NOW)).toBeNull();
  });

  it('is a Stripe coupon off for as long as the subscription lives', () => {
    expect(dealCoupon()).toEqual({
      id: 'special-offer-25-forever',
      create: { percent_off: 25, duration: 'forever', name: 'Special offer: 25% off for as long as you keep it' },
    });
  });
});

describe('the email', () => {
  it('says the offer, each plan’s prices with the usual ones, and the last day', () => {
    // Sent on Wednesday 10 March: its last day is Tuesday the 16th
    const words = dealEmailWords({ endsAt: dealEndsAt(NOW), currency: 'GBP' });
    expect(words.subject).toBe('25% off Business or First Class, for as long as you keep it');
    expect(words.headline).toBe('25% off, for as long as you keep it');
    expect(words.endsText).toBe('The offer ends on Tuesday 16 March.');
    expect(words.plans).toEqual([
      { name: 'Business', month: '£4.49', year: '£35.99', usualMonth: '£5.99', usualYear: '£47.99' },
      { name: 'First Class', month: '£5.99', year: '£47.99', usualMonth: '£7.99', usualYear: '£63.99' },
    ]);
    expect(words.preheader).toContain('until Tuesday 16 March');
  });

  it('names the prices in the account’s currency, US dollars when it has none', () => {
    expect(dealEmailWords({ endsAt: dealEndsAt(NOW), currency: 'EUR' }).plans[0]).toEqual({
      name: 'Business',
      month: '€5.24',
      year: '€41.24',
      usualMonth: '€6.99',
      usualYear: '€54.99',
    });
    expect(dealEmailWords({ endsAt: dealEndsAt(NOW) }).plans[1]).toMatchObject({ month: '$7.49', usualMonth: '$9.99' });
  });

  it('names the day before an offer ending at midnight', () => {
    expect(dealEmailWords({ endsAt: new Date('2027-03-18T00:00:00Z') }).endsText).toBe('The offer ends on Wednesday 17 March.');
  });
});
