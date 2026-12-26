// The print shop's prices in the buyer's currency (docs/history/HISTORY.md job 5, its second part; 19 Dec
// 2026, the user's wish: "The print shop's prices in each visitor's currency"; docs/API.md "The
// print shop"). Printful charges us in pounds (the store's currency, SHOP_CURRENCY), so a price
// in another of our currencies is its price in pounds (utils/shop.js, 35% left after Printful
// and Stripe) at the day's rate, with a cushion for Stripe's 2% conversion fee, so the 35% stays
// 35%: an item's rounded up to .99, postage up to the cent. Pure: the day's rates are
// services/shop/exchangeRates.js's. The mock's copy is client/src/utils/shop/shopCurrency.js
// (compared by a test).
import { CURRENCIES, currencyOf } from './constants/plans.js';
import { tidyPrice } from './shop.js';

/** Stripe's fee for converting a payment into pounds, covered by every converted price. */
export const SHOP_FX_CUSHION = 0.02;

/**
 * Each currency a pound buys, for when the day's rates can't be had: a little above the market
 * (December 2026), so a price is never short.
 */
export const FALLBACK_RATES = Object.freeze({ GBP: 1, USD: 1.3, EUR: 1.2, CAD: 1.8, AUD: 2 });

/**
 * The European Central Bank's daily reference rates (eurofxref-daily.xml: so many of each
 * currency a euro buys) as so many of each of ours a pound buys: `{ GBP: 1, USD, EUR, CAD, AUD }`,
 * or null when any is missing or isn't a sensible number.
 */
export function ratesFromEcb(xml) {
  if (typeof xml !== 'string') return null;
  const perEuro = { EUR: 1 };
  for (const [, code, rate] of xml.matchAll(/currency=['"]([A-Z]{3})['"]\s+rate=['"]([\d.]+)['"]/g)) perEuro[code] = Number(rate);
  const pound = perEuro.GBP;
  if (!(pound > 0)) return null;
  const rates = {};
  for (const code of CURRENCIES) {
    const rate = perEuro[code] / pound;
    if (!Number.isFinite(rate) || rate <= 0 || rate > 100) return null;
    rates[code] = code === 'GBP' ? 1 : Math.round(rate * 1e6) / 1e6;
  }
  return rates;
}

/** The day's ECB file's date ("2026-12-18"), or null. */
export const ecbDate = (xml) => (typeof xml === 'string' ? (xml.match(/time=['"](\d{4}-\d{2}-\d{2})['"]/)?.[1] ?? null) : null);

/** An item's price in pounds as so much of a currency `rate` to the pound: cushioned, up to .99. */
export const itemPriceIn = (pence, rate) => (rate === 1 ? pence : tidyPrice(Math.ceil(pence * rate * (1 + SHOP_FX_CUSHION))));

/** Postage in pounds in a currency: cushioned, up to the cent; free stays free. */
export const postageIn = (pence, rate) => (rate === 1 || !(pence > 0) ? pence : Math.ceil(pence * rate * (1 + SHOP_FX_CUSHION)));

/**
 * A quote in pounds (utils/shop.js quoteFromCosts) in `currency` at `rate`: each item's price and
 * the postage converted, the totals added up again, and Printful's cost at the plain rate (so an
 * order's cost and profit are in its own currency). -> the quote with `currency` (lower case, as
 * Stripe writes it)
 */
export function quoteIn(quote, currency, rate) {
  const code = currencyOf(currency) ?? 'GBP';
  const quantity = quote.unitPence > 0 ? Math.round(quote.itemsPence / quote.unitPence) : 1;
  const unitPence = itemPriceIn(quote.unitPence, rate);
  const itemsPence = unitPence * quantity;
  const postagePence = postageIn(quote.postagePence, rate);
  return {
    unitPence,
    itemsPence,
    postagePence,
    totalPence: itemsPence + postagePence,
    costPence: rate === 1 ? quote.costPence : Math.ceil(quote.costPence * rate),
    currency: code.toLowerCase(),
  };
}
