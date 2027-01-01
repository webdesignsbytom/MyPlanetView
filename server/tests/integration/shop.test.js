// The print shop (11 Dec 2026; docs/API.md "The print shop"): products for anyone; a print file,
// Printful's price and a one-off Checkout for a verified member (a fake Stripe client; the
// webhook's signatures are the real SDK's); the paid webhook sends the order to Printful (an
// in-memory Printful, tests/integration/setup.js) exactly once; Printful's webhook says it's
// posted; the admins send a stuck order again and refund one; the daily clean-up's parts.
import request from 'supertest';
import { afterAll, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';

const fake = vi.hoisted(() => ({ sessions: [], refunds: [], next: 1, status: {}, expired: [], paidMeanwhile: null }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  class FakeStripe {
    constructor() {
      this.customers = { create: async (params) => ({ id: `cus_shop_${fake.next++}`, ...params }) };
      this.checkout = {
        sessions: {
          create: async (params) => {
            const session = { id: `cs_shop_${fake.next++}`, url: 'https://checkout.stripe.test/c/pay/cs_shop', params };
            fake.sessions.push(session);
            return session;
          },
          retrieve: async (id) => ({ id, status: fake.status[id] ?? 'open' }),
          // Stripe closes only an open one; `paidMeanwhile` is paid just before
          expire: async (id) => {
            if (fake.paidMeanwhile === id) fake.status[id] = 'complete';
            if ((fake.status[id] ?? 'open') !== 'open') throw new Error('Only an open Checkout Session can be expired.');
            fake.status[id] = 'expired';
            fake.expired.push(id);
            return { id, status: 'expired' };
          },
        },
      };
      this.refunds = {
        create: async (params, options) => {
          fake.refunds.push({ params, options });
          return { id: `re_shop_${fake.next++}`, status: 'succeeded' };
        },
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_it_shop';
const PRINTFUL_TOKEN = 'printful-token-it-shop';
Object.assign(process.env, {
  STRIPE_SECRET_KEY: 'sk_test_it_shop',
  STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET,
  PRINTFUL_API_KEY: 'pf_it_shop',
  PRINTFUL_STORE_ID: '123',
  PRINTFUL_WEBHOOK_TOKEN: PRINTFUL_TOKEN,
  SHOP_BASE_CURRENCY: 'GBP',
  // The Stripe key is a test one: without this, Printful would only get drafts (one test below)
  SHOP_PRINT_TEST_ORDERS: 'true',
});

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, data, prisma, sentEmails, signUp } = await import('./helpers.js');
const { SHOP_SEND_TRIES, displayPricePence, itemPricePence, postagePence, shopReference } = await import('../../src/utils/shop.js');
const { FALLBACK_RATES, itemPriceIn, postageIn } = await import('../../src/utils/shopCurrency.js');
const { createShopOrderInDB, deleteOldShopDraftsInDB, forgetFinishedShopOrdersInDB } = await import('../../src/domain/shop.js');
const { findOrphanUploads } = await import('../../src/domain/mediaGeneric.js');
const { resendPaidShopOrders } = await import('../../src/services/shop/orders.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const eventIds = [];
let counter = 0;
const orderIds = [];
const printful = () => globalThis.__fakePrintful;
const fakeR2 = () => globalThis.__fakeR2;

const FILE = { contentType: 'image/jpeg', bytes: 2_400_000 };
const ADDRESS = { name: 'Gran Smith', address1: '1 High Street', city: 'York', countryCode: 'GB', zip: 'YO1 7HH' };
// One 30 × 40 cm poster: £9.00 + £4.50 postage + VAT £2.70 (the fake's), so £10.80 an item and
// £5.40 postage before our share
const UNIT = itemPricePence(1080);
const POSTAGE = postagePence(540);

afterAll(async () => {
  await prisma.shopOrder.deleteMany({ where: { id: { in: orderIds } } });
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await cleanUp();
});

async function sendStripeEvent(type, object) {
  const id = `evt_shop_${RUN}_${++counter}`;
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  return request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
}

const sendPrintfulEvent = (body, token = PRINTFUL_TOKEN) =>
  request(app).post(`/api/shop/printful-webhook?token=${encodeURIComponent(token)}`).send(body);

/** The browser's print file: presign, "PUT" into the fake bucket. -> its key */
async function uploadPrintFile(agent, { put = true } = {}) {
  const presign = await agent.post('/api/shop/print-file/presign').send(FILE);
  expect(presign.status).toBe(200);
  const { key, upload } = data(presign);
  expect(upload).toMatchObject({ method: 'PUT', headers: { 'Content-Type': 'image/jpeg' }, bytes: FILE.bytes });
  if (put) fakeR2().set(key, FILE);
  return key;
}

const orderBody = (printFileKey, extra = {}) => ({ productKey: 'poster', variantId: 8948, quantity: 1, printFileKey, recipient: ADDRESS, ...extra });

/** Order a poster, Checkout started. -> `{ order (its row), session }` */
async function startCheckout(buyer, extra = {}) {
  const key = await uploadPrintFile(buyer.agent);
  const res = await buyer.agent.post('/api/shop/checkout').send(orderBody(key, extra));
  expect(res.status).toBe(200);
  orderIds.push(data(res).orderId);
  const session = fake.sessions.at(-1);
  return { order: await prisma.shopOrder.findUnique({ where: { id: data(res).orderId } }), session, reply: data(res) };
}

/** The admins' alert emails about one order */
const alertsAbout = (orderId) => sentEmails().filter((e) => e.kind === 'alert' && e.template === 'shopAlertEmail' && e.context.reference === shopReference(orderId));

/** Stripe says the whole payment was refunded (its dashboard, or our refund's notice) */
const stripeRefunded = (order) => sendStripeEvent('charge.refunded', { object: 'charge', refunded: true, payment_intent: order.stripePaymentIntentId });

/** Stripe says the Checkout was paid. -> the order's row afterwards */
async function pay(buyer, session) {
  const res = await sendStripeEvent('checkout.session.completed', {
    id: session.id,
    object: 'checkout.session',
    mode: 'payment',
    payment_status: 'paid',
    payment_intent: `pi_shop_${RUN}_${session.params.metadata.shopOrderId}`,
    client_reference_id: buyer.user.id,
    metadata: session.params.metadata,
  });
  expect(res.status).toBe(200);
  return prisma.shopOrder.findUnique({ where: { id: session.params.metadata.shopOrderId } });
}

describe('the print shop', () => {
  let buyer;
  let other;
  let unverified;
  let admin;

  beforeAll(async () => {
    [buyer, other, admin] = await Promise.all([signUp('ShopBuyer'), signUp('ShopOther'), signUp('ShopAdmin')]);
    unverified = await signUp('ShopUnverified', { verified: false });
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
  });

  beforeEach(() => globalThis.__fakePrintfulReset());

  it('shows anyone the products, with Printful’s prices and print files where it gave them', async () => {
    const res = await anon().get('/api/shop/products?currency=GBP');
    expect(res.status).toBe(200);
    const catalogue = data(res);
    expect(catalogue).toMatchObject({ currency: 'gbp', live: true, open: true });
    expect(catalogue.products.map((p) => p.key)).toEqual(['poster', 'framed-poster', 'canvas', 'mug', 'postcard']);
    const posters = catalogue.products[0].variants;
    expect(posters.find((v) => v.id === 8948)).toEqual({ id: 8948, pricePence: displayPricePence(900), printFile: { width: 3543, height: 4724, dpi: 300 }, available: true });
    // A variant Printful gave no price for isn't offered, and keeps the list's own print file
    expect(posters.find((v) => v.id === 8952)).toEqual({ id: 8952, pricePence: null, printFile: { width: 5906, height: 8268, dpi: 300 }, available: false });
    expect(res.headers['cache-control']).toBe('public, max-age=600');
  });

  // 19 Dec 2026, HISTORY.md job 5: the prices in the visitor's currency, at the day's rate (setup.js
  // fixes the rates) with Stripe's conversion cushioned, an item up to .99
  it('shows the products in the visitor’s currency: dollars by default, a signed-in account’s own', async () => {
    const dollars = data(await anon().get('/api/shop/products'));
    expect(dollars.currency).toBe('usd');
    const poster = (catalogue) => catalogue.products[0].variants.find((v) => v.id === 8948).pricePence;
    expect(poster(dollars)).toBe(itemPriceIn(displayPricePence(900), FALLBACK_RATES.USD));
    expect(poster(dollars) % 100).toBe(99);
    const euros = data(await anon().get('/api/shop/products?currency=EUR'));
    expect(euros.currency).toBe('eur');
    expect(poster(euros)).toBe(itemPriceIn(displayPricePence(900), FALLBACK_RATES.EUR));
    // Signed in: the account's own (this browser's pick, as it isn't billed in one yet), kept privately
    const own = await buyer.agent.get('/api/shop/products?currency=AUD');
    expect(data(own).currency).toBe('aud');
    expect(own.headers['cache-control']).toBe('private, max-age=600');
  });

  it('prices and takes an order in the account’s currency', async () => {
    const dollarBuyer = await signUp('ShopDollarBuyer', { currency: 'USD' });
    const key = await uploadPrintFile(dollarBuyer.agent);
    const quote = data(await dollarBuyer.agent.post('/api/shop/quote').send(orderBody(key))).quote;
    const unit = itemPriceIn(UNIT, FALLBACK_RATES.USD);
    const postage = postageIn(POSTAGE, FALLBACK_RATES.USD);
    expect(quote).toEqual({ unitPence: unit, itemsPence: unit, postagePence: postage, totalPence: unit + postage, currency: 'usd' });
    const { order, session } = await startCheckout(dollarBuyer);
    expect(order).toMatchObject({ currency: 'usd', unitPence: unit, postagePence: postage, totalPence: unit + postage, costPence: Math.ceil(1620 * FALLBACK_RATES.USD) });
    expect(session.params.line_items.map((item) => item.price_data.currency)).toEqual(['usd', 'usd']);
  });

  it('lets only a verified member upload a print file, a JPEG or PNG up to 60 MB', async () => {
    expect((await anon().post('/api/shop/print-file/presign').send(FILE)).status).toBe(401);
    expect((await unverified.agent.post('/api/shop/print-file/presign').send(FILE)).status).toBe(403);
    expect((await buyer.agent.post('/api/shop/print-file/presign').send({ contentType: 'image/webp', bytes: 10 })).status).toBe(400);
    expect((await buyer.agent.post('/api/shop/print-file/presign').send({ contentType: 'image/png', bytes: 61 * 1024 * 1024 })).status).toBe(413);
    const key = await uploadPrintFile(buyer.agent);
    expect(key).toMatch(new RegExp(`^myplanetview/shop/${buyer.user.id}/print-[^/.]+\\.jpg$`));
  });

  it('prices an order from Printful’s quote for that address', async () => {
    const key = await uploadPrintFile(buyer.agent);
    const res = await buyer.agent.post('/api/shop/quote').send(orderBody(key));
    expect(res.status).toBe(200);
    expect(data(res).quote).toEqual({ unitPence: UNIT, itemsPence: UNIT, postagePence: POSTAGE, totalPence: UNIT + POSTAGE, currency: 'gbp' });
    const asked = printful().calls.find((c) => c.name === 'estimateOrderCosts').args;
    expect(asked.recipient).toEqual({ name: 'Gran Smith', address1: '1 High Street', city: 'York', country_code: 'GB', zip: 'YO1 7HH' });
    expect(asked.items[0]).toMatchObject({ variant_id: 8948, quantity: 1 });
    expect(asked.items[0].files[0].url).toContain(key.split('/').pop());

    const three = await buyer.agent.post('/api/shop/quote').send(orderBody(key, { quantity: 3 }));
    expect(data(three).quote.itemsPence).toBe(data(three).quote.unitPence * 3);
  });

  it('refuses a print file that isn’t there, isn’t theirs, or an address Printful can’t post to', async () => {
    const missing = await uploadPrintFile(buyer.agent, { put: false });
    expect((await buyer.agent.post('/api/shop/quote').send(orderBody(missing))).status).toBe(400);
    const theirs = await uploadPrintFile(other.agent);
    expect((await buyer.agent.post('/api/shop/quote').send(orderBody(theirs))).status).toBe(400);

    const key = await uploadPrintFile(buyer.agent);
    const badCity = await buyer.agent.post('/api/shop/quote').send(orderBody(key, { recipient: { ...ADDRESS, city: '' } }));
    expect(badCity.status).toBe(400);
    expect(badCity.body.field).toBe('city');
    expect((await buyer.agent.post('/api/shop/quote').send(orderBody(key, { productKey: 'mug', variantId: 1320 }))).status).toBe(400);

    printful().refuseAddress = 'Recipient: Invalid zip code';
    const refused = await buyer.agent.post('/api/shop/quote').send(orderBody(key));
    expect(refused.status).toBe(400);
    expect(refused.body.message).toBe('The printer couldn\'t take that order: Recipient: Invalid zip code.');
  });

  it('starts Checkout for the quoted price, keeping only ids with Stripe', async () => {
    const { order, session, reply } = await startCheckout(buyer, { giftNote: 'Happy birthday, Gran!' });
    expect(reply.url).toBe('https://checkout.stripe.test/c/pay/cs_shop');
    expect(order).toMatchObject({ status: 'DRAFT', userId: buyer.user.id, unitPence: UNIT, postagePence: POSTAGE, totalPence: UNIT + POSTAGE, costPence: 1620, giftNote: 'Happy birthday, Gran!', stripeSessionId: session.id });
    expect(order.recipient).toMatchObject(ADDRESS);
    expect(session.params.mode).toBe('payment');
    expect(session.params.line_items).toEqual([
      { quantity: 1, price_data: { currency: 'gbp', unit_amount: UNIT, product_data: { name: 'Poster, 30 × 40 cm' } } },
      { quantity: 1, price_data: { currency: 'gbp', unit_amount: POSTAGE, product_data: { name: 'Postage' } } },
    ]);
    expect(session.params.metadata).toEqual({ userId: buyer.user.id, shopOrderId: order.id });
    expect(JSON.stringify(session.params)).not.toContain('High Street');
    expect(session.params.success_url).toMatch(new RegExp(`/shop/orders/${order.id}\\?paid=1$`));
    const media = await prisma.mediaItem.findUnique({ where: { id: order.printFileId } });
    expect(media.bytes).toBe(FILE.bytes);
    // Not on the buyer's list until it's paid, but its own page shows it
    expect(data(await buyer.agent.get('/api/shop/orders')).orders.map((o) => o.id)).not.toContain(order.id);
    expect(data(await buyer.agent.get(`/api/shop/orders/${order.id}`)).order.status).toBe('DRAFT');
  });

  // 31 Dec 2026, the bug hunt: a Checkout started again took the picture from the first one's
  // draft, whose page stayed open for a day: paid there, the order had nothing to print
  it('closes the first Checkout when one is started again for the same picture, and refuses once it’s paid', async () => {
    const { order: first, session: firstSession } = await startCheckout(buyer);
    const { key } = await prisma.mediaItem.findUnique({ where: { id: first.printFileId } });
    const again = () => buyer.agent.post('/api/shop/checkout').send(orderBody(key));

    const second = await again();
    expect(second.status).toBe(200);
    orderIds.push(data(second).orderId);
    expect(fake.expired).toContain(firstSession.id);
    expect(await prisma.shopOrder.findUnique({ where: { id: first.id } })).toMatchObject({ status: 'DRAFT', printFileId: null });

    // Paid on its page before Stripe's notice is here: a third is refused, the paid one keeps the picture
    fake.status[fake.sessions.at(-1).id] = 'complete';
    const made = fake.sessions.length;
    const third = await again();
    expect(third.status).toBe(409);
    expect(third.body.message).toBe("This print is paid for already. You'll find it under Your orders.");
    expect(fake.sessions).toHaveLength(made);
    expect(await prisma.shopOrder.findUnique({ where: { id: data(second).orderId } })).toMatchObject({ status: 'DRAFT', printFileId: first.printFileId });

    // Paid in the moment between looking and closing: refused too
    const { order: other, session: otherSession } = await startCheckout(buyer);
    const { key: otherKey } = await prisma.mediaItem.findUnique({ where: { id: other.printFileId } });
    fake.paidMeanwhile = otherSession.id;
    const late = await buyer.agent.post('/api/shop/checkout').send(orderBody(otherKey));
    fake.paidMeanwhile = null;
    expect(late.status).toBe(409);
    expect(await prisma.shopOrder.findUnique({ where: { id: other.id } })).toMatchObject({ printFileId: other.printFileId });
  });

  it('sends a paid order to Printful once, confirmed, and emails the buyer', async () => {
    const { session } = await startCheckout(buyer, { giftNote: 'Love, Sam' });
    sentEmails().length = 0;
    const paid = await pay(buyer, session);
    expect(paid).toMatchObject({ status: 'SENT', sendAttempts: 1, printfulStatus: 'pending', lastError: null });
    expect(paid.printfulOrderId).toBeTruthy();
    const made = printful().orders.get(paid.id);
    expect(made.body).toMatchObject({ external_id: paid.id, items: [{ variant_id: 8948, quantity: 1 }], gift: { message: 'Love, Sam' } });
    expect(made.body).not.toHaveProperty('confirm');
    expect(sentEmails().filter((e) => e.template === 'shopOrderEmail').map((e) => [e.to, e.context.heading])).toEqual([[buyer.email, 'Thank you for your order']]);

    // Stripe sending it again (a new event id, the same session) changes nothing
    await pay(buyer, session);
    expect(printful().calls.filter((c) => c.name === 'createOrder')).toHaveLength(1);
    expect(data(await buyer.agent.get('/api/shop/orders')).orders[0]).toMatchObject({ id: paid.id, status: 'SENT', totalPence: UNIT + POSTAGE });
    const view = data(await buyer.agent.get(`/api/shop/orders/${paid.id}`)).order;
    expect(view).not.toHaveProperty('costPence');
    expect(view).not.toHaveProperty('printfulOrderId');
    expect((await other.agent.get(`/api/shop/orders/${paid.id}`)).status).toBe(404);
  });

  // 31 Dec 2026, the user's choice (docs/API.md "Late payments"): a bank debit's money clears days later
  describe('paid by a bank debit', () => {
    const DAY = 24 * 60 * 60 * 1000;
    const stripeSays = (buyerOf, session, type, paymentStatus) =>
      sendStripeEvent(type, {
        id: session.id,
        object: 'checkout.session',
        mode: 'payment',
        status: 'complete',
        payment_status: paymentStatus,
        payment_intent: `pi_shop_${RUN}_${session.params.metadata.shopOrderId}`,
        client_reference_id: buyerOf.user.id,
        metadata: session.params.metadata,
      });

    it('waits for its money: shown as on its way, kept from the clean-up, sent once it clears', async () => {
      const { order, session } = await startCheckout(buyer);
      expect((await stripeSays(buyer, session, 'checkout.session.completed', 'unpaid')).status).toBe(200);
      expect(await prisma.shopOrder.findUnique({ where: { id: order.id } })).toMatchObject({ status: 'DRAFT', printfulOrderId: null });
      expect(printful().orders.has(order.id)).toBe(false);
      expect(data(await buyer.agent.get('/api/shop/orders')).orders.find((o) => o.id === order.id)).toMatchObject({ status: 'PENDING' });
      expect(data(await buyer.agent.get(`/api/shop/orders/${order.id}`)).order.status).toBe('PENDING');
      // Past the drafts' 2 days, the clean-up keeps it and its picture
      await prisma.shopOrder.update({ where: { id: order.id }, data: { createdAt: new Date(Date.now() - 5 * DAY) } });
      await deleteOldShopDraftsInDB({ olderThanDays: 2 });
      expect(await prisma.shopOrder.findUnique({ where: { id: order.id } })).toMatchObject({ printFileId: order.printFileId });

      // Cleared: paid, sent to Printful, the buyer emailed
      sentEmails().length = 0;
      expect((await stripeSays(buyer, session, 'checkout.session.async_payment_succeeded', 'paid')).status).toBe(200);
      const sent = await prisma.shopOrder.findUnique({ where: { id: order.id } });
      expect(sent).toMatchObject({ status: 'SENT', paymentPendingAt: null });
      expect(printful().orders.has(order.id)).toBe(true);
      await vi.waitFor(() => expect(sentEmails().some((e) => e.template === 'shopOrderEmail' && e.context.heading === 'Thank you for your order')).toBe(true));
    });

    it('tells the buyer when it fails, and the clean-up then takes the order', async () => {
      const { order, session } = await startCheckout(buyer);
      await stripeSays(buyer, session, 'checkout.session.completed', 'unpaid');
      sentEmails().length = 0;
      expect((await stripeSays(buyer, session, 'checkout.session.async_payment_failed', 'unpaid')).status).toBe(200);
      expect(await prisma.shopOrder.findUnique({ where: { id: order.id } })).toMatchObject({ status: 'DRAFT', paymentPendingAt: null });
      await vi.waitFor(() => expect(sentEmails().some((e) => e.template === 'shopOrderEmail')).toBe(true));
      const email = sentEmails().find((e) => e.template === 'shopOrderEmail');
      expect(email).toMatchObject({ to: buyer.email, context: { heading: 'Your payment didn’t go through', orderUrl: null, claimsDays: null, addressLines: [] } });
      expect(email.context.shopUrl).toMatch(/\/shop$/);
      expect(data(await buyer.agent.get('/api/shop/orders')).orders.some((o) => o.id === order.id)).toBe(false);

      await prisma.shopOrder.update({ where: { id: order.id }, data: { createdAt: new Date(Date.now() - 5 * DAY) } });
      await deleteOldShopDraftsInDB({ olderThanDays: 2 });
      expect(await prisma.shopOrder.count({ where: { id: order.id } })).toBe(0);
    });
  });

  it('sends a test card’s order to Printful as a draft, never printed', async () => {
    delete process.env.SHOP_PRINT_TEST_ORDERS;
    try {
      const { session } = await startCheckout(buyer);
      const sent = await pay(buyer, session);
      expect(sent).toMatchObject({ status: 'SENT', printfulStatus: 'draft', lastError: null });
      expect(printful().orders.get(sent.id)).toMatchObject({ status: 'draft', confirmed: false });
      // An admin's "Send to Printful" never confirms it either
      expect((await admin.agent.post(`/api/users/admin/shop-orders/${sent.id}/send`)).status).toBe(409);
      expect(printful().calls.some((c) => c.name === 'confirmOrder')).toBe(false);
    } finally {
      process.env.SHOP_PRINT_TEST_ORDERS = 'true';
    }
  });

  it('hears from Printful when it’s posted, only with the right token', async () => {
    const { session } = await startCheckout(buyer);
    const sent = await pay(buyer, session);
    const posted = {
      type: 'package_shipped',
      data: { order: { id: Number(sent.printfulOrderId), external_id: sent.id, status: 'fulfilled' }, shipment: { tracking_number: 'RN1GB', tracking_url: 'https://track.test/RN1GB', carrier: 'Royal Mail' } },
    };
    expect((await sendPrintfulEvent(posted, 'wrong')).status).toBe(404);
    expect((await prisma.shopOrder.findUnique({ where: { id: sent.id } })).status).toBe('SENT');

    sentEmails().length = 0;
    const res = await sendPrintfulEvent(posted);
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ received: true, applied: true });
    const shipped = await prisma.shopOrder.findUnique({ where: { id: sent.id } });
    expect(shipped).toMatchObject({ status: 'SHIPPED', trackingNumber: 'RN1GB', trackingUrl: 'https://track.test/RN1GB', carrier: 'Royal Mail' });
    expect(shipped.endedAt).toBeTruthy();
    expect(sentEmails().find((e) => e.template === 'shopOrderEmail').context).toMatchObject({ heading: 'It’s on its way', trackingUrl: 'https://track.test/RN1GB' });

    // News for an order under another of Printful's ids is ignored
    const wrongId = { ...posted, data: { ...posted.data, order: { ...posted.data.order, id: 1 } } };
    expect(data(await sendPrintfulEvent(wrongId)).applied).toBe(false);
  });

  it('keeps a paid order Printful leaves as a draft, tells the admins, and an admin sends it again', async () => {
    printful().keepDraft = true;
    const { session } = await startCheckout(buyer);
    sentEmails().length = 0;
    const stuck = await pay(buyer, session);
    expect(stuck.status).toBe('PAID');
    expect(stuck.lastError).toContain('draft');
    expect(sentEmails().some((e) => e.kind === 'alert' && e.to === admin.email && e.template === 'shopAlertEmail')).toBe(true);

    expect((await buyer.agent.post(`/api/users/admin/shop-orders/${stuck.id}/send`)).status).toBe(403);
    printful().keepDraft = false;
    const res = await admin.agent.post(`/api/users/admin/shop-orders/${stuck.id}/send`);
    expect(res.status).toBe(200);
    expect(data(res)).toMatchObject({ sent: true, order: { status: 'SENT', sendAttempts: 2 } });
    // The draft Printful kept is confirmed, never a second order
    expect(printful().calls.filter((c) => c.name === 'createOrder')).toHaveLength(1);
    expect(printful().calls.some((c) => c.name === 'confirmOrder')).toBe(true);
    expect((await admin.agent.post(`/api/users/admin/shop-orders/${stuck.id}/send`)).status).toBe(409);
  });

  it('lists the orders for the admins, with the buyer and what’s left', async () => {
    const { session } = await startCheckout(buyer);
    const sent = await pay(buyer, session);
    const res = await admin.agent.get('/api/users/admin/shop-orders');
    expect(res.status).toBe(200);
    const row = data(res).orders.find((o) => o.id === sent.id);
    expect(row).toMatchObject({ buyer: { id: buyer.user.id, email: buyer.email }, costPence: 1620, printfulOrderId: sent.printfulOrderId });
    expect(row.profitPence).toBeGreaterThan(0);
    expect(data(res).counts.SENT).toBeGreaterThan(0);
    expect(data(res).orders.some((o) => o.status === 'DRAFT')).toBe(false);
    expect((await buyer.agent.get('/api/users/admin/shop-orders')).status).toBe(403);
  });

  it('refunds an order: Printful stopped first, Stripe refunds, the buyer told once', async () => {
    const { session } = await startCheckout(buyer);
    const sent = await pay(buyer, session);
    sentEmails().length = 0;
    const res = await admin.agent.post(`/api/users/admin/shop-orders/${sent.id}/refund`);
    expect(res.status).toBe(200);
    expect(data(res)).toMatchObject({ printfulStopped: true, order: { status: 'REFUNDED' } });
    expect(fake.refunds.at(-1)).toEqual({ params: { payment_intent: sent.stripePaymentIntentId }, options: { idempotencyKey: `shop-refund-${sent.id}` } });
    expect(printful().orders.get(sent.id).status).toBe('canceled');

    // Stripe's own refund notice afterwards changes nothing more
    await sendStripeEvent('charge.refunded', { object: 'charge', refunded: true, payment_intent: sent.stripePaymentIntentId });
    expect(sentEmails().filter((e) => e.template === 'shopOrderEmail').map((e) => e.context.heading)).toEqual(['Your order was refunded']);
    expect((await admin.agent.post(`/api/users/admin/shop-orders/${sent.id}/refund`)).status).toBe(409);
  });

  it('refunds even when Printful has started printing, saying so', async () => {
    const { session } = await startCheckout(buyer);
    const sent = await pay(buyer, session);
    printful().inProduction = true;
    const res = await admin.agent.post(`/api/users/admin/shop-orders/${sent.id}/refund`);
    expect(data(res)).toMatchObject({ printfulStopped: false, printfulNote: 'This order can not be cancelled', order: { status: 'REFUNDED' } });
  });

  it('marks an order refunded from Stripe’s dashboard, and stops it at Printful', async () => {
    const { session } = await startCheckout(buyer);
    const sent = await pay(buyer, session);
    await stripeRefunded(sent);
    expect((await prisma.shopOrder.findUnique({ where: { id: sent.id } })).status).toBe('REFUNDED');
    // 1 Jan 2027, the bug hunt: it went on being printed and posted, and charged to the store
    expect(printful().orders.get(sent.id).status).toBe('canceled');
  });

  // 1 Jan 2027, the bug hunt
  describe('refunds Printful may still print', () => {
    /** A paid order whose send to Printful failed, so marked not sent. -> its row */
    async function notSent() {
      printful().failCreate = 'The operation was aborted due to timeout';
      const { session } = await startCheckout(buyer);
      const stuck = await pay(buyer, session);
      printful().failCreate = null;
      expect(stuck).toMatchObject({ status: 'PAID', printfulOrderId: null });
      return stuck;
    }

    it('tells the admins when a refund in Stripe’s dashboard comes too late to stop the print', async () => {
      const { session } = await startCheckout(buyer);
      const printing = await pay(buyer, session);
      printful().inProduction = true;
      sentEmails().length = 0;
      expect((await stripeRefunded(printing)).status).toBe(200);
      expect((await prisma.shopOrder.findUnique({ where: { id: printing.id } })).status).toBe('REFUNDED');
      expect(alertsAbout(printing.id).map((e) => [e.to, e.context.heading])).toContainEqual([admin.email, 'A refunded order couldn’t be stopped at Printful']);
      expect(alertsAbout(printing.id)[0].context.lines[0]).toBe('Printful said: This order can not be cancelled');
    });

    it('stops an order Printful made on a try that timed out, though it shows as not sent', async () => {
      const stuck = await notSent();
      // Printful made it all the same, after the wait ran out
      printful().orders.set(stuck.id, { id: '424242', status: 'pending', confirmed: true });
      const res = await admin.agent.post(`/api/users/admin/shop-orders/${stuck.id}/refund`);
      expect(res.status).toBe(200);
      expect(data(res)).toMatchObject({ printfulStopped: true, order: { status: 'REFUNDED' } });
      expect(printful().orders.get(stuck.id).status).toBe('canceled');
    });

    it('won’t refund an order while it’s being sent to Printful', async () => {
      const stuck = await notSent();
      await prisma.shopOrder.update({ where: { id: stuck.id }, data: { sendLockedUntil: new Date(Date.now() + 60_000) } });
      const refunds = fake.refunds.length;
      const res = await admin.agent.post(`/api/users/admin/shop-orders/${stuck.id}/refund`);
      expect(res.status).toBe(409);
      expect(res.body.message).toBe('That order is being sent to the printer right now. Please try again in a minute.');
      expect(fake.refunds).toHaveLength(refunds);
      await prisma.shopOrder.update({ where: { id: stuck.id }, data: { sendLockedUntil: null } });
    });

    it('stops an order Printful made while it was being refunded', async () => {
      const stuck = await notSent();
      // Refunded in Stripe's dashboard in the moment Printful was making it
      printful().onCreate = () => prisma.shopOrder.update({ where: { id: stuck.id }, data: { status: 'REFUNDED', refundedAt: new Date() } });
      const res = await admin.agent.post(`/api/users/admin/shop-orders/${stuck.id}/send`);
      printful().onCreate = null;
      expect(data(res)).toMatchObject({ sent: false });
      expect(printful().orders.get(stuck.id).status).toBe('canceled');
      expect(await prisma.shopOrder.findUnique({ where: { id: stuck.id } })).toMatchObject({ status: 'REFUNDED', printfulOrderId: null });
    });
  });

  // 1 Jan 2027, the user's choice: the admins only
  it('tells the admins when a parcel comes back to Printful, the order kept as it was', async () => {
    const { session } = await startCheckout(buyer);
    const sent = await pay(buyer, session);
    const order = { id: Number(sent.printfulOrderId), external_id: sent.id, status: 'fulfilled' };
    await sendPrintfulEvent({ type: 'package_shipped', data: { order, shipment: { tracking_number: 'RN2GB', tracking_url: 'https://track.test/RN2GB', carrier: 'Royal Mail' } } });
    sentEmails().length = 0;
    const res = await sendPrintfulEvent({ type: 'package_returned', data: { order, reason: 'Address not known' } });
    expect(data(res)).toEqual({ received: true, applied: true });
    expect(await prisma.shopOrder.findUnique({ where: { id: sent.id } })).toMatchObject({ status: 'SHIPPED', printfulStatus: 'returned', lastError: 'Address not known', trackingNumber: 'RN2GB' });
    const [alert] = alertsAbout(sent.id);
    expect(alert).toMatchObject({ to: admin.email, context: { heading: 'A parcel came back to Printful' } });
    expect(alert.context.lines[0]).toBe('Printful said: Address not known');
    expect(sentEmails().some((e) => e.template === 'shopOrderEmail')).toBe(false);
    // Never for an order that isn't with Printful
    expect(data(await sendPrintfulEvent({ type: 'package_returned', data: { order: { ...order, id: 1 } } })).applied).toBe(false);
  });

  // 1 Jan 2027, the bug hunt: a page left open for hours kept sending the same old picture
  it('asks for a print file too old or gone to be made again, and refuses one already paid for', async () => {
    const old = await uploadPrintFile(buyer.agent);
    await prisma.mediaItem.update({ where: { key: old }, data: { createdAt: new Date(Date.now() - 7 * 60 * 60 * 1000) } });
    const tooOld = await buyer.agent.post('/api/shop/quote').send(orderBody(old));
    expect(tooOld.status).toBe(400);
    expect(tooOld.body).toMatchObject({ field: 'printFileKey', message: 'That picture was made a while ago. Please make it again.' });

    const gone = await uploadPrintFile(buyer.agent, { put: false });
    const missing = await buyer.agent.post('/api/shop/checkout').send(orderBody(gone));
    expect(missing.status).toBe(400);
    expect(missing.body).toMatchObject({ field: 'printFileKey', message: 'That picture upload isn\'t valid. Please make it again.' });

    // Paid for (the page come back to after paying): never made again and ordered twice
    const { session } = await startCheckout(buyer);
    const paid = await pay(buyer, session);
    const { key } = await prisma.mediaItem.findUnique({ where: { id: paid.printFileId } });
    const again = await buyer.agent.post('/api/shop/checkout').send(orderBody(key));
    expect(again.status).toBe(409);
    expect(again.body.message).toBe("This print is paid for already. You'll find it under Your orders.");
    expect(again.body.field).toBeUndefined();
  });

  // 1 Jan 2027, the bug hunt: Pay pressed in two tabs at once opened two pages, one with nothing to print
  describe('the same picture’s Checkout started twice at once', () => {
    const BUSY = "This print's payment page is being opened somewhere else, in another tab or window. Please finish it there, or try again in a minute.";

    it('waits for a Checkout still opening, then takes the picture from one that never did', async () => {
      const { order: first } = await startCheckout(buyer);
      const { key } = await prisma.mediaItem.findUnique({ where: { id: first.printFileId } });
      // Its Checkout not made yet
      await prisma.shopOrder.update({ where: { id: first.id }, data: { stripeSessionId: null } });
      const made = fake.sessions.length;
      const busy = await buyer.agent.post('/api/shop/checkout').send(orderBody(key));
      expect(busy.status).toBe(409);
      expect(busy.body.message).toBe(BUSY);
      expect(fake.sessions).toHaveLength(made);
      expect(await prisma.shopOrder.findUnique({ where: { id: first.id } })).toMatchObject({ printFileId: first.printFileId });

      // A few minutes on, it never opened: the picture is the new one's
      await prisma.shopOrder.update({ where: { id: first.id }, data: { createdAt: new Date(Date.now() - 3 * 60 * 1000) } });
      const taken = await buyer.agent.post('/api/shop/checkout').send(orderBody(key));
      expect(taken.status).toBe(200);
      orderIds.push(data(taken).orderId);
      expect(await prisma.shopOrder.findUnique({ where: { id: first.id } })).toMatchObject({ printFileId: null });
    });

    it('never takes the picture from a Checkout other than the one just closed', async () => {
      const { order: first, session } = await startCheckout(buyer);
      const file = { mediaId: first.printFileId, bytes: FILE.bytes, contentType: FILE.contentType };
      const order = { productKey: 'poster', variantId: 8948, quantity: 1, layout: null, recipient: ADDRESS, giftNote: null, currency: 'gbp', unitPence: UNIT, itemsPence: UNIT, postagePence: POSTAGE, totalPence: UNIT + POSTAGE, costPence: 1620 };
      expect(await createShopOrderInDB({ userId: buyer.user.id, order, file, checkedSessionId: 'cs_another' })).toEqual({ refused: 'busy' });
      const moved = await createShopOrderInDB({ userId: buyer.user.id, order, file, checkedSessionId: session.id });
      orderIds.push(moved.order.id);
      expect(moved.order.printFileId).toBe(first.printFileId);
    });

    it('opens one page only that has the picture, whichever comes first', async () => {
      const key = await uploadPrintFile(buyer.agent);
      const replies = await Promise.all([1, 2].map(() => buyer.agent.post('/api/shop/checkout').send(orderBody(key))));
      const opened = replies.filter((r) => r.status === 200);
      expect(opened.length).toBeGreaterThanOrEqual(1);
      for (const r of replies.filter((reply) => reply.status !== 200)) expect(r.body.message).toBe(BUSY);
      for (const r of opened) {
        orderIds.push(data(r).orderId);
        const row = await prisma.shopOrder.findUnique({ where: { id: data(r).orderId } });
        // Each page still open has its picture; one without was closed
        if (!fake.expired.includes(row.stripeSessionId)) expect(row.printFileId).toBeTruthy();
      }
    });
  });

  it('is in "Your data", without the picture', async () => {
    const res = await buyer.agent.get('/api/users/export');
    expect(res.status).toBe(200);
    const orders = data(res).shopOrders;
    expect(orders.length).toBeGreaterThan(0);
    expect(orders.every((o) => !('printFileId' in o) && !('costPence' in o))).toBe(true);
  });

  describe('the daily clean-up', () => {
    it('sends a paid order Printful doesn’t have yet', async () => {
      printful().failCreate = 'Printful is down';
      const { session } = await startCheckout(buyer);
      const stuck = await pay(buyer, session);
      expect(stuck.status).toBe('PAID');
      printful().failCreate = null;
      await prisma.shopOrder.update({ where: { id: stuck.id }, data: { paidAt: new Date(Date.now() - 20 * 60 * 1000) } });
      expect((await resendPaidShopOrders()).count).toBeGreaterThanOrEqual(1);
      expect((await prisma.shopOrder.findUnique({ where: { id: stuck.id } })).status).toBe('SENT');
    });

    // 1 Jan 2027, the user's choice: nobody left paid for and waiting
    it('refunds a paid order after the last try once Printful surely won’t print it, telling the buyer and the admins', async () => {
      printful().failCreate = 'The file can’t be printed';
      const { session } = await startCheckout(buyer);
      const stuck = await pay(buyer, session);
      await prisma.shopOrder.update({ where: { id: stuck.id }, data: { paidAt: new Date(Date.now() - 20 * 60 * 1000), sendAttempts: SHOP_SEND_TRIES - 1 } });
      sentEmails().length = 0;
      await resendPaidShopOrders();
      printful().failCreate = null;
      expect(await prisma.shopOrder.findUnique({ where: { id: stuck.id } })).toMatchObject({ status: 'REFUNDED', sendAttempts: SHOP_SEND_TRIES });
      expect(fake.refunds.at(-1)).toEqual({ params: { payment_intent: stuck.stripePaymentIntentId }, options: { idempotencyKey: `shop-refund-${stuck.id}` } });
      expect(alertsAbout(stuck.id).map((e) => e.context.heading)).toEqual(['A paid order was refunded as Printful couldn’t take it']);
      await vi.waitFor(() => expect(sentEmails().some((e) => e.template === 'shopOrderEmail' && e.to === buyer.email)).toBe(true));
      const email = sentEmails().find((e) => e.template === 'shopOrderEmail' && e.to === buyer.email);
      expect(email.context).toMatchObject({ heading: 'We couldn’t get your order printed', claimsDays: null, addressLines: [] });
      expect(email.context.intro).toContain('we’ve refunded');
      expect(email.context.shopUrl).toMatch(/\/shop$/);
    });

    it('leaves it to the admins, unrefunded, when Printful can’t say it won’t print it', async () => {
      printful().failCreate = 'Printful is down';
      const { session } = await startCheckout(buyer);
      const stuck = await pay(buyer, session);
      await prisma.shopOrder.update({ where: { id: stuck.id }, data: { paidAt: new Date(Date.now() - 20 * 60 * 1000), sendAttempts: SHOP_SEND_TRIES - 1 } });
      printful().failFind = 'Printful is down';
      const refunds = fake.refunds.length;
      sentEmails().length = 0;
      await resendPaidShopOrders();
      printful().failFind = null;
      printful().failCreate = null;
      expect(await prisma.shopOrder.findUnique({ where: { id: stuck.id } })).toMatchObject({ status: 'PAID', sendAttempts: SHOP_SEND_TRIES });
      expect(fake.refunds).toHaveLength(refunds);
      const [alert] = alertsAbout(stuck.id);
      expect(alert.context.heading).toBe('A paid order couldn’t be sent to Printful');
      expect(alert.context.lines[1]).toContain('wasn’t refunded automatically');
      // The daily retry is done with it: an admin sends or refunds it
      await resendPaidShopOrders();
      expect((await prisma.shopOrder.findUnique({ where: { id: stuck.id } })).sendAttempts).toBe(SHOP_SEND_TRIES);
    });

    it('never deletes an order’s print file as unused, and drops drafts never paid', async () => {
      const { order } = await startCheckout(buyer);
      const media = await prisma.mediaItem.findUnique({ where: { id: order.printFileId } });
      await prisma.mediaItem.update({ where: { id: media.id }, data: { createdAt: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000) } });
      const orphans = await findOrphanUploads({ cutoff: new Date(), photoCutoff: new Date(), take: 5000 });
      expect(orphans.map((o) => o.id)).not.toContain(media.id);

      await prisma.shopOrder.update({ where: { id: order.id }, data: { createdAt: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000) } });
      expect(await deleteOldShopDraftsInDB({ olderThanDays: 2 })).toBeGreaterThanOrEqual(1);
      expect(await prisma.shopOrder.findUnique({ where: { id: order.id } })).toBeNull();
      const after = await findOrphanUploads({ cutoff: new Date(), photoCutoff: new Date(), take: 5000 });
      expect(after.map((o) => o.id)).toContain(media.id);
    });

    it('lets go of a finished order’s address, note and picture after the claims window', async () => {
      const { session } = await startCheckout(buyer, { giftNote: 'Hello' });
      const sent = await pay(buyer, session);
      await prisma.shopOrder.update({ where: { id: sent.id }, data: { status: 'SHIPPED', endedAt: new Date(Date.now() - 61 * 24 * 60 * 60 * 1000) } });
      expect(await forgetFinishedShopOrdersInDB({ olderThanDays: 60 })).toBeGreaterThanOrEqual(1);
      expect(await prisma.shopOrder.findUnique({ where: { id: sent.id } })).toMatchObject({ recipient: null, giftNote: null, printFileId: null, totalPence: UNIT + POSTAGE });
    });

    // 1 Jan 2027, the bug hunt: the admin overview always showed 0 for it
    it('counts the orders it sent in the run’s totals, which the admin overview shows', async () => {
      printful().failCreate = 'Printful is down';
      const { session } = await startCheckout(buyer);
      const stuck = await pay(buyer, session);
      printful().failCreate = null;
      await prisma.shopOrder.update({ where: { id: stuck.id }, data: { paidAt: new Date(Date.now() - 20 * 60 * 1000) } });
      process.env.CRON_SECRET = 'shop-cleanup-cron-secret';
      const res = await anon().get('/api/media-services/cron/cleanup-orphans').set('Authorization', 'Bearer shop-cleanup-cron-secret');
      expect(res.status).toBe(200);
      expect((await prisma.shopOrder.findUnique({ where: { id: stuck.id } })).status).toBe('SENT');
      const run = await prisma.appEvent.findFirst({ where: { domain: 'cron', action: 'cron:cleanup' }, orderBy: { createdAt: 'desc' } });
      expect(run.metadata.summary.shopOrdersResent).toBeGreaterThanOrEqual(1);
    });
  });
});
