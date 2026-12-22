// The home page's plans tickets (components/home/HomePlans.jsx): what each plan gives and its
// price, from the plans' own limits and prices, so a change there changes the words. Pure.
import { PLANS, formatPrice, planPrice } from '@/utils/constants/plans';
import { perMonthPrice } from '@/utils/plans/billing';
import { foundingPrice } from '@/utils/plans/foundingPlaces';

// The plans, cheapest first
export const HOME_PLAN_IDS = Object.freeze(['FREE', 'REGULAR', 'PREMIUM']);

const count = (n) => n.toLocaleString('en-GB');

/** What a plan gives, three short lines. */
export function planPoints(planId) {
  const { limits } = PLANS[planId];
  if (planId === 'FREE') {
    return [`${limits.photosPerCountry} photos of each country`, 'Every map style, the passport and postcards', 'Share with the people you choose'];
  }
  if (planId === 'REGULAR') {
    return [`${count(limits.photosPerCountry)} photos of each country, at full quality`, 'Your original photos kept', 'No ads for you'];
  }
  return [`${count(limits.photosPerCountry)} photos of each country, at full quality`, `Videos, ${limits.videosPerCountry} of each country`, 'No ads, and the finest passport'];
}

/**
 * A plan's price in `currency`: Economy free, a paid plan's yearly price as its month (the Pricing
 * page's way, utils/plans/billing.js perMonthPrice) with the monthly price under it. With the
 * founding members' offer while places are left (`founding`, GET /billing/founding's), a paid
 * plan's founding prices, and its usual month (`usual`, struck through beside it, as the Pricing
 * page's tickets have it; 21 Dec 2026, the user's wish: the founders' banner over the home page's
 * plans). -> `{ main, note, usual }`, `usual` null without the offer
 */
export function planPriceWords(planId, currency, founding = null) {
  if (planId === 'FREE') return { main: 'Free for good', note: 'No card needed', usual: null };
  const usualYear = planPrice(planId, 'YEAR', currency);
  const priceOf = (interval) => (founding ? foundingPrice(founding, planId, interval, currency) : planPrice(planId, interval, currency));
  return {
    main: `${perMonthPrice(priceOf('YEAR'), currency)} a month, paid yearly`,
    note: `or ${formatPrice(priceOf('MONTH'), currency)} paid monthly`,
    usual: founding ? perMonthPrice(usualYear, currency) : null,
  };
}
