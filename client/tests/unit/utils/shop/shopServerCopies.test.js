// @vitest-environment node
// The print shop's copies of the server's rules (docs/API.md "The print shop"): the products,
// the addresses, the limits and the order's name are the server's, and mock mode's prices are
// worked out as the server works them out. Change both together.
import { describe, expect, it } from 'vitest';
import * as serverProducts from '../../../../../server/src/utils/constants/shopProducts.js';
import * as serverAddresses from '../../../../../server/src/utils/shopAddresses.js';
import * as server from '../../../../../server/src/utils/shop.js';
import * as serverCurrency from '../../../../../server/src/utils/shopCurrency.js';
import * as clientProducts from '@/utils/shop/shopProducts';
import * as clientAddresses from '@/utils/shop/shopAddresses';
import { GIFT_NOTE_MAX, PRINT_FILE_MAX_BYTES, PRINT_FILE_TYPES, SHOP_CLAIMS_DAYS, SHOP_QUANTITY_MAX, shopReference } from '@/utils/shop/shopRules';
import { itemName } from '@/utils/shop/shopWords';
import * as mock from '@/dev/mock/shop';

describe('the client’s copies', () => {
  it('has the server’s products, every field', () => {
    expect(Object.keys(clientProducts).sort()).toEqual(Object.keys(serverProducts).sort());
    expect(JSON.parse(JSON.stringify(clientProducts.SHOP_PRODUCTS))).toEqual(JSON.parse(JSON.stringify(serverProducts.SHOP_PRODUCTS)));
    expect(clientProducts.SHOP_VARIANT_IDS).toEqual(serverProducts.SHOP_VARIANT_IDS);
    expect(clientProducts.SHOP_FRAMES).toEqual(serverProducts.SHOP_FRAMES);
    expect(clientProducts.MUG_LAYOUTS).toEqual(serverProducts.MUG_LAYOUTS);
  });

  it('has the server’s addresses: states, places it never posts to and limits', () => {
    expect(Object.keys(clientAddresses).sort()).toEqual(Object.keys(serverAddresses).sort());
    expect(clientAddresses.SHOP_STATES).toEqual(serverAddresses.SHOP_STATES);
    expect(clientAddresses.NOT_POSTAL_CODES).toEqual(serverAddresses.NOT_POSTAL_CODES);
    expect(clientAddresses.SHOP_ADDRESS_LIMITS).toEqual(serverAddresses.SHOP_ADDRESS_LIMITS);
    for (const code of ['GB', 'US', 'AQ', 'XE', 'IC', 'gb', '']) expect(clientAddresses.isPostalCountry(code)).toBe(serverAddresses.isPostalCountry(code));
  });

  it('has the server’s limits', () => {
    expect(SHOP_QUANTITY_MAX).toBe(server.SHOP_QUANTITY_MAX);
    expect(PRINT_FILE_TYPES).toEqual(server.PRINT_FILE_TYPES);
    expect(PRINT_FILE_MAX_BYTES).toBe(server.PRINT_FILE_MAX_BYTES);
    expect(SHOP_CLAIMS_DAYS).toBe(server.SHOP_CLAIMS_DAYS);
    expect(GIFT_NOTE_MAX).toBe(serverAddresses.SHOP_ADDRESS_LIMITS.giftNote);
  });

  it('names every order as the server does', () => {
    for (const product of serverProducts.SHOP_PRODUCTS) {
      for (const variant of product.variants) {
        for (const layout of [null, ...(product.layouts ?? [])]) {
          const order = { productKey: product.key, variantId: variant.id, layout };
          expect(itemName(order)).toBe(server.orderItemName(order));
        }
      }
    }
    expect(itemName({ productKey: 'nothing', variantId: 1 })).toBe(server.orderItemName({ productKey: 'nothing', variantId: 1 }));
    const id = '0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d';
    expect(shopReference(id)).toBe(server.shopReference(id));
  });
});

