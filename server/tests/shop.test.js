// The print shop (11 Dec 2026; docs/API.md "The print shop"): the products
// (src/utils/constants/shopProducts.js), the prices, the checks on an order and its address,
// and what Printful is sent and says back (src/utils/shop.js, src/utils/shopAddresses.js).
import { afterEach, describe, expect, it } from 'vitest';
import { MUG_LAYOUTS, SHOP_FRAMES, SHOP_PRODUCTS, SHOP_VARIANT_IDS, shopProductFor, shopVariantFor } from '../src/utils/constants/shopProducts.js';
import { NOT_POSTAL_CODES, SHOP_STATES, isPostalCountry, needsState } from '../src/utils/shopAddresses.js';
import {
  PRINT_FILE_MAX_BYTES,
  SHOP_PROFIT_SHARE,
  SHOP_QUANTITY_MAX,
  checkPrintFile,
  displayPricePence,
  giftNoteFrom,
  itemPricePence,
  orderItemName,
  parsePrintfulEvent,
  parseRecipient,
  parseShopOrderInput,
  postagePence,
  printerRefusedMessage,
  printfulEstimateBody,
  printfulOrderBody,
  quoteFromCosts,
  shopOrderAdminView,
  shopOrderView,
  shopProfitPence,
  shopReference,
  tidyPrice,
  toPence,
} from '../src/utils/shop.js';
import { shopTestOrders } from '../src/services/shop/printfulConfig.js';

const ORDER_ID = '0b6f2c1e-1a2b-4c3d-8e9f-0a1b2c3d4e5f';
const ADDRESS = { name: 'Gran Smith', address1: '1 High Street', city: 'York', countryCode: 'GB', zip: 'YO1 7HH' };
const order = (extra = {}) => ({ productKey: 'poster', variantId: 8948, quantity: 1, printFileKey: 'myplanetview/shop/u/print-abc.jpg', recipient: ADDRESS, ...extra });

describe('the products', () => {
  it('sells posters, framed posters, canvases, mugs and postcards, each variant once', () => {
    expect(SHOP_PRODUCTS.map((p) => p.key)).toEqual(['poster', 'framed-poster', 'canvas', 'mug', 'postcard']);
    expect(new Set(SHOP_VARIANT_IDS).size).toBe(SHOP_VARIANT_IDS.length);
  });

  it('gives each variant a size, a print file at 300 dpi and a stand-in cost', () => {
    for (const product of SHOP_PRODUCTS) {
      for (const variant of product.variants) {
        expect(variant.size).toBeTruthy();
        const width = (variant.widthCm / 2.54) * 300;
        const height = (variant.heightCm / 2.54) * 300;
        if (product.edge) {
          // A canvas's wrap, a postcard's trim: bigger all round, the same way round
          expect(variant.printFile.width - width, `${variant.id}`).toBeGreaterThan(30);
          expect(variant.printFile.height - height, `${variant.id}`).toBeGreaterThan(30);
          expect(variant.printFile.width >= variant.printFile.height).toBe(width >= height);
        } else {
          expect(Math.abs(variant.printFile.width - width)).toBeLessThan(1);
          expect(Math.abs(variant.printFile.height - height)).toBeLessThan(1);
        }
        expect(variant.fallbackCostPence).toBeGreaterThan(0);
      }
    }
  });

  it('wraps a canvas’s picture round its sides and gives a postcard a trim edge', () => {
    expect(shopProductFor('canvas').edge).toBe('wrap');
    expect(shopVariantFor(shopProductFor('canvas'), 19293).printFile).toEqual({ width: 3300, height: 3900 });
    expect(shopProductFor('postcard').edge).toBe('trim');
    expect(shopVariantFor(shopProductFor('postcard'), 11513).printFile).toEqual({ width: 1842, height: 1240 });
    expect(shopVariantFor(shopProductFor('mug'), 4830).printFile).toEqual({ width: 2700, height: 1140 });
  });

  it('offers every framed size in black, white and oak', () => {
    const framed = shopProductFor('framed-poster');
    const bySize = Object.groupBy(framed.variants, (v) => v.size);
    for (const variants of Object.values(bySize)) expect(variants.map((v) => v.frame).sort()).toEqual([...SHOP_FRAMES].sort());
  });

  it('lets a mug have its picture round it or on both sides, and never turns it', () => {
    const mug = shopProductFor('mug');
    expect(mug.layouts).toEqual(MUG_LAYOUTS);
    expect(mug.turns).toBe(false);
    expect(shopProductFor('poster').layouts).toBeUndefined();
  });

  it('finds a product and its variants, and nothing else', () => {
    expect(shopProductFor('teapot')).toBeNull();
    expect(shopVariantFor(shopProductFor('poster'), 1320)).toBeNull();
    expect(shopVariantFor(shopProductFor('mug'), 1320).size).toBe('11 oz');
  });
});

