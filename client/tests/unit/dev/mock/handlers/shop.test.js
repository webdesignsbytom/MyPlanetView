// Mock mode's print shop (dev/mock/handlers/shop.js; docs/API.md "The print shop"), as the
// server's controllers/shop.js: the catalogue, a print file put in the mock bucket, the price,
// paying (at once here), the buyer's orders and the admins'.
import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { CANT_POST, MOCK_POST_MS, SHOP_MESSAGES as M } from '@/dev/mock/handlers/shop';
import { receiveMockUpload } from '@/dev/mock/uploads';
import { EVENT_MESSAGES } from '../../../../../../server/src/utils/responses/responses.js';
import { printerRefusedMessage } from '../../../../../../server/src/utils/shop.js';
import { SHOP_PRODUCT_KEYS } from '@/utils/shop/shopProducts';
import { FALLBACK_RATES, itemPriceIn, postageIn } from '@/dev/mock/shop';
import { db, freshStore, get, post, registerAllRoutes, setVerified, signOut, stubObjectUrls, testUser } from '../mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => {
  freshStore();
  stubObjectUrls();
});

const GRAN = { name: 'Gran', address1: '12 Harbour Row', city: 'Whitby', countryCode: 'GB', zip: 'YO21 1AA' };
async function printFileKey(contentType = 'image/jpeg', bytes = 6) {
  const signed = await post('/api/shop/print-file/presign', { contentType, bytes });
  await receiveMockUpload(signed.data.upload.url, new Blob(['a'.repeat(bytes)]), contentType);
  return signed.data.key;
}
const order = async (extra = {}) => ({ productKey: 'poster', variantId: 8947, quantity: 1, layout: null, printFileKey: await printFileKey(), recipient: GRAN, ...extra });
const asAdmin = () => (testUser().role = 'ADMIN');

describe('the words', () => {
  it('are the server’s', () => {
    for (const [key, words] of Object.entries(M)) expect(words).toBe(EVENT_MESSAGES[key]);
    expect(CANT_POST).toBe(printerRefusedMessage(`Printful can't ship to this country`, 'x'));
  });
});

describe('the catalogue', () => {
  it('sells every product, open, at its own prices, to anyone', async () => {
    signOut();
    const res = await get('/api/shop/products', { currency: 'GBP' });
    expect(res.status).toBe(200);
    expect(res.data).toMatchObject({ currency: 'gbp', open: true, live: false });
    expect(res.data.products.map((p) => p.key)).toEqual(SHOP_PRODUCT_KEYS);
    expect(res.data.products[0].variants[0]).toEqual({ id: 8947, pricePence: expect.any(Number), printFile: { width: 2480, height: 3543, dpi: 300 }, available: true });
  });

  // HISTORY.md job 5: the server's fixed rates, Stripe's conversion cushioned
  it('prices it in the visitor’s currency: US dollars when nothing says, the account’s own signed in', async () => {
    const pounds = (await get('/api/shop/products', { currency: 'GBP' })).data.products[0].variants[0].pricePence;
    signOut();
    const dollars = (await get('/api/shop/products')).data;
    expect(dollars.currency).toBe('usd');
    expect(dollars.products[0].variants[0].pricePence).toBe(itemPriceIn(pounds, FALLBACK_RATES.USD));
    expect((await get('/api/shop/products', { guess: 'EUR' })).data.currency).toBe('eur');
  });
});

