// Gifts (docs/API.md "Gifts"): a year of a plan bought with a one-off Checkout (a fake Stripe
// client; the webhook's signatures are the real SDK's), made usable by the webhook, shown on
// its page to anyone with the code, redeemed once for a membership, stopped by a refund.
import request from 'supertest';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';

// `subscriptions`: the free trials a gift ends (2 Jan 2027, the browser test run's finding 54), by id
const fake = vi.hoisted(() => ({ sessions: [], next: 1, subscriptions: new Map(), calls: [], cancelFails: false }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  const missing = (id) => Object.assign(new Error(`No such subscription: '${id}'`), { code: 'resource_missing' });
  class FakeStripe {
    constructor() {
      this.subscriptions = {
        retrieve: async (id) => {
          fake.calls.push({ name: 'retrieve', id });
          if (!fake.subscriptions.has(id)) throw missing(id);
          return fake.subscriptions.get(id);
        },
        cancel: async (id) => {
          fake.calls.push({ name: 'cancel', id });
          if (fake.cancelFails) throw Object.assign(new Error('An error occurred with our connection to Stripe.'), { type: 'StripeConnectionError' });
          if (!fake.subscriptions.has(id)) throw missing(id);
          const ended = { ...fake.subscriptions.get(id), status: 'canceled' };
          fake.subscriptions.set(id, ended);
          return ended;
        },
        // Items with `deleted` go; a changed one takes its new price
        update: async (id, params) => {
          fake.calls.push({ name: 'update', id, params });
          const sub = fake.subscriptions.get(id);
          let items = sub.items.data;
          for (const change of params.items ?? []) {
            items = change.deleted ? items.filter((item) => item.id !== change.id) : items.map((item) => (item.id === change.id ? { ...item, price: { id: change.price ?? item.price.id } } : item));
          }
          const updated = { ...sub, items: { data: items } };
          fake.subscriptions.set(id, updated);
          return updated;
        },
      };
      this.customers = { create: async (params) => ({ id: `cus_gift_${fake.next++}`, ...params }) };
      this.checkout = {
        sessions: {
          create: async (params) => {
            const session = { id: `cs_gift_${fake.next++}`, url: 'https://checkout.stripe.test/c/pay/cs_gift', params };
            fake.sessions.push(session);
            return session;
          },
        },
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_it_gifts';
// The plans' and extra maps' price ids (placeholders), so a trial's lines are told apart
const PRICES = {
  STRIPE_PRICE_REGULAR_MONTH: 'price_gift_regular_month',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_gift_premium_month',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_gift_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_gift_premium_extra_month',
};
Object.assign(process.env, PRICES, { STRIPE_SECRET_KEY: 'sk_test_it_gifts', STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET });

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, data, givePlan, prisma, sentEmails, signUp } = await import('./helpers.js');
const { deleteUnpaidGiftsInDB } = await import('../../src/domain/gifts.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const eventIds = [];
let counter = 0;
const giftIds = [];

afterAll(async () => {
  await prisma.giftCode.deleteMany({ where: { id: { in: giftIds } } });
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await cleanUp();
});

async function sendEvent(type, object) {
  const id = `evt_gift_${RUN}_${++counter}`;
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  return request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
}

/** Buy a gift and have Stripe say it's paid. -> the gift's row */
async function buyGift(buyer, { plan = 'PREMIUM', toName = 'Jo', message = 'Happy Christmas!' } = {}) {
  const res = await buyer.agent.post('/api/billing/gift-checkout').send({ plan, toName, message });
  expect(res.status).toBe(200);
  const session = fake.sessions.at(-1);
  const gift = await prisma.giftCode.findUnique({ where: { id: session.params.metadata.giftId } });
  giftIds.push(gift.id);
  const paid = await sendEvent('checkout.session.completed', {
    id: session.id,
    object: 'checkout.session',
    mode: 'payment',
    payment_status: 'paid',
    payment_intent: `pi_gift_${RUN}_${gift.id}`,
    client_reference_id: buyer.user.id,
    metadata: { userId: buyer.user.id, giftId: gift.id },
  });
  expect(paid.status).toBe(200);
  return prisma.giftCode.findUnique({ where: { id: gift.id } });
}

const show = (code) => `${code.slice(0, 4)}-${code.slice(4, 8)}-${code.slice(8)}`;
const DAY = 24 * 60 * 60 * 1000;

/** Start a gift's Checkout. -> `{ giftId, event(type, paymentStatus) }`, Stripe's word on it */
async function startGift(buyer, plan = 'REGULAR') {
  const res = await buyer.agent.post('/api/billing/gift-checkout').send({ plan, toName: 'Sam' });
  expect(res.status).toBe(200);
  const session = fake.sessions.at(-1);
  const { giftId } = session.params.metadata;
  giftIds.push(giftId);
  const event = (type, paymentStatus) =>
    sendEvent(type, {
      id: session.id,
      object: 'checkout.session',
      mode: 'payment',
      status: 'complete',
      payment_status: paymentStatus,
      payment_intent: `pi_gift_${RUN}_${giftId}`,
      client_reference_id: buyer.user.id,
      metadata: { userId: buyer.user.id, giftId },
    });
  return { giftId, event };
}

describe('gifts', () => {
  let buyer;
  let jo;
  let unverified;

  beforeAll(async () => {
    [buyer, jo] = await Promise.all([signUp('GiftBuyer'), signUp('GiftJo')]);
    unverified = await signUp('GiftUnverified', { verified: false });
  });

  it('offers a year of Business or First Class at the yearly price', async () => {
    const res = await buyer.agent.get('/api/gifts');
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({
      offers: [
        { plan: 'REGULAR', name: 'Business', months: 12, pence: 4799, currency: 'GBP' },
        { plan: 'PREMIUM', name: 'First Class', months: 12, pence: 6399, currency: 'GBP' },
      ],
      gifts: [],
      paymentsEnabled: true,
    });
  });

  it('starts a one-off Checkout, and refuses a bad order', async () => {
    expect((await buyer.agent.post('/api/billing/gift-checkout').send({ plan: 'FREE' })).status).toBe(400);
    expect((await buyer.agent.post('/api/billing/gift-checkout').send({ plan: 'REGULAR', message: 'x'.repeat(301) })).status).toBe(400);
    expect((await unverified.agent.post('/api/billing/gift-checkout').send({ plan: 'REGULAR' })).status).toBe(403);

    const res = await buyer.agent.post('/api/billing/gift-checkout').send({ plan: 'REGULAR', toName: '<b>Sam</b>' });
    expect(data(res)).toEqual({ url: 'https://checkout.stripe.test/c/pay/cs_gift' });
    const { params } = fake.sessions.at(-1);
    expect(params).toMatchObject({
      mode: 'payment',
      line_items: [{ quantity: 1, price_data: { currency: 'gbp', unit_amount: 4799, product_data: { name: 'A year of Business, a gift' } } }],
      client_reference_id: buyer.user.id,
    });
    // Only ids go to Stripe
    expect(Object.keys(params.metadata).sort()).toEqual(['giftId', 'userId']);
    const gift = await prisma.giftCode.findUnique({ where: { id: params.metadata.giftId } });
    giftIds.push(gift.id);
    expect(gift).toMatchObject({ plan: 'REGULAR', months: 12, amountPence: 4799, currency: 'gbp', toName: 'Sam', paidAt: null });
    // Unpaid: not listed, and its page doesn't exist
    expect(data(await buyer.agent.get('/api/gifts')).gifts).toEqual([]);
    expect((await anon().get(`/api/gifts/${gift.code}`)).status).toBe(404);
    // The daily clean-up removes it once it's old
    await prisma.giftCode.update({ where: { id: gift.id }, data: { createdAt: new Date(Date.now() - 3 * 24 * 3600 * 1000) } });
    await deleteUnpaidGiftsInDB(new Date(Date.now() - 2 * 24 * 3600 * 1000));
    expect(await prisma.giftCode.findUnique({ where: { id: gift.id } })).toBeNull();
  });

  // Prices in each visitor's currency (docs/API.md "Prices in your currency"; job 5)
  it('offers and charges a gift in the buyer’s currency', async () => {
    expect(data(await buyer.agent.get('/api/gifts?currency=USD')).offers.map((offer) => [offer.pence, offer.currency])).toEqual([
      [5999, 'USD'],
      [7999, 'USD'],
    ]);
    await buyer.agent.post('/api/billing/gift-checkout').send({ plan: 'PREMIUM', currency: 'AUD' });
    const { params } = fake.sessions.at(-1);
    expect(params.line_items).toEqual([{ quantity: 1, price_data: { currency: 'aud', unit_amount: 11999, product_data: { name: 'A year of First Class, a gift' } } }]);
    const gift = await prisma.giftCode.findUnique({ where: { id: params.metadata.giftId } });
    giftIds.push(gift.id);
    expect(gift).toMatchObject({ amountPence: 11999, currency: 'aud' });
  });

  it('is usable once paid, emails the buyer its code, and shows on its page', async () => {
    const gift = await buyGift(buyer);
    expect(gift.paidAt).not.toBeNull();
    await vi.waitFor(() => expect(sentEmails().some((e) => e.template === 'giftEmail' && e.context.code === show(gift.code))).toBe(true));
    const email = sentEmails().find((e) => e.template === 'giftEmail' && e.context.code === show(gift.code));
    expect(email).toMatchObject({ to: buyer.email, subject: 'Your gift of First Class is ready', context: { toName: 'Jo', message: 'Happy Christmas!' } });
    expect(email.context.giftUrl).toMatch(new RegExp(`/gift/${show(gift.code)}$`));

    const mine = data(await buyer.agent.get('/api/gifts')).gifts;
    expect(mine[0]).toMatchObject({ code: show(gift.code), plan: 'PREMIUM', planName: 'First Class', status: 'READY', toName: 'Jo' });

    // Anyone with the code, signed in or not, in any case or spacing: never the buyer's address
    const page = await anon().get(`/api/gifts/${show(gift.code).toLowerCase()}`);
    expect(page.status).toBe(200);
    expect(data(page).gift).toEqual({
      code: show(gift.code),
      plan: 'PREMIUM',
      planName: 'First Class',
      months: 12,
      toName: 'Jo',
      message: 'Happy Christmas!',
      fromName: buyer.user.name,
      status: 'READY',
    });
    expect(JSON.stringify(data(page))).not.toContain(buyer.email);
  });

  // 31 Dec 2026, the user's choice (docs/API.md "Late payments"): a bank debit's money clears days later
  it('waits for a bank debit’s money: listed with no code, kept from the clean-up, made once it clears', async () => {
    const { giftId, event } = await startGift(buyer);
    expect((await event('checkout.session.completed', 'unpaid')).status).toBe(200);
    const pending = await prisma.giftCode.findUnique({ where: { id: giftId } });
    expect(pending.paidAt).toBeNull();
    expect(pending.paymentPendingAt).not.toBeNull();
    expect(data(await buyer.agent.get('/api/gifts')).gifts.find((g) => g.id === giftId)).toMatchObject({ status: 'PENDING', code: null });
    // Its code works nowhere until then
    expect((await anon().get(`/api/gifts/${show(pending.code)}`)).status).toBe(404);
    // Past the unpaid gifts' 2 days, the clean-up keeps it
    await prisma.giftCode.update({ where: { id: giftId }, data: { createdAt: new Date(Date.now() - 5 * DAY) } });
    await deleteUnpaidGiftsInDB(new Date(Date.now() - 2 * DAY), new Date(Date.now() - 30 * DAY));
    expect(await prisma.giftCode.count({ where: { id: giftId } })).toBe(1);

    // Cleared: made, and its code emailed
    expect((await event('checkout.session.async_payment_succeeded', 'paid')).status).toBe(200);
    const made = await prisma.giftCode.findUnique({ where: { id: giftId } });
    expect(made.paidAt).not.toBeNull();
    expect(made.paymentPendingAt).toBeNull();
    await vi.waitFor(() => expect(sentEmails().some((e) => e.template === 'giftEmail' && e.context.code === show(made.code))).toBe(true));
    expect(data(await buyer.agent.get('/api/gifts')).gifts.find((g) => g.id === giftId)).toMatchObject({ status: 'READY', code: show(made.code) });
    expect((await anon().get(`/api/gifts/${show(made.code)}`)).status).toBe(200);
  });

  it('tells the buyer when a bank debit fails, and the clean-up then takes the gift', async () => {
    const { giftId, event } = await startGift(buyer, 'PREMIUM');
    await event('checkout.session.completed', 'unpaid');
    expect((await event('checkout.session.async_payment_failed', 'unpaid')).status).toBe(200);
    expect(await prisma.giftCode.findUnique({ where: { id: giftId } })).toMatchObject({ paidAt: null, paymentPendingAt: null });
    await vi.waitFor(() => expect(sentEmails().some((e) => e.template === 'giftPaymentFailedEmail' && e.to === buyer.email)).toBe(true));
    const email = sentEmails().find((e) => e.template === 'giftPaymentFailedEmail' && e.to === buyer.email);
    expect(email).toMatchObject({ subject: 'Your payment for a gift didn’t go through', context: { giftName: 'A year of First Class' } });
    expect(email.context.giftsUrl).toMatch(/\/gifts$/);
    expect(data(await buyer.agent.get('/api/gifts')).gifts.some((g) => g.id === giftId)).toBe(false);
    // Stripe saying so again tells no one twice
    const sent = sentEmails().filter((e) => e.template === 'giftPaymentFailedEmail').length;
    await event('checkout.session.async_payment_failed', 'unpaid');
    expect(sentEmails().filter((e) => e.template === 'giftPaymentFailedEmail')).toHaveLength(sent);

    await prisma.giftCode.update({ where: { id: giftId }, data: { createdAt: new Date(Date.now() - 5 * DAY) } });
    await deleteUnpaidGiftsInDB(new Date(Date.now() - 2 * DAY), new Date(Date.now() - 30 * DAY));
    expect(await prisma.giftCode.count({ where: { id: giftId } })).toBe(0);
  });

  it('is redeemed once, for a year of its plan', async () => {
    const gift = await buyGift(buyer);
    expect((await unverified.agent.post('/api/gifts/redeem').send({ code: gift.code })).status).toBe(403);
    expect((await jo.agent.post('/api/gifts/redeem').send({ code: 'ZZZZ-ZZZZ-ZZZZ' })).status).toBe(404);

    const res = await jo.agent.post('/api/gifts/redeem').send({ code: show(gift.code) });
    expect(res.status).toBe(200);
    const { grant } = data(res);
    expect(grant).toMatchObject({ plan: 'PREMIUM', planName: 'First Class' });
    const months = (new Date(grant.endsAt).getUTCFullYear() - new Date(grant.startsAt).getUTCFullYear()) * 12 + new Date(grant.endsAt).getUTCMonth() - new Date(grant.startsAt).getUTCMonth();
    expect(months).toBe(12);
    expect(data(await jo.agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY' });

    expect((await jo.agent.post('/api/gifts/redeem').send({ code: gift.code })).status).toBe(409);
    expect((await buyer.agent.post('/api/gifts/redeem').send({ code: gift.code })).status).toBe(409);
    expect(data(await anon().get(`/api/gifts/${gift.code}`)).gift.status).toBe('REDEEMED');
    expect(data(await buyer.agent.get('/api/gifts')).gifts.find((g) => g.id === gift.id).status).toBe('REDEEMED');
  });

  it('a second gift of the same plan starts when the first ends', async () => {
    const sam = await signUp('GiftSam');
    const [first, second] = [await buyGift(buyer, { plan: 'REGULAR' }), await buyGift(buyer, { plan: 'REGULAR' })];
    const a = data(await sam.agent.post('/api/gifts/redeem').send({ code: first.code })).grant;
    const b = data(await sam.agent.post('/api/gifts/redeem').send({ code: second.code })).grant;
    expect(b.startsAt).toBe(a.endsAt);
  });

  it('is refused by someone who already pays for that plan or better', async () => {
    const payer = await signUp('GiftPayer');
    await givePlan(payer.user.id, { plan: 'PREMIUM' });
    const business = await buyGift(buyer, { plan: 'REGULAR' });
    expect((await payer.agent.post('/api/gifts/redeem').send({ code: business.code })).status).toBe(409);
    // Still there for someone else
    expect(data(await anon().get(`/api/gifts/${business.code}`)).gift.status).toBe('READY');

    // On Business, a gift of First Class is fine
    const smaller = await signUp('GiftSmaller');
    await givePlan(smaller.user.id, { plan: 'REGULAR' });
    const first = await buyGift(buyer, { plan: 'PREMIUM' });
    expect((await smaller.agent.post('/api/gifts/redeem').send({ code: first.code })).status).toBe(200);
  });

  it('stops working when its payment is refunded before it’s redeemed', async () => {
    const gift = await buyGift(buyer);
    expect((await sendEvent('charge.refunded', { object: 'charge', refunded: true, payment_intent: gift.stripePaymentIntentId })).status).toBe(200);
    expect(data(await anon().get(`/api/gifts/${gift.code}`)).gift.status).toBe('REFUNDED');
    const refused = await jo.agent.post('/api/gifts/redeem').send({ code: gift.code });
    expect(refused.status).toBe(409);
    // Says it was refunded, not that it was used (a page left open while it was refunded)
    expect(refused.body.message).toBe("That gift was refunded, so it can't be redeemed.");
  });

  // 2 Jan 2027, the browser test run's finding 54 (the user: "let them use a gift"): a free trial
  // isn't paying, so its gift is used, the trial ended with Stripe first so nothing is ever charged
  describe('during a free trial', () => {
    /** Someone trying `plan` (nothing paid), with `extraMaps` on the same subscription. -> them, with its id */
    async function onTrial(name, { plan = 'PREMIUM', extraMaps = 0 } = {}) {
      const person = await signUp(name);
      const row = await givePlan(person.user.id, { plan, status: 'trialing', extraMaps });
      await prisma.subscription.update({ where: { userId: person.user.id }, data: { currentPeriodEnd: new Date(Date.now() + 29 * DAY) } });
      const id = row.stripeSubscriptionId;
      const line = (suffix, price, quantity) => ({ id: `si_${id}_${suffix}`, price: { id: price }, quantity, current_period_end: Math.floor((Date.now() + 29 * DAY) / 1000) });
      const lines = [line('plan', PRICES[`STRIPE_PRICE_${plan}_MONTH`], 1), ...(extraMaps ? [line('extra', PRICES.STRIPE_PRICE_EXTRA_MAP_MONTH, extraMaps)] : [])];
      fake.subscriptions.set(id, { id, object: 'subscription', customer: row.stripeCustomerId, status: 'trialing', cancel_at_period_end: false, metadata: { userId: person.user.id }, items: { data: lines } });
      return { ...person, subscriptionId: id };
    }
    const stripeCalls = (id) => fake.calls.filter((call) => call.id === id).map((call) => call.name);

    it('asks first, then ends the trial with Stripe and gives the gift’s plan, even a lower one', async () => {
      const riley = await onTrial('GiftRiley');
      const business = await buyGift(buyer, { plan: 'REGULAR' });

      // Not yet: the trial, for the page's question, and nothing told to Stripe
      const asked = await riley.agent.post('/api/gifts/redeem').send({ code: show(business.code) });
      expect(asked.status).toBe(409);
      expect(asked.body.message).toBe("Using this gift ends your free trial now, so you won't be charged for it.");
      expect(asked.body.trial).toMatchObject({ plan: 'PREMIUM', planName: 'First Class' });
      expect(asked.body.trial.endsAt).toBeTruthy();
      expect(stripeCalls(riley.subscriptionId)).toEqual([]);
      expect(data(await anon().get(`/api/gifts/${business.code}`)).gift.status).toBe('READY');

      const res = await riley.agent.post('/api/gifts/redeem').send({ code: show(business.code), endTrial: true });
      expect(res.status).toBe(200);
      expect(data(res).grant).toMatchObject({ plan: 'REGULAR', planName: 'Business' });
      expect(stripeCalls(riley.subscriptionId)).toEqual(['cancel']);
      expect(fake.subscriptions.get(riley.subscriptionId).status).toBe('canceled');
      expect(await prisma.subscription.findUnique({ where: { userId: riley.user.id } })).toMatchObject({ status: 'canceled', plan: 'FREE' });
      expect(data(await riley.agent.get('/api/billing'))).toMatchObject({ plan: 'REGULAR', source: 'COMPLIMENTARY' });
      expect(data(await anon().get(`/api/gifts/${business.code}`)).gift.status).toBe('REDEEMED');
    });

    it('never tells someone trying a plan to keep the gift for someone else', async () => {
      const trying = await onTrial('GiftTrying', { plan: 'REGULAR' });
      const same = await buyGift(buyer, { plan: 'REGULAR' });
      const asked = await trying.agent.post('/api/gifts/redeem').send({ code: same.code });
      expect(asked.status).toBe(409);
      expect(asked.body.message).not.toMatch(/someone else/);
      expect((await trying.agent.post('/api/gifts/redeem').send({ code: same.code, endTrial: true })).status).toBe(200);
      expect(data(await trying.agent.get('/api/billing'))).toMatchObject({ plan: 'REGULAR', source: 'COMPLIMENTARY' });
    });

    it('keeps the gift ready, and the trial, when Stripe can’t be told', async () => {
      const kit = await onTrial('GiftKit');
      const gift = await buyGift(buyer, { plan: 'PREMIUM' });
      fake.cancelFails = true;
      try {
        const res = await kit.agent.post('/api/gifts/redeem').send({ code: gift.code, endTrial: true });
        expect(res.status).toBe(502);
        expect(res.body.message).toBe("We couldn't end your free trial just now, so the gift hasn't been used. Please try again in a moment.");
      } finally {
        fake.cancelFails = false;
      }
      expect(data(await anon().get(`/api/gifts/${gift.code}`)).gift.status).toBe('READY');
      expect(await prisma.subscription.findUnique({ where: { userId: kit.user.id } })).toMatchObject({ status: 'trialing', plan: 'PREMIUM' });
      expect(await prisma.planGrant.count({ where: { userId: kit.user.id } })).toBe(0);
      // Tried again, it goes through
      expect((await kit.agent.post('/api/gifts/redeem').send({ code: gift.code, endTrial: true })).status).toBe(200);
    });

    it('never ends a trial for a gift that’s been used', async () => {
      const sol = await onTrial('GiftSol');
      const gift = await buyGift(buyer, { plan: 'PREMIUM' });
      expect((await jo.agent.post('/api/gifts/redeem').send({ code: gift.code })).status).toBe(200);
      const res = await sol.agent.post('/api/gifts/redeem').send({ code: gift.code, endTrial: true });
      expect(res.status).toBe(409);
      expect(res.body.message).toBe('That gift has already been used.');
      expect(stripeCalls(sol.subscriptionId)).toEqual([]);
      expect(await prisma.subscription.findUnique({ where: { userId: sol.user.id } })).toMatchObject({ status: 'trialing' });
    });

    it('keeps the extra maps paid for on the trial: only its plan’s line goes', async () => {
      const ash = await onTrial('GiftAsh', { plan: 'PREMIUM', extraMaps: 2 });
      const gift = await buyGift(buyer, { plan: 'PREMIUM' });
      expect((await ash.agent.post('/api/gifts/redeem').send({ code: gift.code, endTrial: true })).status).toBe(200);
      const update = fake.calls.find((call) => call.name === 'update' && call.id === ash.subscriptionId);
      expect(update.params).toEqual({ items: [{ id: `si_${ash.subscriptionId}_plan`, deleted: true }], proration_behavior: 'none' });
      expect(stripeCalls(ash.subscriptionId)).not.toContain('cancel');
      expect(await prisma.subscription.findUnique({ where: { userId: ash.user.id } })).toMatchObject({ plan: 'FREE', extraMaps: 2 });
      expect(data(await ash.agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY' });
    });
  });
});