describe('the prices', () => {
  it('rounds up to the next .99', () => {
    expect(tidyPrice(1042)).toBe(1099);
    expect(tidyPrice(1099)).toBe(1099);
    expect(tidyPrice(1100)).toBe(1199);
    expect(tidyPrice(1)).toBe(99);
  });

  it('reads Printful’s money as pence', () => {
    expect(toPence('12.50')).toBe(1250);
    expect(toPence(3)).toBe(300);
    expect(toPence(null)).toBe(0);
    expect(toPence('abc')).toBeNaN();
  });

  it('leaves at least 35% of an item’s price once Printful and Stripe at its worst are paid', () => {
    for (let cost = 50; cost <= 20000; cost += 37) {
      const price = itemPricePence(cost);
      const stripe = price * 0.0325 + 20;
      expect(price - cost - stripe).toBeGreaterThanOrEqual(price * SHOP_PROFIT_SHARE - 0.001);
      expect(price % 100).toBe(99);
    }
  });

  it('charges postage at Printful’s rate with Stripe’s share on top', () => {
    expect(postagePence(0)).toBe(0);
    expect(postagePence(475)).toBe(491);
    expect(postagePence(1000) * (1 - 0.0325)).toBeGreaterThanOrEqual(1000);
  });

  it('shows a UK buyer’s price on the product pages', () => {
    expect(displayPricePence(520)).toBe(itemPricePence(624));
    expect(displayPricePence(600)).toBe(1199);
  });
});

describe('a quote from Printful’s costs', () => {
  const costs = (extra = {}) => ({ currency: 'GBP', subtotal: '9.00', discount: '0.00', shipping: '4.50', digitization: '0', additional_fee: '0', fulfillment_fee: '0', retail_delivery_fee: '0', tax: '0', vat: '2.70', total: '16.20', ...extra });

  it('prices the items and the postage, sharing the VAT between them as they cost', () => {
    const quote = quoteFromCosts(costs(), 1);
    expect(quote.ok).toBe(true);
    // VAT 270 on 900 + 450: 180 on the items, 90 on the postage
    expect(quote.value).toEqual({
      unitPence: itemPricePence(1080),
      itemsPence: itemPricePence(1080),
      postagePence: postagePence(540),
      totalPence: itemPricePence(1080) + postagePence(540),
      costPence: 1620,
    });
  });

  it('prices one of several, and leaves 35% of the items whatever the order', () => {
    for (const quantity of [1, 2, 7, 50]) {
      for (const subtotal of [1.2, 9, 47.5, 120]) {
        const c = costs({ subtotal: (subtotal * quantity).toFixed(2), vat: ((subtotal * quantity + 4.5) * 0.2).toFixed(2), total: null });
        const quote = quoteFromCosts(c, quantity).value;
        expect(quote.itemsPence).toBe(quote.unitPence * quantity);
        expect(shopProfitPence(quote)).toBeGreaterThanOrEqual(Math.floor(quote.itemsPence * SHOP_PROFIT_SHARE) - 1);
      }
    }
  });

  it('refuses a quote in another currency, or one that makes no sense', () => {
    expect(quoteFromCosts(costs({ currency: 'USD' }), 1)).toEqual({ ok: false, error: 'shopCurrency' });
    expect(quoteFromCosts(costs({ subtotal: '0' }), 1).ok).toBe(false);
    expect(quoteFromCosts(costs({ shipping: 'lots' }), 1).ok).toBe(false);
    expect(quoteFromCosts(null, 1).ok).toBe(false);
    expect(quoteFromCosts(costs(), 0).ok).toBe(false);
  });
});

