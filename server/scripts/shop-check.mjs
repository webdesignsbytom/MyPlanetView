// The print shop's check against the real Printful (docs/API.md "The print shop"): for each of
// our products, Printful's cost of each variant in the store's currency, our price from it,
// and its print file size next to the product list's own; then a quote for a poster posted to
// a UK address, priced as a buyer would be. Reads only; makes no order. The user runs it:
//   npm run shop:check
// It needs PRINTFUL_API_KEY, PRINTFUL_STORE_ID and SHOP_BASE_CURRENCY in the env file.
// Env
import 'dotenv/config';
import { SHOP_PRODUCTS } from '../src/utils/constants/shopProducts.js';
import { displayPricePence, quoteFromCosts } from '../src/utils/shop.js';
import { printfulConfig } from '../src/services/shop/printfulConfig.js';
import { estimateOrderCosts, getPrintFiles, getVariantCosts } from '../src/services/shop/printfulApi.js';

const pounds = (pence) => (pence == null ? '—' : `£${(pence / 100).toFixed(2)}`);
// Any public JPEG: Printful refuses a file address that doesn't end in an image's name (11 Dec
// 2026: "file URL is not a valid URL"). The Eiffel Tower, from Wikimedia Commons; never ordered.
const SAMPLE_PICTURE = 'https://upload.wikimedia.org/wikipedia/commons/a/a8/Tour_Eiffel_Wikimedia_Commons.jpg';

try {
  const { currency } = printfulConfig();
  console.log(`Store currency: ${currency.toUpperCase()}\n`);
  for (const product of SHOP_PRODUCTS) {
    const [costs, files] = await Promise.all([getVariantCosts(product.printfulProductId, currency), getPrintFiles(product.printfulProductId)]);
    console.log(`${product.name} (Printful product ${product.printfulProductId})`);
    for (const variant of product.variants) {
      const cost = costs.get(variant.id);
      const file = files.get(variant.id);
      const ours = `${variant.printFile.width}×${variant.printFile.height}`;
      const theirs = file ? `${file.width}×${file.height} at ${file.dpi} dpi` : 'none given';
      const label = [variant.size, variant.frame].filter(Boolean).join(', ');
      const offered = cost ? `shown ${pounds(displayPricePence(cost))}` : 'not offered (no price from Printful)';
      console.log(`  ${variant.id} ${label}: cost ${pounds(cost)}, ${offered}; print file ${theirs} (ours ${ours})`);
    }
    console.log('');
  }

  const poster = SHOP_PRODUCTS[0].variants[1];
  const costs = await estimateOrderCosts({
    recipient: { name: 'Test', address1: '10 Downing Street', city: 'London', country_code: 'GB', zip: 'SW1A 2AA' },
    items: [{ variant_id: poster.id, quantity: 1, files: [{ type: 'default', url: SAMPLE_PICTURE }] }],
  });
  console.log('Printful’s quote for one poster', poster.size, 'to London:', costs);
  const quote = quoteFromCosts(costs, 1);
  console.log(quote.ok ? `The buyer pays ${pounds(quote.value.unitPence)} + ${pounds(quote.value.postagePence)} postage = ${pounds(quote.value.totalPence)}` : `No price: ${quote.error}`);
} catch (err) {
  console.error('The check failed:', err.message);
  process.exitCode = 1;
}
