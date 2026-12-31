// @vitest-environment node
// The print shop's copies of the server's rules (docs/API.md "The print shop"): the products,
// the addresses, the limits and the order's name are the server's. Change both together.
import { describe, expect, it } from 'vitest';
import * as serverProducts from '../../../../../server/src/utils/constants/shopProducts.js';
import * as serverAddresses from '../../../../../server/src/utils/shopAddresses.js';
import * as server from '../../../../../server/src/utils/shop.js';
import * as serverCurrency from '../../../../../server/src/utils/shopCurrency.js';
import * as clientProducts from '@/utils/shop/shopProducts';
import * as clientAddresses from '@/utils/shop/shopAddresses';
import { GIFT_NOTE_MAX, PRINT_FILE_MAX_BYTES, PRINT_FILE_TYPES, SHOP_CLAIMS_DAYS, SHOP_QUANTITY_MAX, shopReference } from '@/utils/shop/shopRules';
import { itemName } from '@/utils/shop/shopWords';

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