describe('an address', () => {
  it('takes a plain address, tidied', () => {
    const parsed = parseRecipient({ ...ADDRESS, name: '  Gran   Smith ', countryCode: 'gb', phone: '+44 (0)1904 123456' });
    expect(parsed).toEqual({ ok: true, value: { ...ADDRESS, name: 'Gran Smith', address2: null, stateCode: null, phone: '+44 (0)1904 123456' } });
  });

  it('needs a name, a first line, a town and a real country', () => {
    expect(parseRecipient({ ...ADDRESS, name: '' })).toMatchObject({ ok: false, field: 'name' });
    expect(parseRecipient({ ...ADDRESS, address1: '<b></b>' })).toMatchObject({ ok: false, field: 'address1' });
    expect(parseRecipient({ ...ADDRESS, city: undefined })).toMatchObject({ ok: false, field: 'city' });
    for (const code of ['XE', 'IC', 'AQ', 'G', 'GBR', 7]) expect(parseRecipient({ ...ADDRESS, countryCode: code })).toMatchObject({ ok: false, field: 'countryCode' });
  });

  it('needs a state in the US, Canada and Australia, by its code, and none elsewhere', () => {
    expect(needsState('US') && needsState('CA') && needsState('AU')).toBe(true);
    expect(parseRecipient({ ...ADDRESS, countryCode: 'US' })).toMatchObject({ ok: false, field: 'stateCode' });
    expect(parseRecipient({ ...ADDRESS, countryCode: 'US', stateCode: 'ZZ' })).toMatchObject({ ok: false, field: 'stateCode' });
    expect(parseRecipient({ ...ADDRESS, countryCode: 'AU', stateCode: 'nsw' }).value.stateCode).toBe('NSW');
    expect(parseRecipient({ ...ADDRESS, stateCode: 'NY' }).value.stateCode).toBeNull();
  });

  it('refuses a postcode or phone with odd characters, and anything too long', () => {
    expect(parseRecipient({ ...ADDRESS, zip: 'YO1;7HH' })).toMatchObject({ ok: false, field: 'zip' });
    expect(parseRecipient({ ...ADDRESS, phone: 'call me' })).toMatchObject({ ok: false, field: 'phone' });
    expect(parseRecipient({ ...ADDRESS, address1: 'x'.repeat(101) })).toMatchObject({ ok: false, field: 'address1' });
    expect(parseRecipient({ ...ADDRESS, city: 12 })).toMatchObject({ ok: false, field: 'city' });
  });

  it('never takes one of the map’s made-up places for a country', () => {
    for (const code of NOT_POSTAL_CODES) expect(isPostalCountry(code)).toBe(false);
    expect(isPostalCountry('NZ')).toBe(true);
    expect(SHOP_STATES.US).toHaveLength(51);
  });
});

describe('an order as asked for', () => {
  it('takes a product, a size, how many, the print file and the address', () => {
    const parsed = parseShopOrderInput(order({ quantity: 3, giftNote: 'Happy birthday!\r\n\r\n\r\nLove, Sam' }));
    expect(parsed.ok).toBe(true);
    expect(parsed.value.product.key).toBe('poster');
    expect(parsed.value.variant.id).toBe(8948);
    expect(parsed.value.quantity).toBe(3);
    expect(parsed.value.layout).toBeNull();
    expect(parsed.value.giftNote).toBe('Happy birthday!\n\nLove, Sam');
  });

  it('refuses what isn’t sold, how many past the most, and a missing print file', () => {
    expect(parseShopOrderInput(order({ productKey: 'teapot' })).error).toBe('shopProductInvalid');
    expect(parseShopOrderInput(order({ variantId: 1320 })).error).toBe('shopVariantInvalid');
    expect(parseShopOrderInput(order({ variantId: '8948' })).error).toBe('shopVariantInvalid');
    expect(parseShopOrderInput(order({ quantity: 0 })).error).toBe('shopQuantityInvalid');
    expect(parseShopOrderInput(order({ quantity: SHOP_QUANTITY_MAX + 1 })).error).toBe('shopQuantityInvalid');
    expect(parseShopOrderInput(order({ printFileKey: '' })).error).toBe('shopPrintFileInvalid');
    expect(parseShopOrderInput(order({ giftNote: 'x'.repeat(201) })).error).toBe('shopGiftNoteTooLong');
    expect(parseShopOrderInput(order({ recipient: { ...ADDRESS, city: '' } }))).toMatchObject({ ok: false, error: 'shopAddressInvalid', field: 'city' });
  });

  it('needs a mug’s layout, and no layout on anything else', () => {
    expect(parseShopOrderInput(order({ productKey: 'mug', variantId: 1320 })).error).toBe('shopLayoutInvalid');
    expect(parseShopOrderInput(order({ productKey: 'mug', variantId: 1320, layout: 'twice' })).value.layout).toBe('twice');
    expect(parseShopOrderInput(order({ layout: 'wrap' })).error).toBe('shopLayoutInvalid');
  });

  it('keeps a gift note’s lines and drops an empty one', () => {
    expect(giftNoteFrom(undefined)).toBe('');
    expect(giftNoteFrom('  ')).toBe('');
    expect(giftNoteFrom(5)).toBeNull();
    expect(parseShopOrderInput(order({ giftNote: '' })).value.giftNote).toBeNull();
  });

  it('takes a JPEG or PNG print file up to 60 MB', () => {
    expect(checkPrintFile({ contentType: 'image/jpeg', bytes: 1000 })).toBeNull();
    expect(checkPrintFile({ contentType: 'image/png', bytes: PRINT_FILE_MAX_BYTES })).toBeNull();
    expect(checkPrintFile({ contentType: 'image/webp', bytes: 1000 })).toBe('shopPrintFileType');
    expect(checkPrintFile({ contentType: 'image/jpeg', bytes: PRINT_FILE_MAX_BYTES + 1 })).toBe('shopPrintFileTooLarge');
    expect(checkPrintFile({ contentType: 'image/jpeg', bytes: 0 })).toBe('shopPrintFileInvalid');
  });
});