describe('a print file', () => {
  it('is presigned for a JPEG or PNG under the limit, in the buyer’s own folder', async () => {
    const res = await post('/api/shop/print-file/presign', { contentType: 'image/png', bytes: 100 });
    expect(res.status).toBe(200);
    expect(res.data.key).toMatch(new RegExp(`^myplanetview/shop/${testUser().id}/print-.+\\.png$`));
    expect(res.data.upload).toMatchObject({ method: 'PUT', headers: { 'Content-Type': 'image/png' }, bytes: 100 });
  });

  it('refuses another type, an empty file or one too big', async () => {
    expect((await post('/api/shop/print-file/presign', { contentType: 'image/gif', bytes: 4 })).message).toBe(M.shopPrintFileType);
    expect((await post('/api/shop/print-file/presign', { contentType: 'image/jpeg', bytes: 0 })).message).toBe(M.shopPrintFileInvalid);
    expect((await post('/api/shop/print-file/presign', { contentType: 'image/jpeg', bytes: 61 * 1024 * 1024 })).status).toBe(413);
  });

  it('needs a signed-in, verified buyer', async () => {
    setVerified(false);
    expect((await post('/api/shop/print-file/presign', { contentType: 'image/jpeg', bytes: 4 })).status).toBe(403);
    setVerified(true);
    signOut();
    expect((await post('/api/shop/print-file/presign', { contentType: 'image/jpeg', bytes: 4 })).status).toBe(401);
  });
});

describe('the price', () => {
  it('quotes a UK poster with its VAT and postage', async () => {
    const res = await post('/api/shop/quote', await order());
    expect(res.status).toBe(200);
    expect(res.data.quote).toEqual({ unitPence: expect.any(Number), itemsPence: expect.any(Number), postagePence: expect.any(Number), totalPence: expect.any(Number), currency: 'gbp' });
    const { quote } = res.data;
    expect(quote.unitPence % 100).toBe(99);
    expect(quote.totalPence).toBe(quote.itemsPence + quote.postagePence);
  });

  it('prices it in the account’s currency, as it would be billed', async () => {
    const pounds = (await post('/api/shop/quote', await order())).data.quote;
    // The test user pays for Business in pounds, so pounds whatever the page asks
    expect((await post('/api/shop/quote', { ...(await order()), currency: 'USD' })).data.quote.currency).toBe('gbp');
    db().subscriptions = db().subscriptions.filter((s) => s.userId !== testUser().id);
    const dollars = (await post('/api/shop/quote', { ...(await order()), currency: 'USD' })).data.quote;
    expect(dollars).toMatchObject({ unitPence: itemPriceIn(pounds.unitPence, FALLBACK_RATES.USD), postagePence: postageIn(pounds.postagePence, FALLBACK_RATES.USD), currency: 'usd' });
    const paid = (await post('/api/shop/checkout', { ...(await order()), currency: 'USD' })).data;
    expect(db().shopOrders.find((o) => o.id === paid.orderId)).toMatchObject({ currency: 'usd', totalPence: dollars.totalPence });
  });

  it('charges more for more, and no VAT outside the UK and the EU', async () => {
    const one = (await post('/api/shop/quote', await order())).data.quote;
    const three = (await post('/api/shop/quote', await order({ quantity: 3 }))).data.quote;
    expect(three.itemsPence).toBe(three.unitPence * 3);
    expect(three.totalPence).toBeGreaterThan(one.totalPence);
    const us = (await post('/api/shop/quote', await order({ recipient: { ...GRAN, countryCode: 'US', stateCode: 'TX', zip: '78701' } }))).data.quote;
    expect(us.totalPence).toBeLessThan(one.totalPence);
  });

  it('refuses what the server refuses', async () => {
    const said = async (extra) => {
      const res = await post('/api/shop/quote', await order(extra));
      return [res.status, res.message, res.body.field ?? null];
    };
    expect(await said({ productKey: 'tea-towel' })).toEqual([400, M.shopProductInvalid, null]);
    expect(await said({ variantId: 1320 })).toEqual([400, M.shopVariantInvalid, null]);
    expect(await said({ quantity: 51 })).toEqual([400, M.shopQuantityInvalid, null]);
    expect(await said({ productKey: 'mug', variantId: 1320, layout: null })).toEqual([400, M.shopLayoutInvalid, null]);
    expect(await said({ layout: 'wrap' })).toEqual([400, M.shopLayoutInvalid, null]);
    expect(await said({ recipient: { ...GRAN, city: '  ' } })).toEqual([400, M.shopAddressInvalid, 'city']);
    expect(await said({ recipient: { ...GRAN, countryCode: 'AQ' } })).toEqual([400, M.shopAddressInvalid, 'countryCode']);
    expect(await said({ recipient: { ...GRAN, countryCode: 'US' } })).toEqual([400, M.shopAddressInvalid, 'stateCode']);
    expect(await said({ recipient: { ...GRAN, phone: 'call me' } })).toEqual([400, M.shopAddressInvalid, 'phone']);
    expect(await said({ giftNote: 'x'.repeat(201) })).toEqual([400, M.shopGiftNoteTooLong, null]);
    expect(await said({ recipient: { ...GRAN, countryCode: 'KP' } })).toEqual([400, CANT_POST, null]);
  });

  it('wants the buyer’s own print file, uploaded', async () => {
    const res = await post('/api/shop/quote', { ...(await order()), printFileKey: `myplanetview/shop/someone-else/print-1.jpg` });
    expect(res.message).toBe(M.shopPrintFileInvalid);
    const signed = await post('/api/shop/print-file/presign', { contentType: 'image/jpeg', bytes: 4 });
    expect((await post('/api/shop/quote', { ...(await order()), printFileKey: signed.data.key })).message).toBe(M.shopPrintFileInvalid);
  });
});

