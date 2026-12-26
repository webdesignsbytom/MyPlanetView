// Mock mode only: the print shop's prices, as the server's src/utils/shop.js (a test compares
// them): an item leaves 35% of its price once the printer's cost and Stripe's fee are paid,
// rounded up to .99; postage is the printer's rate with Stripe's share on it. The mock's own
// stand-in for Printful's quote (`mockPrinterCosts`) is made up: an item's cost the product
// list's US$ price × 0.8, postage £4.50 and £1 for each more, VAT 20% in the UK and the EU.
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { currencyOf } from '@/utils/constants/plans';

export const SHOP_PROFIT_SHARE = 0.35;
export const STRIPE_FEE = Object.freeze({ share: 0.0325, fixedPence: 20 });
export const DISPLAY_VAT_SHARE = 0.2;

export const tidyPrice = (pence) => Math.ceil((pence + 1) / 100) * 100 - 1;
export const itemPricePence = (costPence) =>
  tidyPrice(Math.ceil((costPence + STRIPE_FEE.fixedPence) / (1 - SHOP_PROFIT_SHARE - STRIPE_FEE.share)));
export const postagePence = (shippingPence) => (shippingPence > 0 ? Math.ceil(shippingPence / (1 - STRIPE_FEE.share)) : 0);
export const displayPricePence = (costPence) => itemPricePence(Math.ceil(costPence * (1 + DISPLAY_VAT_SHARE)));

/** The buyer's prices from the printer's costs in pence (the server's quoteFromCosts) */
export function quoteFromCosts({ items, shipping, taxes }, quantity) {
  const taxOnItems = items + shipping > 0 ? Math.round((taxes * items) / (items + shipping)) : taxes;
  const unitPence = itemPricePence(Math.ceil((items + taxOnItems) / quantity));
  const postage = postagePence(shipping + taxes - taxOnItems);
  return { unitPence, itemsPence: unitPence * quantity, postagePence: postage, totalPence: unitPence * quantity + postage, costPence: items + shipping + taxes };
}

const VAT_PLACES = new Set(['GB', 'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR', 'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK', 'SI', 'ES', 'SE']);

/** The made-up printer's costs for an order: `{ items, shipping, taxes }` in pence */
export function mockPrinterCosts(variant, quantity, countryCode) {
  const items = variant.fallbackCostPence * quantity;
  const shipping = 450 + 100 * (quantity - 1);
  const taxes = VAT_PLACES.has(countryCode) ? Math.round((items + shipping) * 0.2) : 0;
  return { items, shipping, taxes };
}

// The prices in other currencies, as the server's utils/shopCurrency.js (HISTORY.md job 5): the
// pounds' price at the day's rate with Stripe's conversion fee cushioned. Mock mode never asks the
// ECB: it uses the server's fixed rates.
export const SHOP_FX_CUSHION = 0.02;
export const FALLBACK_RATES = Object.freeze({ GBP: 1, USD: 1.3, EUR: 1.2, CAD: 1.8, AUD: 2 });
export const itemPriceIn = (pence, rate) => (rate === 1 ? pence : tidyPrice(Math.ceil(pence * rate * (1 + SHOP_FX_CUSHION))));
export const postageIn = (pence, rate) => (rate === 1 || !(pence > 0) ? pence : Math.ceil(pence * rate * (1 + SHOP_FX_CUSHION)));
export const rateOf = (currency) => FALLBACK_RATES[currencyOf(currency) ?? 'GBP'];

/** A quote in pounds in `currency` (the server's quoteIn) */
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

/** The catalogue as the server answers it with no Printful: the product list's own, in `currency` */
export const mockCatalogue = (currency = 'GBP') => ({
  products: SHOP_PRODUCTS.map((product) => ({
    key: product.key,
    variants: product.variants.map((variant) => ({
      id: variant.id,
      pricePence: itemPriceIn(displayPricePence(variant.fallbackCostPence), rateOf(currency)),
      printFile: { ...variant.printFile, dpi: 300 },
      available: true,
    })),
  })),
  currency: (currencyOf(currency) ?? 'GBP').toLowerCase(),
  live: false,
  open: true,
});