describe('what Printful is sent', () => {
  const row = { id: ORDER_ID, variantId: 8948, quantity: 2, unitPence: 1999, itemsPence: 3998, postagePence: 499, totalPence: 4497, currency: 'gbp', recipient: { ...ADDRESS, address2: null, stateCode: null, phone: null }, giftNote: 'Love, Sam' };

  it('asks a quote for the variant, how many and the file, to the address', () => {
    expect(printfulEstimateBody({ recipient: row.recipient, variantId: 8948, quantity: 2, fileUrl: 'https://bucket/file' })).toEqual({
      recipient: { name: 'Gran Smith', address1: '1 High Street', city: 'York', country_code: 'GB', zip: 'YO1 7HH' },
      items: [{ variant_id: 8948, quantity: 2, files: [{ type: 'default', url: 'https://bucket/file' }] }],
    });
  });

  it('orders under our id, with what the buyer paid and the gift note, never "confirm" in the body', () => {
    const body = printfulOrderBody(row, { fileUrl: 'https://bucket/file' });
    expect(body.external_id).toBe(ORDER_ID);
    expect(body).not.toHaveProperty('confirm');
    expect(body.items[0]).toMatchObject({ variant_id: 8948, quantity: 2, retail_price: '19.99' });
    expect(body.retail_costs).toEqual({ currency: 'GBP', subtotal: '39.98', shipping: '4.99', total: '44.97' });
    expect(body.gift).toEqual({ subject: 'A gift for you', message: 'Love, Sam' });
    expect(printfulOrderBody({ ...row, giftNote: null }, { fileUrl: 'x' })).not.toHaveProperty('gift');
  });

  it('sends a US state by its code', () => {
    const body = printfulOrderBody({ ...row, recipient: { ...row.recipient, countryCode: 'US', stateCode: 'NY' } }, { fileUrl: 'x' });
    expect(body.recipient).toMatchObject({ country_code: 'US', state_code: 'NY' });
  });
});

describe('Printful refusing a quote', () => {
  it('passes its own words on as a sentence, or says to check the address', () => {
    expect(printerRefusedMessage('Recipient: Invalid zip code', 'Check it.')).toBe("The printer couldn't take that order: Recipient: Invalid zip code.");
    expect(printerRefusedMessage('<i>No.</i>', 'Check it.')).toBe("The printer couldn't take that order: No.");
    expect(printerRefusedMessage('', 'Check it.')).toBe('Check it.');
    expect(printerRefusedMessage(undefined, 'Check it.')).toBe('Check it.');
  });
});

describe('Printful’s webhook news', () => {
  it('reads a parcel posted, with its tracking', () => {
    const event = parsePrintfulEvent({
      type: 'package_shipped',
      data: { order: { id: 9876, external_id: ORDER_ID, status: 'fulfilled' }, shipment: { tracking_number: 'RN123GB', tracking_url: 'https://track.example/RN123GB', carrier: 'Royal Mail' } },
    });
    expect(event).toEqual({
      type: 'package_shipped',
      orderId: ORDER_ID,
      printfulOrderId: '9876',
      printfulStatus: 'fulfilled',
      shipment: { trackingNumber: 'RN123GB', trackingUrl: 'https://track.example/RN123GB', carrier: 'Royal Mail' },
      reason: null,
    });
  });

  it('drops a tracking link that isn’t https, and news of no order of ours', () => {
    const event = parsePrintfulEvent({ type: 'package_shipped', data: { order: { id: 1, external_id: ORDER_ID }, shipment: { tracking_url: 'javascript:alert(1)' } } });
    expect(event.shipment.trackingUrl).toBeNull();
    expect(parsePrintfulEvent({ type: 'package_shipped', data: { order: { id: 1, external_id: 'not-ours' } } })).toBeNull();
    expect(parsePrintfulEvent({ type: 'order_failed' })).toBeNull();
    expect(parsePrintfulEvent(null)).toBeNull();
  });

  it('keeps a failure’s reason, cleaned', () => {
    const event = parsePrintfulEvent({ type: 'order_failed', data: { order: { id: 1, external_id: ORDER_ID }, reason: '<b>Bad file</b>' } });
    expect(event.reason).toBe('Bad file');
  });
});