describe('paying', () => {
  it('takes the order to the printer at once, and shows it posted a few seconds later', async () => {
    const body = await order({ quantity: 2, giftNote: '  Happy birthday!  ' });
    const res = await post('/api/shop/checkout', body);
    expect(res.status).toBe(200);
    expect(res.data.url).toBe(`/shop/orders/${res.data.orderId}?paid=1`);

    const mine = (await get(`/api/shop/orders/${res.data.orderId}`)).data.order;
    expect(mine).toMatchObject({ status: 'SENT', name: 'Poster, 21 × 30 cm', quantity: 2, giftNote: 'Happy birthday!', recipient: { name: 'Gran', countryCode: 'GB', stateCode: null } });
    expect(mine.reference).toMatch(/^SO-[0-9A-F]{8}$/);
    expect(mine).not.toHaveProperty('costPence');

    // The same file can't be bought twice
    expect((await post('/api/shop/checkout', body)).message).toBe(M.shopPrintFileInvalid);

    vi.useFakeTimers({ toFake: ['Date', 'setTimeout', 'clearTimeout'], now: Date.now() + MOCK_POST_MS + 1000 });
    try {
      const posted = (await get(`/api/shop/orders/${res.data.orderId}`)).data.order;
      expect(posted).toMatchObject({ status: 'SHIPPED', carrier: 'Royal Mail', trackingUrl: expect.stringMatching(/^https:/) });
    } finally {
      vi.useRealTimers();
    }
  });

  // As the server's (docs/API.md "Late payments", 31 Dec 2026): a bank debit's money on its way
  it('shows an order paid by bank debit as on its way, in the buyer’s list too', async () => {
    const res = await post('/api/shop/checkout', await order());
    const row = db().shopOrders.find((o) => o.id === res.data.orderId);
    Object.assign(row, { status: 'DRAFT', paymentPendingAt: new Date().toISOString() });
    expect((await get(`/api/shop/orders/${row.id}`)).data.order.status).toBe('PENDING');
    expect((await get('/api/shop/orders')).data.orders.find((o) => o.id === row.id)).toMatchObject({ status: 'PENDING' });
    // A draft whose payment page was never finished isn't listed
    row.paymentPendingAt = null;
    expect((await get('/api/shop/orders')).data.orders.some((o) => o.id === row.id)).toBe(false);
  });

  it('lists the buyer’s orders newest first, with the seed’s posted framed poster', async () => {
    const before = (await get('/api/shop/orders')).data.orders;
    expect(before).toHaveLength(1);
    expect(before[0]).toMatchObject({ status: 'SHIPPED', name: 'Framed poster, 30 × 40 cm, oak frame', recipient: { name: 'Gran' } });
    await post('/api/shop/checkout', await order());
    const after = (await get('/api/shop/orders')).data.orders;
    expect(after.map((o) => o.name)).toEqual(['Poster, 21 × 30 cm', 'Framed poster, 30 × 40 cm, oak frame']);
  });

  it('keeps the seed’s order when only read', async () => {
    const first = (await get('/api/shop/orders')).data.orders[0].id;
    expect(db().shopOrders.map((o) => o.id)).toEqual([first]);
    expect(JSON.parse(localStorage.getItem(Object.keys(localStorage).find((k) => k.startsWith('mpvMockStore')))).shopOrders[0].id).toBe(first);
  });

  it('shows no one else’s order', async () => {
    db().shopOrders = [{ ...db().shopOrders?.[0], id: 'someone', userId: 'mock-sam' }];
    expect((await get('/api/shop/orders/someone')).status).toBe(404);
    expect((await get('/api/shop/orders')).data.orders).toEqual([]);
  });
});

