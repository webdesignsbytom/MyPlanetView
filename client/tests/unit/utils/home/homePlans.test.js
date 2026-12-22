// @vitest-environment node
import { describe, expect, it } from 'vitest';
import { HOME_PLAN_IDS, planPoints, planPriceWords } from '@/utils/home/homePlans';
import { FARE_CLASSES } from '@/utils/plans/fareClasses';
import { FARE_CLASSES as PRICING_FARE_CLASSES } from '@/utils/data/pricingData';
import { PLANS } from '@/utils/constants/plans';

// The home page's plans tickets (21 Dec 2026): their words from the plans' own limits and prices
describe('the home page’s plans', () => {
  it('prints each plan’s fare class as the Pricing page’s tickets do, cheapest first', () => {
    expect(PRICING_FARE_CLASSES).toBe(FARE_CLASSES);
    expect(FARE_CLASSES).toEqual({ FREE: 'Y', REGULAR: 'J', PREMIUM: 'F' });
    expect(HOME_PLAN_IDS).toEqual(['FREE', 'REGULAR', 'PREMIUM']);
  });

  it('says what each plan gives from its limits', () => {
    expect(planPoints('FREE')[0]).toBe(`${PLANS.FREE.limits.photosPerCountry} photos of each country`);
    expect(planPoints('REGULAR')[0]).toBe('200 photos of each country, at full quality');
    expect(planPoints('PREMIUM')[0]).toBe('1,000 photos of each country, at full quality');
    expect(planPoints('PREMIUM')[1]).toBe(`Videos, ${PLANS.PREMIUM.limits.videosPerCountry} of each country`);
    for (const planId of HOME_PLAN_IDS) expect(planPoints(planId)).toHaveLength(3);
  });

  it('gives Economy free and a paid plan’s yearly price as its month, in the currency given', () => {
    expect(planPriceWords('FREE', 'gbp')).toEqual({ main: 'Free for good', note: 'No card needed', usual: null });
    expect(planPriceWords('REGULAR', 'gbp')).toEqual({ main: '£4.00 a month, paid yearly', note: 'or £5.99 paid monthly', usual: null });
    expect(planPriceWords('PREMIUM', 'gbp')).toEqual({ main: '£5.34 a month, paid yearly', note: 'or £7.99 paid monthly', usual: null });
    expect(planPriceWords('REGULAR', 'usd').main).toMatch(/^\$\d+\.\d\d a month, paid yearly$/);
  });

  // The founding members' offer (21 Dec 2026): its prices, the usual month to strike through
  it('gives a paid plan’s founding prices with the usual one, never Economy’s', () => {
    const founding = { places: 250, left: 113 };
    expect(planPriceWords('REGULAR', 'gbp', founding)).toEqual({ main: '£3.00 a month, paid yearly', note: 'or £4.49 paid monthly', usual: '£4.00' });
    expect(planPriceWords('PREMIUM', 'gbp', founding)).toEqual({ main: '£4.00 a month, paid yearly', note: 'or £5.99 paid monthly', usual: '£5.34' });
    expect(planPriceWords('FREE', 'gbp', founding).usual).toBeNull();
  });
});
