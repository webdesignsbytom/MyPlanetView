// The print shop's catalogue (docs/API.md "The print shop"): each variant's price for the
// product pages and the print file the browser makes, read from Printful once every six hours
// per instance (two calls a product, ten in all) and shared by every request; until then, or
// when Printful can't be asked, the product list's own (utils/constants/shopProducts.js).
// What a buyer pays never comes from here: the quote asks Printful about their own order.
import { SHOP_PRODUCTS } from '../../utils/constants/shopProducts.js';
import { displayPricePence } from '../../utils/shop.js';
import { itemPriceIn } from '../../utils/shopCurrency.js';
import { currencyOf } from '../../utils/constants/plans.js';
import { shopRate } from './exchangeRates.js';
import { getPrintFiles, getVariantCosts } from './printfulApi.js';
import { printfulConfig, printfulEnabled, shopOpen } from './printfulConfig.js';
import { HOUR_MS, MINUTE_MS } from '../../utils/time.js';

const FRESH_MS = 6 * HOUR_MS;
// A read that failed is tried again sooner
const RETRY_MS = 10 * MINUTE_MS;

let kept = null;
let inFlight = null;

async function readFromPrintful() {
  const { currency } = printfulConfig();
  const costs = new Map();
  const files = new Map();
  let complete = true;
  for (const product of SHOP_PRODUCTS) {
    const [productCosts, productFiles] = await Promise.allSettled([
      getVariantCosts(product.printfulProductId, currency),
      getPrintFiles(product.printfulProductId),
    ]);
    if (productCosts.status === 'fulfilled') for (const [id, pence] of productCosts.value) costs.set(id, pence);
    else complete = false;
    if (productFiles.status === 'fulfilled') for (const [id, file] of productFiles.value) files.set(id, file);
    else complete = false;
    if (productCosts.status === 'rejected') console.error('[shop] Printful prices failed for', product.key, productCosts.reason?.message);
    if (productFiles.status === 'rejected') console.error('[shop] Printful print files failed for', product.key, productFiles.reason?.message);
  }
  return { costs, files, complete };
}

/** -> `{ costs: Map, files: Map, live }`: Printful's where it answered, else empty maps */
async function catalogueData() {
  if (!printfulEnabled()) return { costs: new Map(), files: new Map(), live: false };
  if (kept && Date.now() < kept.until) return kept.data;
  if (inFlight) return inFlight;
  inFlight = (async () => {
    try {
      const read = await readFromPrintful();
      const live = read.costs.size > 0;
      // A read Printful mostly refused never replaces a good one
      if (!live && kept) {
        kept = { ...kept, until: Date.now() + RETRY_MS };
        return kept.data;
      }
      const data = { costs: read.costs, files: read.files, live };
      kept = { data, until: Date.now() + (read.complete ? FRESH_MS : RETRY_MS) };
      return data;
    } finally {
      inFlight = null;
    }
  })();
  return inFlight;
}

/**
 * The products as the shop's pages show them: each variant's price for one (a UK buyer's,
 * before postage) in `currency` (19 Dec 2026, HISTORY.md job 5: its price in pounds at the day's
 * rate, utils/shopCurrency.js), its print file, whether it can be had, and whether the prices are Printful's
 * own today. Once Printful has answered, a variant it gave no price for isn't offered
 * (`available: false`, no price): Printful no longer makes it, or not for this store (its oak
 * frames at A2 and A1, 11 Dec 2026).
 * -> `{ products: [{ key, variants: [{ id, pricePence, printFile, available }] }], currency, live, open }`
 */
export async function shopCatalogue({ currency = 'GBP' } = {}) {
  const code = currencyOf(currency) ?? 'GBP';
  const [{ costs, files, live }, rate] = await Promise.all([catalogueData(), shopRate(code)]);
  return {
    products: SHOP_PRODUCTS.map((product) => ({
      key: product.key,
      variants: product.variants.map((variant) => {
        const available = !live || costs.has(variant.id);
        return {
          id: variant.id,
          pricePence: available ? itemPriceIn(displayPricePence(costs.get(variant.id) ?? variant.fallbackCostPence), rate) : null,
          printFile: files.get(variant.id) ?? { ...variant.printFile, dpi: 300 },
          available,
        };
      }),
    })),
    currency: code.toLowerCase(),
    live,
    open: shopOpen(),
  };
}

/** Tests only: forget what was read */
export function forgetShopCatalogue() {
  kept = null;
  inFlight = null;
}