describe('the admins’ page', () => {
  it('is for admins only', async () => {
    expect((await get('/api/users/admin/shop-orders')).status).toBe(403);
  });

  it('lists every paid order with its buyer, cost and profit, and counts each status', async () => {
    await post('/api/shop/checkout', await order());
    asAdmin();
    const res = await get('/api/users/admin/shop-orders');
    expect(res.data.open).toBe(true);
    expect(res.data.counts).toEqual({ SHIPPED: 1, SENT: 1 });
    const [newest] = res.data.orders;
    expect(newest).toMatchObject({ status: 'SENT', buyer: { id: testUser().id }, costPence: expect.any(Number), hasPrintFile: true });
    expect(newest.profitPence).toBeGreaterThan(0);
    expect((await get('/api/users/admin/shop-orders', { status: 'SHIPPED' })).data.orders).toHaveLength(1);
  });

  it('sends a paid order on, and no other', async () => {
    asAdmin();
    await get('/api/shop/orders');
    const paid = { ...db().shopOrders[0], id: 'paid-order', status: 'PAID', sentAt: null };
    db().shopOrders.push(paid);
    const res = await post('/api/users/admin/shop-orders/paid-order/send');
    expect(res.data).toMatchObject({ sent: true, order: { status: 'SENT', sendAttempts: 2 } });
    expect((await post('/api/users/admin/shop-orders/paid-order/send')).message).toBe(M.shopOrderSentAlready);
    expect((await post('/api/users/admin/shop-orders/nothing/send')).status).toBe(404);
  });

  it('refunds an order once, saying whether the printer could stop it', async () => {
    const { orderId } = (await post('/api/shop/checkout', await order())).data;
    asAdmin();
    const res = await post(`/api/users/admin/shop-orders/${orderId}/refund`);
    expect(res.data).toMatchObject({ order: { status: 'REFUNDED' }, printfulStopped: true, printfulNote: null });
    expect((await post(`/api/users/admin/shop-orders/${orderId}/refund`)).message).toBe(M.shopOrderRefunded);
    const posted = db().shopOrders.find((o) => o.status === 'SHIPPED');
    expect((await post(`/api/users/admin/shop-orders/${posted.id}/refund`)).data).toMatchObject({ printfulStopped: false, printfulNote: null });
  });
});

describe('Your data', () => {
  it('carries the buyer’s orders, never what they cost us', async () => {
    const res = await get('/api/users/export');
    const orders = res.data.shopOrders ?? res.data.account?.shopOrders;
    expect(orders).toHaveLength(1);
    expect(orders[0]).toMatchObject({ name: 'Framed poster, 30 × 40 cm, oak frame' });
    expect(orders[0]).not.toHaveProperty('costPence');
  });
});