describe('mock mode’s prices', () => {
  it('has the server’s shares', () => {
    expect(mock.SHOP_PROFIT_SHARE).toBe(server.SHOP_PROFIT_SHARE);
    expect(mock.STRIPE_FEE).toEqual(server.STRIPE_FEE);
    expect(mock.DISPLAY_VAT_SHARE).toBe(server.DISPLAY_VAT_SHARE);
  });

  it('prices items and postage as the server does', () => {
    for (let pence = 0; pence <= 20000; pence += 37) {
      expect(mock.tidyPrice(pence)).toBe(server.tidyPrice(pence));
      expect(mock.itemPricePence(pence)).toBe(server.itemPricePence(pence));
      expect(mock.postagePence(pence)).toBe(server.postagePence(pence));
      expect(mock.displayPricePence(pence)).toBe(server.displayPricePence(pence));
    }
  });

  it('quotes an order as the server quotes Printful’s costs', () => {
    const asPounds = (pence) => (pence / 100).toFixed(2);
    for (const variant of serverProducts.SHOP_PRODUCTS.flatMap((product) => product.variants)) {
      for (const [quantity, country] of [[1, 'GB'], [3, 'US'], [50, 'FR']]) {
        const costs = mock.mockPrinterCosts(variant, quantity, country);
        const printful = {
          currency: 'GBP',
          subtotal: asPounds(costs.items),
          shipping: asPounds(costs.shipping),
          vat: asPounds(costs.taxes),
          total: asPounds(costs.items + costs.shipping + costs.taxes),
        };
        const quote = server.quoteFromCosts(printful, quantity);
        expect(quote.ok).toBe(true);
        expect(mock.quoteFromCosts(costs, quantity)).toEqual(quote.value);
      }
    }
  });

  it('leaves the shop at least 35% of a paid order’s items', () => {
    for (const variant of serverProducts.SHOP_PRODUCTS.flatMap((product) => product.variants)) {
      const costs = mock.mockPrinterCosts(variant, 1, 'GB');
      const quote = mock.quoteFromCosts(costs, 1);
      const profit = server.shopProfitPence(quote);
      expect(profit).toBeGreaterThanOrEqual(Math.floor(quote.itemsPence * 0.35) - 1);
    }
  });

  // HISTORY.md job 5: the prices in other currencies
  it('converts prices into other currencies as the server does, at its fixed rates', () => {
    expect(mock.SHOP_FX_CUSHION).toBe(serverCurrency.SHOP_FX_CUSHION);
    expect(mock.FALLBACK_RATES).toEqual(serverCurrency.FALLBACK_RATES);
    const quote = { unitPence: 1299, itemsPence: 2598, postagePence: 499, totalPence: 3097, costPence: 1800 };
    for (const [code, rate] of Object.entries(serverCurrency.FALLBACK_RATES)) {
      for (const pence of [0, 499, 999, 1299, 5999]) {
        expect(mock.itemPriceIn(pence, rate)).toBe(serverCurrency.itemPriceIn(pence, rate));
        expect(mock.postageIn(pence, rate)).toBe(serverCurrency.postageIn(pence, rate));
      }
      expect(mock.quoteIn(quote, code, rate)).toEqual(serverCurrency.quoteIn(quote, code, rate));
      expect(mock.rateOf(code)).toBe(rate);
    }
  });

  it('sells every product at its product list’s price in its catalogue', () => {
    const catalogue = mock.mockCatalogue();
    expect(catalogue.products.map((product) => product.key)).toEqual(serverProducts.SHOP_PRODUCT_KEYS);
    for (const product of catalogue.products) {
      for (const variant of product.variants) {
        const own = serverProducts.shopVariantFor(serverProducts.shopProductFor(product.key), variant.id);
        expect(variant.pricePence).toBe(server.displayPricePence(own.fallbackCostPence));
        expect(variant.printFile).toEqual({ ...own.printFile, dpi: 300 });
      }
    }
  });
});