describe('an order’s views', () => {
  const row = {
    id: ORDER_ID, userId: 'u1', status: 'SHIPPED', productKey: 'framed-poster', variantId: 11791, quantity: 1, layout: null,
    printFileId: 'm1', recipient: ADDRESS, giftNote: null, currency: 'gbp', unitPence: 5999, itemsPence: 5999, postagePence: 699,
    totalPence: 6698, costPence: 3600, printfulOrderId: '42', printfulStatus: 'fulfilled', trackingNumber: 'T1', trackingUrl: 'https://t/1',
    carrier: 'DPD', sendAttempts: 1, lastError: null, createdAt: new Date(), paidAt: new Date(), sentAt: new Date(), shippedAt: new Date(),
    endedAt: new Date(), refundedAt: null, user: { id: 'u1', name: 'Sam', email: 'sam@example.com' },
  };

  it('names the order SO and eight of its id, and the item in words', () => {
    expect(shopReference(ORDER_ID)).toBe('SO-0B6F2C1E');
    expect(orderItemName(row)).toBe('Framed poster, 30 × 40 cm, oak frame');
    expect(orderItemName({ productKey: 'mug', variantId: 1320, layout: 'twice' })).toBe('Mug, 11 oz, picture on both sides');
  });

  // A bank debit's, its money still on its way (docs/API.md "Late payments", 31 Dec 2026)
  it('shows a draft paid late, its money on its way, as PENDING', () => {
    const now = new Date();
    expect(shopOrderView({ ...row, status: 'DRAFT', paymentPendingAt: now }).status).toBe('PENDING');
    expect(shopOrderView({ ...row, status: 'DRAFT', paymentPendingAt: null }).status).toBe('DRAFT');
    expect(shopOrderView({ ...row, status: 'PAID', paymentPendingAt: null }).status).toBe('PAID');
  });

  it('never shows the buyer Printful’s cost, ids or errors', () => {
    const view = shopOrderView(row);
    for (const field of ['costPence', 'printfulOrderId', 'lastError', 'sendAttempts', 'user', 'printFileId']) expect(view).not.toHaveProperty(field);
    expect(view.name).toBe('Framed poster, 30 × 40 cm, oak frame');
  });

  it('shows the admins the buyer, the cost and what’s left', () => {
    const view = shopOrderAdminView(row);
    expect(view.buyer).toEqual({ id: 'u1', name: 'Sam', email: 'sam@example.com' });
    expect(view.profitPence).toBe(shopProfitPence(row));
    expect(view.hasPrintFile).toBe(true);
  });
});

describe('test payments', () => {
  const KEYS = ['STRIPE_SECRET_KEY', 'SHOP_PRINT_TEST_ORDERS'];
  const before = Object.fromEntries(KEYS.map((key) => [key, process.env[key]]));
  afterEach(() => {
    for (const key of KEYS) {
      if (before[key] === undefined) delete process.env[key];
      else process.env[key] = before[key];
    }
  });

  it('sends Printful drafts while Stripe’s key is a test one, unless told to print them', () => {
    process.env.STRIPE_SECRET_KEY = 'sk_test_abc';
    delete process.env.SHOP_PRINT_TEST_ORDERS;
    expect(shopTestOrders()).toBe(true);
    process.env.STRIPE_SECRET_KEY = 'rk_test_abc';
    expect(shopTestOrders()).toBe(true);
    process.env.SHOP_PRINT_TEST_ORDERS = 'true';
    expect(shopTestOrders()).toBe(false);
  });

  it('prints every order paid with a live key', () => {
    delete process.env.SHOP_PRINT_TEST_ORDERS;
    process.env.STRIPE_SECRET_KEY = 'sk_' + 'live_abc';
    expect(shopTestOrders()).toBe(false);
    delete process.env.STRIPE_SECRET_KEY;
    expect(shopTestOrders()).toBe(false);
  });
});
