// Plans and billing (docs/API.md, "Plans and billing"): GET /billing, Checkout, plan and
// extra-map changes and the portal against a fake Stripe client, the webhook with real
// signatures (the SDK's own signing code), complimentary memberships, and the cron purge.
import request from 'supertest';
import { afterAll, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';

// A fake Stripe: records each call and keeps subscriptions in memory. Webhook signing
// and checking stay the real SDK's.
const fake = vi.hoisted(() => ({ calls: [], subscriptions: new Map(), invoices: new Map(), openSessions: new Map(), next: 1, cancelFails: false, customerDeleteFails: false, retrieveFails: null }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  const record = (name, fn) => async (...args) => {
    fake.calls.push({ name, args });
    return fn(...args);
  };
  // Stripe's update: items with an id change (or go, with `deleted`), the rest are added
  const update = (id, params) => {
    const sub = fake.subscriptions.get(id);
    let items = [...sub.items.data];
    for (const change of params.items ?? []) {
      if (change.deleted) items = items.filter((item) => item.id !== change.id);
      else if (change.id) {
        items = items.map((item) =>
          item.id === change.id
            ? { ...item, price: change.price ? { id: change.price } : item.price, quantity: change.quantity ?? item.quantity }
            : item
        );
      } else items.push({ id: `si_fake_${fake.next++}`, price: { id: change.price }, quantity: change.quantity ?? 1, current_period_end: 1893456000 });
    }
    const updated = { ...sub, items: { data: items } };
    fake.subscriptions.set(id, updated);
    return updated;
  };
  class FakeStripe {
    constructor(key) {
      this.key = key;
      this.customers = {
        create: record('customers.create', (params) => ({ id: `cus_fake_${fake.next++}`, ...params })),
        // A deleted account's customer goes too (the browser test run's finding 56, 1 Jan 2027)
        del: record('customers.del', (id) => {
          if (fake.customerDeleteFails) throw Object.assign(new Error('An error occurred with our connection to Stripe.'), { type: 'StripeConnectionError' });
          return { id, deleted: true };
        }),
      };
      // Sessions stay open per customer until expired (or completed, which these tests skip)
      this.checkout = {
        sessions: {
          create: record('checkout.sessions.create', (params) => {
            const id = `cs_fake_${fake.next++}`;
            fake.openSessions.set(params.customer, [...(fake.openSessions.get(params.customer) ?? []), id]);
            return { id, url: 'https://checkout.stripe.test/c/pay/cs_fake' };
          }),
          list: record('checkout.sessions.list', (params) => ({ data: (fake.openSessions.get(params.customer) ?? []).map((id) => ({ id })) })),
          expire: record('checkout.sessions.expire', (id) => {
            for (const [customer, ids] of fake.openSessions) fake.openSessions.set(customer, ids.filter((open) => open !== id));
            return { id, status: 'expired' };
          }),
        },
      };
      // The invite offer's coupons (made once, by id)
      this.coupons = {
        retrieve: record('coupons.retrieve', (id) => {
          if (!fake.coupons?.has(id)) throw Object.assign(new Error(`No such coupon: '${id}'`), { code: 'resource_missing', statusCode: 404 });
          return fake.coupons.get(id);
        }),
        create: record('coupons.create', (params) => {
          fake.coupons ??= new Map();
          fake.coupons.set(params.id, params);
          return params;
        }),
      };
      // A duplicate subscription's first payment, refunded (services/billing/subscriptions.js)
      this.invoices = { retrieve: record('invoices.retrieve', (id) => fake.invoices.get(id) ?? { id, status: 'draft', amount_paid: 0 }) };
      this.refunds = { create: record('refunds.create', (params) => ({ id: `re_fake_${fake.next++}`, ...params })) };
      this.billingPortal = {
        sessions: { create: record('billingPortal.sessions.create', () => ({ url: 'https://billing.stripe.test/p/session' })) },
      };
      this.subscriptions = {
        retrieve: record('subscriptions.retrieve', (id) => {
          if (fake.retrieveFails?.has(id)) throw Object.assign(new Error('An error occurred with our connection to Stripe.'), { type: 'StripeConnectionError' });
          return fake.subscriptions.get(id);
        }),
        // A customer's, ended or not (`status: 'all'`), as Checkout asks before starting one
        list: record('subscriptions.list', (params) => ({ data: [...fake.subscriptions.values()].filter((sub) => sub.customer === params.customer) })),
        update: record('subscriptions.update', update),
        // Ends it at once; Stripe's own error for one it doesn't have, or none reachable
        cancel: record('subscriptions.cancel', (id) => {
          if (fake.cancelFails) throw Object.assign(new Error('An error occurred with our connection to Stripe.'), { type: 'StripeConnectionError' });
          const sub = fake.subscriptions.get(id);
          if (!sub) throw Object.assign(new Error(`No such subscription: '${id}'`), { code: 'resource_missing' });
          const ended = { ...sub, status: 'canceled' };
          fake.subscriptions.set(id, ended);
          return ended;
        }),
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

// The billing queries as they are, the account's row read through a spy, so a test can land a
// write between a read and the write that follows it (two of Stripe's events at once)
vi.mock('../../src/domain/billing.js', async (importOriginal) => {
  const actual = await importOriginal();
  return { ...actual, findSubscription: vi.fn(actual.findSubscription) };
});

const PRICES = {
  STRIPE_PRICE_REGULAR_MONTH: 'price_it_regular_month',
  STRIPE_PRICE_REGULAR_YEAR: 'price_it_regular_year',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_it_premium_month',
  STRIPE_PRICE_PREMIUM_YEAR: 'price_it_premium_year',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_it_extra_month',
  STRIPE_PRICE_EXTRA_MAP_YEAR: 'price_it_extra_year',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_it_premium_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR: 'price_it_premium_extra_year',
};
const WEBHOOK_SECRET = 'whsec_it_placeholder';
// Placeholders only (test mode shape), read by the billing service when used
Object.assign(process.env, PRICES, { STRIPE_SECRET_KEY: 'sk_test_it_placeholder', STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET });

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { PASSWORD, anon, cleanUp, data, defaultMapOf, givePlan, prisma, sentEmails, signUp, testEmail, trackUser } = await import('./helpers.js');
const { FOR_LIFE_ENDS_AT } = await import('../../src/utils/promoCodes.js');
const billingQueries = await import('../../src/domain/billing.js');
const { syncRecentPlanChanges } = await import('../../src/services/billing/extraMapsPrice.js');
const { giveLifetimePlan } = await import('../../src/services/billing/promo.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const eventIds = [];
let eventCounter = 0;

afterAll(async () => {
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await cleanUp();
});

beforeEach(() => {
  fake.calls.length = 0;
});

const callsTo = (name) => fake.calls.filter((c) => c.name === name);

/** A Stripe event, signed as Stripe signs it, sent with no Origin (as Stripe sends it). */
async function sendEvent(type, object, { id = `evt_it_${RUN}_${++eventCounter}`, secret = WEBHOOK_SECRET, origin } = {}) {
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret });
  const req = request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json');
  if (origin) req.set('Origin', origin);
  const res = await req.send(payload);
  res.eventId = id;
  return res;
}

/** A Stripe subscription object, with its lines as [priceId, quantity]. */
const subscriptionObject = ({ id, customer, userId, status = 'active', lines, cancelAtPeriodEnd = false }) => ({
  id,
  object: 'subscription',
  customer,
  status,
  cancel_at_period_end: cancelAtPeriodEnd,
  cancel_at: null,
  metadata: userId ? { userId } : {},
  items: {
    data: lines.map(([price, quantity], i) => ({ id: `si_${id}_${i}`, price: { id: price }, quantity, current_period_end: 1893456000 })),
  },
});

describe('GET /billing', () => {
  it('starts on Economy with one map, room for two more free, and every price', async () => {
    const { agent } = await signUp('Newbie');
    const res = await agent.get('/api/billing');
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({
      plan: 'FREE',
      planName: 'Economy',
      source: 'FREE',
      interval: null,
      status: null,
      renewsAt: null,
      cancelAtPeriodEnd: false,
      grant: null,
      // Free trials (docs/API.md "Free trials"; 7 Dec 2026): Economy may try both
      trials: ['REGULAR', 'PREMIUM'],
      trial: null,
      // One free trial per card (26 Dec 2026): none refused
      trialRefused: null,
      subscriptionPlan: null,
      promoTrial: null,
      inviteOffer: null,
      // A special offer (HISTORY.md job 22): none sent, none kept
      deal: null,
      dealKept: null,
      // "Cancel and refund" (docs/API.md "Refunds"): nothing paid, nothing to give back
      refund: null,
      // The founding members' price (docs/API.md "Founding members' price"): off here, as the
      // test settings have no founding prices
      founding: null,
      // All 3 free maps on the plan (25 Dec 2026), none on Economy
      includedMaps: 3,
      freeEconomyMaps: 0,
      extraMapsPaid: 0,
      extraMapsGiven: 0,
      ownedMaps: 1,
      economyMapIds: [],
      lockedMapIds: [],
      // Room for a new map without paying (2 Jan 2027, the browser test run's finding 35)
      canCreateMap: true,
      // Prices in your currency (docs/API.md): the one the sign-up kept, not billed in yet
      currency: 'GBP',
      currencyFixed: false,
      savedCurrency: 'GBP',
      prices: {
        currency: 'GBP',
        plans: { FREE: { MONTH: 0, YEAR: 0 }, REGULAR: { MONTH: 599, YEAR: 4799 }, PREMIUM: { MONTH: 799, YEAR: 6399 } },
        extraMap: { FREE: { MONTH: 299, YEAR: 2900 }, REGULAR: { MONTH: 299, YEAR: 2900 }, PREMIUM: { MONTH: 399, YEAR: 3900 } },
      },
      paymentsEnabled: true,
    });
    expect((await anon().get('/api/billing')).status).toBe(401);
  });

  it('says payments are off without a secret key, and the writes answer 503', async () => {
    const { agent } = await signUp('NoStripe');
    const key = process.env.STRIPE_SECRET_KEY;
    delete process.env.STRIPE_SECRET_KEY;
    try {
      expect(data(await agent.get('/api/billing')).paymentsEnabled).toBe(false);
      for (const [path, body] of [
        ['/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' }],
        ['/api/billing/change-plan', { plan: 'REGULAR', interval: 'MONTH' }],
        ['/api/billing/extra-maps', { quantity: 1 }],
        ['/api/billing/portal', {}],
      ]) {
        const res = await agent.post(path).send(body);
        expect(res.status).toBe(503);
        expect(res.body).toEqual({ status: 'error', message: "Payments aren't set up yet." });
      }
    } finally {
      process.env.STRIPE_SECRET_KEY = key;
    }
    expect(fake.calls).toEqual([]);
  });
});

describe('checkout', () => {
  it('opens Stripe Checkout for a plan and extra maps, linked to the user', async () => {
    const { agent, user } = await signUp('Buyer');
    const res = await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'YEAR', extraMaps: 2 });
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ url: 'https://checkout.stripe.test/c/pay/cs_fake' });
    const [params] = callsTo('checkout.sessions.create')[0].args;
    expect(params).toMatchObject({
      mode: 'subscription',
      line_items: [
        { price: 'price_it_premium_year', quantity: 1 },
        { price: 'price_it_premium_extra_year', quantity: 2 },
      ],
      client_reference_id: user.id,
      metadata: { userId: user.id },
      subscription_data: { metadata: { userId: user.id } },
      // A Stripe customer of its own, made for this first Checkout
      customer: expect.stringMatching(/^cus_fake_/),
      success_url: 'http://localhost:5173/account?billing=success',
      cancel_url: 'http://localhost:5173/account?billing=cancelled',
    });

    // No promo code: no free days, and Stripe's own card rules
    expect(params.subscription_data.trial_period_days).toBeUndefined();
    expect(params.payment_method_collection).toBeUndefined();

    // Extra maps only, on Economy's price
    await agent.post('/api/billing/checkout').send({ plan: 'FREE', interval: 'MONTH', extraMaps: 1 });
    expect(callsTo('checkout.sessions.create')[1].args[0].line_items).toEqual([{ price: 'price_it_extra_month', quantity: 1 }]);
  });

  it('keeps one Stripe customer and one open Checkout per account', async () => {
    const { agent, user, email } = await signUp('Two Tabs');
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('customers.create').map((c) => c.args[0])).toEqual([{ email, metadata: { userId: user.id } }]);
    const { stripeCustomerId: customer } = await prisma.subscription.findUnique({ where: { userId: user.id } });
    expect(callsTo('checkout.sessions.create')[0].args[0]).toMatchObject({ customer });
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'FREE', status: null });

    // A second tab: the same customer, and the first Checkout expired so it can't be paid too
    expect((await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('customers.create')).toHaveLength(1);
    expect(callsTo('checkout.sessions.expire')).toHaveLength(1);
    expect(callsTo('checkout.sessions.create')[1].args[0]).toMatchObject({ customer });
    expect(fake.openSessions.get(customer)).toHaveLength(1);
  });

  it('refuses bad input, nothing to buy and a second subscription, but not an unverified address', async () => {
    const { agent, user } = await signUp('Picky Buyer');
    for (const body of [
      { plan: 'GOLD', interval: 'MONTH' },
      { plan: 'REGULAR', interval: 'WEEK' },
      { plan: 'REGULAR', interval: 'MONTH', extraMaps: -1 },
      { plan: 'REGULAR', interval: 'MONTH', extraMaps: 1.5 },
      { plan: 'FREE', interval: 'MONTH' },
    ]) {
      expect((await agent.post('/api/billing/checkout').send(body)).status).toBe(400);
    }
    await givePlan(user.id, { plan: 'REGULAR' });
    const again = await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH' });
    expect(again.status).toBe(409);
    expect(again.body.message).toBe('You already have a subscription. Change its plan or extra maps instead.');
    // After it has ended, a new checkout reuses the Stripe customer
    await givePlan(user.id, { status: 'canceled' });
    expect((await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0]).toMatchObject({ customer: `cus_it_${user.id}` });

    // Paying needs no verified address (25 Dec 2026, the user's decision: the plan page straight
    // after sign-up goes on to payment before the email link is clicked)
    const unverified = await signUp('Unverified Buyer', { verified: false });
    expect((await unverified.agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(fake.calls.filter((c) => c.name === 'checkout.sessions.create')).toHaveLength(2);
    // So does Stripe's portal, so whoever paid can always cancel (a mistyped address is never
    // verified), and changing plan and extra maps (26 Dec 2026: the map page pays for those); a
    // gift still needs one, as it emails someone else
    await givePlan(unverified.user.id, { plan: 'REGULAR' });
    const stripeSub = subscriptionObject({ id: `sub_it_${unverified.user.id}`, customer: `cus_it_${unverified.user.id}`, userId: unverified.user.id, lines: [['price_it_regular_month', 1]] });
    fake.subscriptions.set(stripeSub.id, stripeSub);
    expect(data(await unverified.agent.post('/api/billing/portal').send({}))).toEqual({ url: 'https://billing.stripe.test/p/session' });
    expect((await unverified.agent.post('/api/billing/extra-maps').send({ quantity: 1 })).status).toBe(200);
    expect((await unverified.agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    expect((await unverified.agent.post('/api/billing/gift-checkout').send({ plan: 'REGULAR' })).status).toBe(403);
  });

  it('from the plan page after sign-up, comes back to the map setup, or the plan page when cancelled', async () => {
    const { agent } = await signUp('New Buyer', { verified: false });
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'YEAR', from: 'sign-up' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create')[0].args[0]).toMatchObject({
      success_url: 'http://localhost:5173/welcome?billing=success',
      cancel_url: 'http://localhost:5173/welcome/plan?billing=cancelled',
    });
  });
});

describe("a promo code's free month", () => {
  const CODE = `IT${RUN}`.toUpperCase().slice(0, 24);
  let promo;

  beforeAll(async () => {
    promo = await prisma.promoCode.create({ data: { code: CODE, label: 'Integration test creator' } });
  });
  afterAll(async () => {
    if (promo) await prisma.promoCode.delete({ where: { id: promo.id } });
  });

  /** A verified account that signed up with the code. */
  async function follower(label) {
    const who = await signUp(label);
    await prisma.profile.upsert({
      where: { userId: who.user.id },
      update: { promoCodeId: promo.id },
      create: { userId: who.user.id, promoCodeId: promo.id },
    });
    return who;
  }

  // A creator's code: 60 days (9 Dec 2026, the user's decision)
  it('makes the first paid Checkout free for 60 days, with a card, once', async () => {
    const { agent, user } = await follower('Follower');
    expect(data(await agent.get('/api/billing')).promoTrial).toEqual({ code: CODE, days: 60 });

    // Extra maps with the plan: no free month (it would cover them too); it stays for later
    await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH', extraMaps: 1 });
    expect(callsTo('checkout.sessions.create').at(-1).args[0].subscription_data).toEqual({ metadata: { userId: user.id } });
    expect(data(await agent.get('/api/billing')).promoTrial).toEqual({ code: CODE, days: 60 });

    // Extra maps alone: no free month, and it's still there afterwards
    await agent.post('/api/billing/checkout').send({ plan: 'FREE', interval: 'MONTH', extraMaps: 1 });
    const [extrasOnly] = callsTo('checkout.sessions.create').at(-1).args;
    expect(extrasOnly.subscription_data).toEqual({ metadata: { userId: user.id } });
    expect(extrasOnly.payment_method_collection).toBeUndefined();

    const res = await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH' });
    expect(res.status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0]).toMatchObject({
      line_items: [{ price: 'price_it_premium_month', quantity: 1 }],
      payment_method_collection: 'always',
      subscription_data: { metadata: { userId: user.id, promoCode: CODE }, trial_period_days: 60 },
      // Nothing paid: it comes back as a trial, never "your payment went through"
      success_url: 'http://localhost:5173/account?billing=trial',
    });
    expect(extrasOnly.success_url).toBe('http://localhost:5173/account?billing=success');

    // Stripe makes the subscription in its trial: the plan counts, and the month is used
    const sub = {
      ...subscriptionObject({
        id: `sub_it_${RUN}_trial`,
        customer: `cus_it_${RUN}_trial`,
        userId: user.id,
        status: 'trialing',
        lines: [['price_it_premium_month', 1]],
      }),
      trial_end: 1893456000,
    };
    sub.metadata.promoCode = CODE;
    expect((await sendEvent('customer.subscription.created', sub)).status).toBe(200);
    expect((await prisma.profile.findUnique({ where: { userId: user.id } })).promoTrialUsedAt).toBeInstanceOf(Date);
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', source: 'STRIPE', status: 'trialing', promoTrial: null });

    // Cancelled during the free month: a new Checkout pays from the first day
    expect((await sendEvent('customer.subscription.deleted', { ...sub, status: 'canceled' })).status).toBe(200);
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'FREE', promoTrial: null });
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0].subscription_data).toEqual({ metadata: { userId: user.id } });
  });

  it('is kept when the code is turned off, and shown only without a subscription', async () => {
    const { agent, user } = await follower('Late Follower');
    await prisma.promoCode.update({ where: { id: promo.id }, data: { active: false } });
    try {
      expect(data(await agent.get('/api/billing')).promoTrial).toEqual({ code: CODE, days: 60 });
    } finally {
      await prisma.promoCode.update({ where: { id: promo.id }, data: { active: true } });
    }
    await givePlan(user.id, { plan: 'REGULAR' });
    expect(data(await agent.get('/api/billing')).promoTrial).toBeNull();
  });
});

describe('changing a subscription', () => {
  /** A user whose live subscription the fake Stripe holds, as the webhook would have recorded it. */
  async function subscriber(label, lines, { plan, extraMaps = 0, interval = 'MONTH' }) {
    const who = await signUp(label);
    const row = await givePlan(who.user.id, { plan, extraMaps, interval });
    fake.subscriptions.set(
      row.stripeSubscriptionId,
      subscriptionObject({ id: row.stripeSubscriptionId, customer: row.stripeCustomerId, lines })
    );
    return { ...who, subscriptionId: row.stripeSubscriptionId };
  }

  it('changes the plan line, moving the extra maps to the new plan’s price and interval', async () => {
    const s = await subscriber('Upgrader', [['price_it_regular_month', 1], ['price_it_extra_month', 2]], { plan: 'REGULAR', extraMaps: 2 });
    const res = await s.agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'YEAR' });
    expect(res.status).toBe(200);
    expect(data(res).billing).toMatchObject({ plan: 'PREMIUM', planName: 'First Class', source: 'STRIPE', interval: 'YEAR', extraMapsPaid: 2 });
    const [id, params] = callsTo('subscriptions.update')[0].args;
    expect(id).toBe(s.subscriptionId);
    // A change on a paying subscription is charged now, less what's left of the old (28 Dec 2026)
    expect(params).toEqual({
      items: [
        { id: `si_${s.subscriptionId}_0`, price: 'price_it_premium_year', quantity: 1 },
        { id: `si_${s.subscriptionId}_1`, price: 'price_it_premium_extra_year', quantity: 2 },
      ],
      proration_behavior: 'always_invoice',
    });

    // Down to Economy keeps the extra maps only
    const down = await s.agent.post('/api/billing/change-plan').send({ plan: 'FREE', interval: 'YEAR' });
    expect(down.status).toBe(200);
    expect(data(down).billing).toMatchObject({ plan: 'FREE', extraMapsPaid: 2 });
    expect(callsTo('subscriptions.update')[1].args[1]).toEqual({
      items: [
        { id: `si_${s.subscriptionId}_0`, deleted: true },
        { id: `si_${s.subscriptionId}_1`, price: 'price_it_extra_year', quantity: 2 },
      ],
      // Its credit is Stripe's to take off the next payment
      proration_behavior: 'always_invoice',
    });
  });

  // 28 Dec 2026, the user's decision: a yearly member moving up paid nothing until the renewal
  it('charges a move up on the same interval at once, not at the next payment', async () => {
    const s = await subscriber('SameInterval', [['price_it_regular_year', 1]], { plan: 'REGULAR', interval: 'YEAR' });
    expect((await s.agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'YEAR' })).status).toBe(200);
    expect(callsTo('subscriptions.update').at(-1).args[1]).toEqual({
      items: [{ id: `si_${s.subscriptionId}_0`, price: 'price_it_premium_year', quantity: 1 }],
      proration_behavior: 'always_invoice',
    });
  });

  // 31 Dec 2026, the bug hunt: the invite offer's coupon halves every bill for its 3 months, so a
  // move to yearly halved a whole year
  it('ends the invite offer’s half price on a change it doesn’t cover, and keeps it on one it does', async () => {
    const s = await subscriber('HalfPrice', [['price_it_premium_month', 1]], { plan: 'PREMIUM' });
    fake.subscriptions.set(s.subscriptionId, { ...fake.subscriptions.get(s.subscriptionId), metadata: { inviteOffer: 'PREMIUM' } });
    // Down to Business, still monthly: the offer covers it
    expect((await s.agent.post('/api/billing/change-plan').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('subscriptions.update').at(-1).args[1]).not.toHaveProperty('discounts');
    // To yearly: the half price goes, so the year is paid in full
    expect((await s.agent.post('/api/billing/change-plan').send({ plan: 'REGULAR', interval: 'YEAR' })).status).toBe(200);
    expect(callsTo('subscriptions.update').at(-1).args[1]).toEqual({
      items: [{ id: `si_${s.subscriptionId}_0`, price: 'price_it_regular_year', quantity: 1 }],
      discounts: '',
      proration_behavior: 'always_invoice',
    });

    // A Business offer moving up to First Class loses it too
    const up = await subscriber('HalfPriceUp', [['price_it_regular_month', 1]], { plan: 'REGULAR' });
    fake.subscriptions.set(up.subscriptionId, { ...fake.subscriptions.get(up.subscriptionId), metadata: { inviteOffer: 'REGULAR' } });
    expect((await up.agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('subscriptions.update').at(-1).args[1]).toMatchObject({ discounts: '' });
  });

  // 28 Dec 2026, the user's decision: Stripe's billing page offered "Pause plan", which kept the
  // plan with nothing paid
  it('a paused plan isn’t in force, and nothing on it changes until it’s resumed', async () => {
    const s = await subscriber('Paused', [['price_it_regular_year', 1], ['price_it_extra_year', 1]], { plan: 'REGULAR', extraMaps: 1, interval: 'YEAR' });
    const paused = { ...fake.subscriptions.get(s.subscriptionId), pause_collection: { behavior: 'void', resumes_at: null } };
    fake.subscriptions.set(s.subscriptionId, paused);
    expect((await sendEvent('customer.subscription.updated', paused)).status).toBe(200);
    expect(data(await s.agent.get('/api/billing'))).toMatchObject({ plan: 'FREE', source: 'FREE', status: 'paused', extraMapsPaid: 0 });

    for (const [path, body] of [
      ['/api/billing/change-plan', { plan: 'PREMIUM', interval: 'YEAR' }],
      ['/api/billing/extra-maps', { quantity: 2 }],
      ['/api/billing/checkout', { plan: 'PREMIUM', interval: 'YEAR' }],
    ]) {
      const res = await s.agent.post(path).send(body);
      expect(res.status).toBe(409);
      if (!path.endsWith('checkout')) expect(res.body.message).toBe('Your plan is paused. Resume it under Manage billing first.');
    }
    expect(callsTo('subscriptions.update')).toHaveLength(0);

    const resumed = { ...paused, pause_collection: null };
    fake.subscriptions.set(s.subscriptionId, resumed);
    expect((await sendEvent('customer.subscription.updated', resumed)).status).toBe(200);
    expect(data(await s.agent.get('/api/billing'))).toMatchObject({ plan: 'REGULAR', status: 'active', extraMapsPaid: 1 });
  });

  it('needs a subscription, and won’t drop the last line', async () => {
    const none = await signUp('NoSub');
    expect((await none.agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(409);
    const s = await subscriber('PlanOnly', [['price_it_regular_month', 1]], { plan: 'REGULAR' });
    const res = await s.agent.post('/api/billing/change-plan').send({ plan: 'FREE', interval: 'MONTH' });
    expect(res.status).toBe(409);
    expect(res.body.message).toBe('To stop paying altogether, cancel from the billing portal.');
    expect((await s.agent.post('/api/billing/change-plan').send({ plan: 'REGULAR' })).status).toBe(400);
  });

  it('extra maps: { billing } with a subscription, { url } without one', async () => {
    const s = await subscriber('MoreMaps', [['price_it_regular_month', 1]], { plan: 'REGULAR' });
    const added = await s.agent.post('/api/billing/extra-maps').send({ quantity: 3 });
    expect(added.status).toBe(200);
    expect(Object.keys(data(added))).toEqual(['billing']);
    expect(data(added).billing).toMatchObject({ plan: 'REGULAR', extraMapsPaid: 3 });
    // Charged at once for the time left, not at the next payment (28 Dec 2026)
    expect(callsTo('subscriptions.update')[0].args[1]).toEqual({ items: [{ price: 'price_it_extra_month', quantity: 3 }], proration_behavior: 'always_invoice' });
    // Five new maps fit now: the other two free ones, three paid for
    for (let i = 0; i < 5; i++) {
      expect(data(await s.agent.get('/api/billing')).canCreateMap).toBe(true);
      expect((await s.agent.post('/api/maps').send({ name: `Extra ${i}`, groupType: 'SOLO', travellers: [{ name: 'Me' }] })).status).toBe(201);
    }
    // Every slot in use: the next map is paid for, which GET /billing says before it's asked for
    // (2 Jan 2027, the browser test run's finding 35: the new map form says so on its button)
    expect(data(await s.agent.get('/api/billing'))).toMatchObject({ ownedMaps: 6, canCreateMap: false });
    expect((await s.agent.post('/api/maps').send({ name: 'One too many', groupType: 'SOLO', travellers: [{ name: 'Me' }] })).status).toBe(402);

    const fewer = await s.agent.post('/api/billing/extra-maps').send({ quantity: 1 });
    expect(data(fewer).billing).toMatchObject({ extraMapsPaid: 1, ownedMaps: 6 });
    // Fewer paid than in use: four stay on the plan, two are locked, none deleted or on Economy
    expect(data(fewer).billing.economyMapIds).toEqual([]);
    expect(data(fewer).billing.lockedMapIds).toHaveLength(2);
    const removed = await s.agent.post('/api/billing/extra-maps').send({ quantity: 0 });
    expect(data(removed).billing).toMatchObject({ extraMapsPaid: 0 });
    expect(callsTo('subscriptions.update').at(-1).args[1].items).toEqual([{ id: expect.stringMatching(/^si_/), deleted: true }]);

    const newcomer = await signUp('FirstExtra');
    const checkout = await newcomer.agent.post('/api/billing/extra-maps').send({ quantity: 2, interval: 'YEAR' });
    expect(checkout.status).toBe(200);
    expect(data(checkout)).toEqual({ url: 'https://checkout.stripe.test/c/pay/cs_fake' });
    expect(callsTo('checkout.sessions.create').at(-1).args[0].line_items).toEqual([{ price: 'price_it_extra_year', quantity: 2 }]);
    expect((await newcomer.agent.post('/api/billing/extra-maps').send({ quantity: 0 })).status).toBe(400);
    expect((await newcomer.agent.post('/api/billing/extra-maps').send({ quantity: 'lots' })).status).toBe(400);
  });

  // 31 Dec 2026, the bug hunt: an extra map costs the price set for the plan the account is on
  // (26 Dec 2026, the user: "2.99 for economy and business and 3.99 for first class"), a free one
  // counted; Stripe was told the price of the plan paid through it alone
  it('prices extra maps at the plan the account is on, a free First Class too, and keeps them in step', async () => {
    const admin = await signUp('ExtraPriceAdmin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    const updatesOf = (subscriptionId) => callsTo('subscriptions.update').filter((c) => c.args[0] === subscriptionId);

    // Free First Class, buying an extra map alone: First Class's price
    const given = await signUp('ExtraPriceGiven');
    expect((await admin.agent.post(`/api/users/admin/plan-grants/${given.user.id}`).send({ plan: 'PREMIUM', months: 3 })).status).toBe(201);
    expect((await given.agent.post('/api/billing/extra-maps').send({ quantity: 1 })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0].line_items).toEqual([{ price: 'price_it_premium_extra_month', quantity: 1 }]);

    // Paying for Business with a year of First Class from a gift: extra maps at First Class's price
    const gifted = await subscriber('ExtraPriceGifted', [['price_it_regular_month', 1]], { plan: 'REGULAR' });
    await prisma.planGrant.create({ data: { userId: gifted.user.id, plan: 'PREMIUM', endsAt: new Date(Date.now() + 365 * 86400000), reason: 'A gift' } });
    expect((await gifted.agent.post('/api/billing/extra-maps').send({ quantity: 2 })).status).toBe(200);
    expect(updatesOf(gifted.subscriptionId).at(-1).args[1].items).toEqual([{ price: 'price_it_premium_extra_month', quantity: 2 }]);

    // Paying for extra maps alone at Economy's price, then given First Class: its price, from the next bill
    const payer = await subscriber('ExtraPriceLater', [['price_it_extra_month', 2]], { plan: 'FREE', extraMaps: 2 });
    const grant = data(await admin.agent.post(`/api/users/admin/plan-grants/${payer.user.id}`).send({ plan: 'PREMIUM', months: 1 })).grant;
    await vi.waitFor(() => expect(updatesOf(payer.subscriptionId)).toHaveLength(1));
    expect(updatesOf(payer.subscriptionId)[0].args[1]).toEqual({
      items: [{ id: expect.stringMatching(/^si_/), price: 'price_it_premium_extra_month', quantity: 2 }],
      proration_behavior: 'none',
    });
    // Ended: back to Economy's price
    expect((await admin.agent.patch(`/api/users/admin/end-plan-grant/${grant.id}`)).status).toBe(200);
    await vi.waitFor(() => expect(fake.subscriptions.get(payer.subscriptionId).items.data[0].price.id).toBe('price_it_extra_month'));
  });

  it('a code’s First Class for life puts the extra maps already paid for at First Class’s price', async () => {
    const payer = await subscriber('ExtraPriceLifetime', [['price_it_extra_month', 1]], { plan: 'FREE', extraMaps: 1 });
    const promo = await prisma.promoCode.create({ data: { code: `LIFE${RUN}`.toUpperCase(), label: 'Friends and family', freePlan: 'PREMIUM' } });
    await prisma.profile.upsert({ where: { userId: payer.user.id }, create: { userId: payer.user.id, promoCodeId: promo.id }, update: { promoCodeId: promo.id } });
    try {
      // Given when the account's email is checked (auth.js)
      expect(await giveLifetimePlan(payer.user.id)).toBe(true);
      await vi.waitFor(() => expect(fake.subscriptions.get(payer.subscriptionId).items.data[0].price.id).toBe('price_it_premium_extra_month'));
      expect(callsTo('subscriptions.update').filter((c) => c.args[0] === payer.subscriptionId).at(-1).args[1].proration_behavior).toBe('none');
    } finally {
      await prisma.promoCode.delete({ where: { id: promo.id } });
    }
  });

  it('the daily clean-up puts extra maps right when a free plan ends by itself, one failure stopping no other', async () => {
    const extraPrice = (sub) => fake.subscriptions.get(sub.subscriptionId).items.data[0].price.id;
    // Two months of First Class that ended an hour ago, their extra maps still at First Class's price
    const unreachable = await subscriber('ExtraPriceUnreachable', [['price_it_premium_extra_month', 1]], { plan: 'FREE', extraMaps: 1 });
    const payer = await subscriber('ExtraPriceDaily', [['price_it_premium_extra_month', 1]], { plan: 'FREE', extraMaps: 1 });
    for (const { user } of [unreachable, payer]) {
      await prisma.planGrant.create({
        data: { userId: user.id, plan: 'PREMIUM', startsAt: new Date(Date.now() - 31 * 86400000), endsAt: new Date(Date.now() - 3600000), reason: 'A month' },
      });
    }

    // Stripe out of reach for the first one. Its own secret, as cleanup.test.js does
    fake.retrieveFails = new Set([unreachable.subscriptionId]);
    vi.stubEnv('CRON_SECRET', 'it-cron-secret');
    const res = await request(app).get('/api/media-services/cron/cleanup-orphans').set('Authorization', 'Bearer it-cron-secret');
    vi.unstubAllEnvs();
    fake.retrieveFails = null;
    expect(res.status).toBe(200);
    expect(data(res).extraMapsRepriced).toBeGreaterThanOrEqual(1);
    expect(extraPrice(payer)).toBe('price_it_extra_month');
    expect(callsTo('subscriptions.update').filter((c) => c.args[0] === payer.subscriptionId).at(-1).args[1].proration_behavior).toBe('none');
    expect(extraPrice(unreachable)).toBe('price_it_premium_extra_month');

    // The next day's run puts it right, and changes nothing done already
    expect((await syncRecentPlanChanges()).count).toBeGreaterThanOrEqual(1);
    expect(extraPrice(unreachable)).toBe('price_it_extra_month');
    expect(callsTo('subscriptions.update').filter((c) => c.args[0] === payer.subscriptionId)).toHaveLength(1);
  });

  it('a new plan ends a free month, and extra maps wait until it has ended', async () => {
    const s = await subscriber('Trialist', [['price_it_regular_month', 1]], { plan: 'REGULAR' });
    await prisma.subscription.update({ where: { userId: s.user.id }, data: { status: 'trialing' } });
    fake.subscriptions.set(s.subscriptionId, { ...fake.subscriptions.get(s.subscriptionId), status: 'trialing' });

    const extra = await s.agent.post('/api/billing/extra-maps').send({ quantity: 1 });
    expect(extra.status).toBe(409);
    expect(extra.body.message).toBe('Extra maps can be added once your free trial ends.');
    expect(callsTo('subscriptions.update')).toHaveLength(0);

    // Monthly to yearly on the same plan keeps the free month; another plan ends it
    expect((await s.agent.post('/api/billing/change-plan').send({ plan: 'REGULAR', interval: 'YEAR' })).status).toBe(200);
    expect(callsTo('subscriptions.update').at(-1).args[1]).toMatchObject({ proration_behavior: 'create_prorations' });
    expect(callsTo('subscriptions.update').at(-1).args[1].trial_end).toBeUndefined();
    expect((await s.agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'YEAR' })).status).toBe(200);
    expect(callsTo('subscriptions.update').at(-1).args[1].trial_end).toBe('now');
  });

  it('opens the customer portal for an account with a Stripe customer', async () => {
    const s = await subscriber('Portal', [['price_it_regular_month', 1]], { plan: 'REGULAR' });
    const res = await s.agent.post('/api/billing/portal');
    expect(data(res)).toEqual({ url: 'https://billing.stripe.test/p/session' });
    expect(callsTo('billingPortal.sessions.create')[0].args[0]).toEqual({
      customer: `cus_it_${s.user.id}`,
      return_url: 'http://localhost:5173/account?billing=portal',
    });
    const none = await signUp('NoCustomer');
    expect((await none.agent.post('/api/billing/portal')).status).toBe(409);
  });

  // 24 Dec 2026, the user's wish: the account page's Economy ticket opens Stripe on cancelling
  it('opens the portal on cancelling the subscription with flow "cancel"', async () => {
    const s = await subscriber('PortalCancel', [['price_it_premium_year', 1]], { plan: 'PREMIUM', interval: 'YEAR' });
    const res = await s.agent.post('/api/billing/portal').send({ flow: 'cancel' });
    expect(data(res)).toEqual({ url: 'https://billing.stripe.test/p/session' });
    expect(callsTo('billingPortal.sessions.create').at(-1).args[0]).toEqual({
      customer: `cus_it_${s.user.id}`,
      return_url: 'http://localhost:5173/account?billing=portal',
      flow_data: {
        type: 'subscription_cancel',
        subscription_cancel: { subscription: s.subscriptionId },
        after_completion: { type: 'redirect', redirect: { return_url: 'http://localhost:5173/account?billing=portal' } },
      },
    });

    const bad = await s.agent.post('/api/billing/portal').send({ flow: 'refund' });
    expect(bad.status).toBe(400);
    expect(bad.body.message).toBe('The billing page opens as it is, or with flow "cancel" to stop your plan.');

    // Already stopping at the end of its period: nothing more to cancel
    await prisma.subscription.update({ where: { userId: s.user.id }, data: { cancelAtPeriodEnd: true } });
    const again = await s.agent.post('/api/billing/portal').send({ flow: 'cancel' });
    expect(again.status).toBe(409);
    expect(again.body.message).toBe("Your plan already stops at the end of the time you've paid for.");

    // An ended subscription has none to cancel, though the portal still opens for its invoices
    await prisma.subscription.update({ where: { userId: s.user.id }, data: { status: 'canceled', cancelAtPeriodEnd: false } });
    expect((await s.agent.post('/api/billing/portal').send({ flow: 'cancel' })).status).toBe(409);
    expect((await s.agent.post('/api/billing/portal')).status).toBe(200);
  });
});

// 27 Dec 2026: back from Checkout, the plan paid for shows at once, without waiting for Stripe's
// notice (late, or on a laptop never)
describe('POST /billing/sync', () => {
  it('records the subscription Stripe has for the account, as its notice would', async () => {
    const { agent, user } = await signUp('Back from Stripe', { verified: false });
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    const customer = (await prisma.subscription.findUnique({ where: { userId: user.id } })).stripeCustomerId;
    expect(customer).toBeTruthy();
    const paid = subscriptionObject({ id: `sub_sync_${user.id}`, customer, userId: user.id, lines: [['price_it_regular_month', 1]] });
    fake.subscriptions.set(paid.id, paid);
    expect(data(await agent.get('/api/billing')).plan).toBe('FREE');

    const res = await agent.post('/api/billing/sync').send({});
    expect(res.status).toBe(200);
    expect(data(res).plan).toBe('REGULAR');
    expect(callsTo('subscriptions.list')[0].args[0]).toMatchObject({ customer });
    expect((await prisma.subscription.findUnique({ where: { userId: user.id } })).stripeSubscriptionId).toBe(paid.id);

    // Stripe's own notice, when it comes, leaves it as it is
    expect((await sendEvent('customer.subscription.created', paid)).status).toBe(200);
    expect(data(await agent.get('/api/billing')).plan).toBe('REGULAR');
  });

  it('with no Stripe customer, or nothing live at Stripe, changes nothing', async () => {
    const never = await signUp('Never paid');
    const res = await never.agent.post('/api/billing/sync').send({});
    expect(res.status).toBe(200);
    expect(data(res).plan).toBe('FREE');
    expect(callsTo('subscriptions.list')).toHaveLength(0);

    const ended = await signUp('Ended at Stripe');
    await prisma.subscription.create({ data: { userId: ended.user.id, stripeCustomerId: `cus_ended_${ended.user.id}` } });
    fake.subscriptions.set(`sub_ended_${ended.user.id}`, subscriptionObject({ id: `sub_ended_${ended.user.id}`, customer: `cus_ended_${ended.user.id}`, status: 'canceled', lines: [['price_it_regular_month', 1]] }));
    expect(data(await ended.agent.post('/api/billing/sync').send({})).plan).toBe('FREE');
  });

  it('reads only the caller’s own customer, never another account’s subscription', async () => {
    const payer = await signUp('Other payer');
    await prisma.subscription.create({ data: { userId: payer.user.id, stripeCustomerId: `cus_other_${payer.user.id}` } });
    fake.subscriptions.set(`sub_other_${payer.user.id}`, subscriptionObject({ id: `sub_other_${payer.user.id}`, customer: `cus_other_${payer.user.id}`, userId: payer.user.id, lines: [['price_it_regular_month', 1]] }));
    const caller = await signUp('Nosy caller');
    await prisma.subscription.create({ data: { userId: caller.user.id, stripeCustomerId: `cus_nosy_${caller.user.id}` } });
    expect(data(await caller.agent.post('/api/billing/sync').send({})).plan).toBe('FREE');
    expect((await prisma.subscription.findUnique({ where: { userId: payer.user.id } })).stripeSubscriptionId).toBeNull();
  });

  it('needs a sign-in', async () => {
    expect((await anon().post('/api/billing/sync').send({})).status).toBe(401);
  });
});

describe('deleting an account', () => {
  const userRow = (id) => prisma.user.findUnique({ where: { id }, select: { id: true } });
  async function payer(label, { known = true } = {}) {
    const who = await signUp(label);
    const row = await givePlan(who.user.id, { plan: 'REGULAR' });
    if (known) {
      fake.subscriptions.set(
        row.stripeSubscriptionId,
        subscriptionObject({ id: row.stripeSubscriptionId, customer: row.stripeCustomerId, lines: [['price_it_regular_month', 1]] })
      );
    }
    return { ...who, subscriptionId: row.stripeSubscriptionId, customerId: row.stripeCustomerId };
  }
  const deleteOwn = (who) => who.agent.post('/api/auth/delete-user').send({ password: PASSWORD });

  it('cancels its subscription with Stripe first, so the card stops being charged', async () => {
    const leaver = await payer('Leaving payer');
    expect((await deleteOwn(leaver)).status).toBe(200);
    expect(callsTo('subscriptions.cancel').map((c) => c.args[0])).toContain(leaver.subscriptionId);
    expect(fake.subscriptions.get(leaver.subscriptionId).status).toBe('canceled');
    expect(await userRow(leaver.user.id)).toBeNull();

    // Then the customer, with its email and saved cards, is deleted in Stripe (its invoices stay)
    expect(callsTo('customers.del').map((c) => c.args[0])).toContain(leaver.customerId);

    // Stripe's notice that it ended finds no account, and changes nothing
    const ended = fake.subscriptions.get(leaver.subscriptionId);
    expect((await sendEvent('customer.subscription.deleted', ended)).status).toBe(200);
  });

  it('keeps the account when Stripe can’t be told, and deletes it once it can', async () => {
    const leaver = await payer('Unlucky payer');
    fake.cancelFails = true;
    try {
      const res = await deleteOwn(leaver);
      expect(res.status).toBe(503);
      expect(res.body.message).toMatch(/couldn't cancel your subscription/);
      expect(await userRow(leaver.user.id)).not.toBeNull();
      expect(await prisma.subscription.findUnique({ where: { userId: leaver.user.id } })).not.toBeNull();
      // Its customer too, for the delete that works
      expect(callsTo('customers.del').map((c) => c.args[0])).not.toContain(leaver.customerId);
    } finally {
      fake.cancelFails = false;
    }
    expect((await deleteOwn(leaver)).status).toBe(200);
    expect(await userRow(leaver.user.id)).toBeNull();
  });

  it('still deletes the account when only the customer can’t be deleted in Stripe', async () => {
    const leaver = await payer('Customer kept payer');
    fake.customerDeleteFails = true;
    try {
      expect((await deleteOwn(leaver)).status).toBe(200);
    } finally {
      fake.customerDeleteFails = false;
    }
    // The subscription ended, so nothing charges; the account is gone
    expect(fake.subscriptions.get(leaver.subscriptionId).status).toBe('canceled');
    expect(await userRow(leaver.user.id)).toBeNull();
  });

  it('goes ahead when Stripe no longer has the subscription', async () => {
    const leaver = await payer('Forgotten payer', { known: false });
    expect((await deleteOwn(leaver)).status).toBe(200);
    expect(await userRow(leaver.user.id)).toBeNull();
  });

  // 27 Dec 2026: paid for, then deleted before Stripe's webhook came, so the row had only the
  // customer: its subscription was left charging
  it('cancels a subscription Stripe has for the account whose news hasn’t arrived yet', async () => {
    const leaver = await signUp('Quick leaver');
    await prisma.subscription.create({ data: { userId: leaver.user.id, stripeCustomerId: 'cus_quick_leaver' } });
    fake.subscriptions.set('sub_quick_leaver', subscriptionObject({ id: 'sub_quick_leaver', customer: 'cus_quick_leaver', lines: [['price_it_regular_month', 1]] }));
    fake.subscriptions.set('sub_quick_old', { ...subscriptionObject({ id: 'sub_quick_old', customer: 'cus_quick_leaver', lines: [['price_it_regular_month', 1]] }), status: 'canceled' });
    expect((await deleteOwn(leaver)).status).toBe(200);
    const cancelled = callsTo('subscriptions.cancel').map((c) => c.args[0]);
    expect(cancelled).toContain('sub_quick_leaver');
    expect(cancelled).not.toContain('sub_quick_old');
    expect(fake.subscriptions.get('sub_quick_leaver').status).toBe('canceled');
    expect(callsTo('customers.del').map((c) => c.args[0])).toContain('cus_quick_leaver');
    expect(await userRow(leaver.user.id)).toBeNull();
  });

  it('an admin’s delete cancels it too', async () => {
    const admin = await signUp('Billing admin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    const target = await payer('Removed payer');
    expect((await admin.agent.delete(`/api/users/admin/delete-user-by-id/${target.user.id}`)).status).toBe(200);
    expect(callsTo('subscriptions.cancel').map((c) => c.args[0])).toContain(target.subscriptionId);
    expect(callsTo('customers.del').map((c) => c.args[0])).toContain(target.customerId);
    expect(await userRow(target.user.id)).toBeNull();
  });
});

describe('the webhook', () => {
  it('links the checkout, then sets the plan from the subscription; a repeated event changes nothing', async () => {
    const { agent, user } = await signUp('Webhooked');
    const customer = `cus_it_wh_${RUN}`;
    const subId = `sub_it_wh_${RUN}`;

    const completed = await sendEvent('checkout.session.completed', {
      id: 'cs_fake',
      object: 'checkout.session',
      mode: 'subscription',
      client_reference_id: user.id,
      metadata: { userId: user.id },
      customer,
      subscription: subId,
    });
    // Stripe sends no Origin, and the cross-site check lets it through
    expect(completed.status).toBe(200);
    expect(data(completed)).toEqual({ received: true });
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({
      stripeCustomerId: customer,
      stripeSubscriptionId: subId,
      plan: 'FREE',
      status: null,
    });

    const created = subscriptionObject({ id: subId, customer, lines: [['price_it_regular_year', 1], ['price_it_extra_year', 2]] });
    const first = await sendEvent('customer.subscription.created', created);
    expect(first.status).toBe(200);
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({
      plan: 'REGULAR',
      interval: 'YEAR',
      extraMaps: 2,
      status: 'active',
      cancelAtPeriodEnd: false,
      currentPeriodEnd: new Date(1893456000 * 1000),
    });
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'REGULAR', source: 'STRIPE', extraMapsPaid: 2 });

    // Stripe retries: the same event id is applied once
    await prisma.subscription.update({ where: { userId: user.id }, data: { extraMaps: 5 } });
    const payload = JSON.stringify({ id: first.eventId, object: 'event', type: 'customer.subscription.created', data: { object: created } });
    const retry = await request(app)
      .post('/api/billing/webhook')
      .set('Stripe-Signature', Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET }))
      .set('Content-Type', 'application/json')
      .send(payload);
    expect(retry.status).toBe(200);
    expect(data(retry)).toEqual({ received: true, duplicate: true });
    expect((await prisma.subscription.findUnique({ where: { userId: user.id } })).extraMaps).toBe(5);
    expect(await prisma.stripeEvent.findUnique({ where: { id: first.eventId } })).toMatchObject({ type: 'customer.subscription.created' });

    // Cancelling at the period end, then the end itself
    await sendEvent('customer.subscription.updated', { ...created, cancel_at_period_end: true });
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'REGULAR', cancelAtPeriodEnd: true });
    await sendEvent('customer.subscription.deleted', { ...created, status: 'canceled' });
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({
      plan: 'FREE',
      extraMaps: 0,
      status: 'canceled',
    });
    // A late update can't revive it
    await sendEvent('customer.subscription.updated', created);
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'FREE', status: 'canceled', extraMapsPaid: 0 });
  });

  // 19 Nov 2026, the audit: the checkout linked the new subscription to a row still saying
  // "canceled", so every event about it was taken for a late one about a dead subscription
  it('applies a returning subscriber’s new subscription when the checkout’s event comes first', async () => {
    const { agent, user } = await signUp('Returning');
    const customer = `cus_it_back_${RUN}`;
    const before = subscriptionObject({ id: `sub_it_back1_${RUN}`, customer, userId: user.id, lines: [['price_it_regular_year', 1]] });
    await sendEvent('customer.subscription.created', before);
    await sendEvent('customer.subscription.deleted', { ...before, status: 'canceled' });
    expect((await prisma.subscription.findUnique({ where: { userId: user.id } })).status).toBe('canceled');

    const again = subscriptionObject({ id: `sub_it_back2_${RUN}`, customer, userId: user.id, lines: [['price_it_premium_month', 1]] });
    await sendEvent('checkout.session.completed', {
      id: 'cs_fake_back',
      object: 'checkout.session',
      mode: 'subscription',
      client_reference_id: user.id,
      metadata: { userId: user.id },
      customer,
      subscription: again.id,
    });
    expect((await sendEvent('customer.subscription.created', again)).status).toBe(200);
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({
      stripeSubscriptionId: again.id,
      plan: 'PREMIUM',
      status: 'active',
    });
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', source: 'STRIPE' });
  });

  // 31 Dec 2026, the bug hunt: the checkout's event read the row, the subscription's own event
  // recorded it as paid, and the checkout's write then wiped that status (the account on Economy)
  it('never wipes a subscription its own event recorded while the checkout’s event was running', async () => {
    const { user } = await signUp('RacedPayer');
    const customer = `cus_it_race_${RUN}`;
    const subId = `sub_it_race_${RUN}`;
    await prisma.subscription.upsert({ where: { userId: user.id }, create: { userId: user.id, stripeCustomerId: customer }, update: { stripeCustomerId: customer } });
    // The checkout's event reads the row; the subscription's event lands straight after
    billingQueries.findSubscription.mockImplementationOnce(async (userId) => {
      const before = await prisma.subscription.findUnique({ where: { userId } });
      await prisma.subscription.update({ where: { userId }, data: { stripeSubscriptionId: subId, plan: 'REGULAR', status: 'active' } });
      return before;
    });
    const completed = await sendEvent('checkout.session.completed', {
      id: `cs_it_race_${RUN}`,
      object: 'checkout.session',
      mode: 'subscription',
      client_reference_id: user.id,
      metadata: { userId: user.id },
      customer,
      subscription: subId,
    });
    expect(completed.status).toBe(200);
    expect(await prisma.subscription.findUnique({ where: { userId: user.id }, select: { stripeSubscriptionId: true, plan: true, status: true } }))
      .toEqual({ stripeSubscriptionId: subId, plan: 'REGULAR', status: 'active' });
  });

  it('finds the account by the subscription’s metadata when it comes before the checkout', async () => {
    const { user } = await signUp('EarlyEvent');
    const sub = subscriptionObject({
      id: `sub_it_early_${RUN}`,
      customer: `cus_it_early_${RUN}`,
      userId: user.id,
      lines: [['price_it_premium_month', 1]],
    });
    expect((await sendEvent('customer.subscription.created', sub)).status).toBe(200);
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({
      stripeCustomerId: `cus_it_early_${RUN}`,
      plan: 'PREMIUM',
      status: 'active',
    });
    // An event for a customer and user nobody has is acknowledged and ignored
    const stranger = subscriptionObject({ id: `sub_it_x_${RUN}`, customer: `cus_it_x_${RUN}`, userId: 'no-such-user', lines: [] });
    expect((await sendEvent('customer.subscription.updated', stranger)).status).toBe(200);
    expect(await prisma.subscription.findUnique({ where: { stripeCustomerId: `cus_it_x_${RUN}` } })).toBeNull();
    // Types it doesn't handle are recorded and ignored
    expect((await sendEvent('invoice.paid', { id: 'in_1', object: 'invoice' })).status).toBe(200);
  });

  it('applies a subscription as Stripe has it now, not as a late event saw it', async () => {
    const { user } = await signUp('Late Event');
    const customer = `cus_it_late_${RUN}`;
    const now = subscriptionObject({ id: `sub_it_late_${RUN}`, customer, userId: user.id, lines: [['price_it_premium_month', 1]] });
    fake.subscriptions.set(now.id, now);
    // An old update (still on Business) arriving after the change to First Class
    const old = subscriptionObject({ id: now.id, customer, userId: user.id, lines: [['price_it_regular_month', 1]] });
    expect((await sendEvent('customer.subscription.updated', old)).status).toBe(200);
    expect(callsTo('subscriptions.retrieve').map((c) => c.args[0])).toEqual([now.id]);
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({ plan: 'PREMIUM' });
  });

  it('cancels a second live subscription for an account that already has one', async () => {
    const { user } = await signUp('Double Click');
    const customer = `cus_it_dup_${RUN}`;
    const first = subscriptionObject({ id: `sub_it_dup1_${RUN}`, customer, userId: user.id, lines: [['price_it_regular_month', 1]] });
    await sendEvent('customer.subscription.created', first);
    // Its first payment went through (26 Dec 2026: refunded with it, not by hand)
    const second = { ...subscriptionObject({ id: `sub_it_dup2_${RUN}`, customer, userId: user.id, lines: [['price_it_premium_month', 1]] }), latest_invoice: `in_it_dup2_${RUN}` };
    fake.subscriptions.set(second.id, second);
    fake.invoices.set(second.latest_invoice, { id: second.latest_invoice, status: 'paid', amount_paid: 799, payments: { data: [{ payment: { payment_intent: `pi_it_dup2_${RUN}` } }] } });

    // Its checkout completing never replaces the one the account has
    await sendEvent('checkout.session.completed', {
      id: 'cs_dup',
      object: 'checkout.session',
      mode: 'subscription',
      client_reference_id: user.id,
      metadata: { userId: user.id },
      customer,
      subscription: second.id,
    });
    expect((await sendEvent('customer.subscription.created', second)).status).toBe(200);
    expect(callsTo('subscriptions.cancel').map((c) => c.args[0])).toEqual([second.id]);
    expect(callsTo('refunds.create').map((c) => c.args)).toEqual([[{ payment_intent: `pi_it_dup2_${RUN}` }, { idempotencyKey: `duplicate-refund-pi_it_dup2_${RUN}` }]]);
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({
      stripeSubscriptionId: first.id,
      plan: 'REGULAR',
      status: 'active',
    });
    // Its end is a late event about another subscription: nothing changes
    await sendEvent('customer.subscription.deleted', { ...second, status: 'canceled' });
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({ stripeSubscriptionId: first.id, status: 'active' });
  });

  // 26 Dec 2026: Back from Stripe straight after paying, before Stripe's news arrived, then a plan
  // chosen again: Stripe already has the subscription, so it's recorded and no second one starts
  it('starts no second Checkout while Stripe has a subscription the account doesn’t know of yet', async () => {
    // A trial's Checkout from the plan page, paid: Stripe has its subscription, the webhook hasn't come
    const paidThenBack = async (label) => {
      const account = await signUp(label, { verified: false });
      expect((await account.agent.post('/api/billing/trials').send({ plan: 'PREMIUM', from: 'sign-up' })).status).toBe(200);
      const customer = callsTo('checkout.sessions.create').at(-1).args[0].customer;
      const paid = subscriptionObject({ id: `sub_it_${label.replace(/\W/g, '')}_${RUN}`, customer, userId: account.user.id, status: 'trialing', lines: [['price_it_premium_month', 1]] });
      fake.subscriptions.set(paid.id, paid);
      return { ...account, customer, paid };
    };
    for (const [label, path, body] of [
      ['Paid Then Plan', '/api/billing/checkout', { plan: 'REGULAR', interval: 'YEAR', from: 'sign-up' }],
      ['Paid Then Trial', '/api/billing/trials', { plan: 'REGULAR', from: 'sign-up' }],
      ['Paid Then Maps', '/api/billing/extra-maps', { quantity: 2 }],
    ]) {
      const { agent, user, customer, paid } = await paidThenBack(label);
      const made = callsTo('checkout.sessions.create').length;
      const again = await agent.post(path).send(body);
      expect(again.status, path).toBe(409);
      expect(again.body.message).toBe('You already have a subscription. Change its plan or extra maps instead.');
      expect(callsTo('checkout.sessions.create')).toHaveLength(made);
      // Recorded at once, so the plan page and the account page show it
      expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', status: 'trialing', source: 'STRIPE' });
      expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toMatchObject({ stripeSubscriptionId: paid.id, stripeCustomerId: customer });
    }

    const { agent, paid } = await paidThenBack('Paid Then News');
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'YEAR' })).status).toBe(409);
    // Its own news, when it comes, changes nothing more and cancels nothing
    await sendEvent('checkout.session.completed', { id: `cs_it_news_${RUN}`, object: 'checkout.session', mode: 'subscription', client_reference_id: paid.metadata.userId, metadata: { userId: paid.metadata.userId }, customer: paid.customer, subscription: paid.id });
    await sendEvent('customer.subscription.created', paid);
    expect(callsTo('subscriptions.cancel')).toHaveLength(0);
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', status: 'trialing' });
    // Once it has ended at Stripe, a new Checkout may start
    fake.subscriptions.set(paid.id, { ...paid, status: 'canceled' });
    await sendEvent('customer.subscription.deleted', { ...paid, status: 'canceled' });
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'YEAR' })).status).toBe(200);
  });

  it('refuses a bad signature, and a write from another site', async () => {
    const payload = JSON.stringify({ id: `evt_it_bad_${RUN}`, object: 'event', type: 'customer.subscription.created', data: { object: {} } });
    const wrongSecret = Stripe.webhooks.generateTestHeaderString({ payload, secret: 'whsec_someone_else' });
    for (const signature of [wrongSecret, 't=1,v1=abc', undefined]) {
      const req = request(app).post('/api/billing/webhook').set('Content-Type', 'application/json');
      if (signature) req.set('Stripe-Signature', signature);
      const res = await req.send(payload);
      expect(res.status).toBe(400);
    }
    expect(await prisma.stripeEvent.findUnique({ where: { id: `evt_it_bad_${RUN}` } })).toBeNull();
    // A browser on another site is refused before the signature is even read
    expect((await sendEvent('invoice.paid', {}, { origin: 'https://evil.example' })).status).toBe(403);
  });
});

describe('complimentary memberships', () => {
  it('an admin gives a plan for some months, lists it and ends it early', async () => {
    const admin = await signUp('GrantAdmin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    const creator = await signUp('Influencer');
    const map = await defaultMapOf(creator.agent);

    const url = `/api/users/admin/plan-grants/${creator.user.id}`;
    expect((await creator.agent.post(url).send({ plan: 'PREMIUM', months: 12 })).status).toBe(403);
    for (const body of [{ plan: 'FREE', months: 12 }, { plan: 'PREMIUM', months: 0 }, { plan: 'PREMIUM', months: 37 }, { plan: 'PREMIUM' }]) {
      expect((await admin.agent.post(url).send(body)).status).toBe(400);
    }
    const self = await admin.agent.post(`/api/users/admin/plan-grants/${admin.user.id}`).send({ plan: 'PREMIUM', months: 1 });
    expect(self.status).toBe(403);
    expect((await admin.agent.post('/api/users/admin/plan-grants/no-such-user').send({ plan: 'PREMIUM', months: 1 })).status).toBe(404);

    const given = await admin.agent.post(url).send({ plan: 'PREMIUM', months: 12, reason: 'Travel creator, 2026 campaign' });
    expect(given.status).toBe(201);
    const grant = data(given).grant;
    expect(grant).toMatchObject({ plan: 'PREMIUM', reason: 'Travel creator, 2026 campaign', grantedById: admin.user.id, active: true });
    const months = (new Date(grant.endsAt) - new Date(grant.startsAt)) / (24 * 60 * 60 * 1000);
    expect(months).toBeGreaterThanOrEqual(365);
    expect(months).toBeLessThanOrEqual(366);

    // The plan follows, and so do their maps
    expect(data(await creator.agent.get('/api/billing'))).toMatchObject({
      plan: 'PREMIUM',
      source: 'COMPLIMENTARY',
      grant: { plan: 'PREMIUM', endsAt: grant.endsAt },
    });
    expect(data(await creator.agent.get(`/api/maps/${map.id}`)).map.uploadRules).toEqual({
      keepsOriginals: true,
      photosPerCountry: 1000,
      // First Class takes videos
      videos: { perCountry: 20, maxSeconds: 180, maxBytes: 500 * 1024 * 1024, contentTypes: ['video/mp4', 'video/quicktime'] },
      locked: false,
      plan: 'PREMIUM',
      tier: 'PLAN',
    });
    expect(data(await admin.agent.get(url))).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY', grants: [{ id: grant.id, active: true }] });

    const ended = await admin.agent.patch(`/api/users/admin/end-plan-grant/${grant.id}`);
    expect(ended.status).toBe(200);
    expect(data(ended).grant.active).toBe(false);
    expect((await admin.agent.patch(`/api/users/admin/end-plan-grant/${grant.id}`)).status).toBe(409);
    expect((await admin.agent.patch('/api/users/admin/end-plan-grant/00000000-0000-4000-8000-000000000000')).status).toBe(404);
    expect(data(await creator.agent.get('/api/billing'))).toMatchObject({ plan: 'FREE', source: 'FREE', grant: null });

    // Logged without the reason
    const events = await vi.waitFor(async () => {
      const rows = await prisma.appEvent.findMany({ where: { domain: 'billing', targetId: creator.user.id } });
      expect(rows.map((e) => e.action).sort()).toEqual(['Grant Create Success', 'Grant End Success']);
      return rows;
    });
    expect(events.some((e) => e.message.includes('Travel creator'))).toBe(false);
  });

  // 25 Dec 2026, the user's wish: admins they hire can't touch the owner's (a developer's) account
  it("a developer's memberships only a developer gives or ends", async () => {
    const admin = await signUp('GrantAdminNotDev');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    const developer = await signUp('GrantDeveloper');
    await prisma.user.update({ where: { id: developer.user.id }, data: { role: 'DEVELOPER' } });
    const otherDeveloper = await signUp('GrantOtherDeveloper');
    await prisma.user.update({ where: { id: otherDeveloper.user.id }, data: { role: 'DEVELOPER' } });

    const url = `/api/users/admin/plan-grants/${developer.user.id}`;
    const given = await otherDeveloper.agent.post(url).send({ plan: 'PREMIUM', forLife: true, extraMaps: 2 });
    expect(given.status).toBe(201);
    const grant = data(given).grant;

    const refused = await admin.agent.post(url).send({ plan: 'REGULAR', months: 1 });
    expect(refused.status).toBe(403);
    expect(refused.body.message).toBe('Only a developer can manage developer accounts.');
    expect((await admin.agent.patch(`/api/users/admin/end-plan-grant/${grant.id}`)).status).toBe(403);
    expect(await prisma.planGrant.count({ where: { userId: developer.user.id } })).toBe(1);
    expect(data(await developer.agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY', grant: { endsAt: '9999-12-31T00:00:00.000Z' } });

    // Another developer still can
    expect((await otherDeveloper.agent.patch(`/api/users/admin/end-plan-grant/${grant.id}`)).status).toBe(200);
  });

  // 31 Dec 2026, the user's answer to the audit's SEC-2: admins manage members only
  it("an admin's memberships only a developer gives or ends", async () => {
    const admin = await signUp('GrantAdminNotAdmin');
    const otherAdmin = await signUp('GrantOtherAdmin');
    await prisma.user.updateMany({ where: { id: { in: [admin.user.id, otherAdmin.user.id] } }, data: { role: 'ADMIN' } });
    const developer = await signUp('GrantAdminsDeveloper');
    await prisma.user.update({ where: { id: developer.user.id }, data: { role: 'DEVELOPER' } });

    const url = `/api/users/admin/plan-grants/${otherAdmin.user.id}`;
    const refused = await admin.agent.post(url).send({ plan: 'PREMIUM', forLife: true });
    expect(refused.status).toBe(403);
    expect(refused.body.message).toBe('Only a developer can manage admin accounts.');
    expect(await prisma.planGrant.count({ where: { userId: otherAdmin.user.id } })).toBe(0);

    const given = await developer.agent.post(url).send({ plan: 'REGULAR', months: 3 });
    expect(given.status).toBe(201);
    const grant = data(given).grant;
    const notEnded = await admin.agent.patch(`/api/users/admin/end-plan-grant/${grant.id}`);
    expect(notEnded.status).toBe(403);
    expect(notEnded.body.message).toBe('Only a developer can manage admin accounts.');
    // Still running
    expect((await prisma.planGrant.findUniqueOrThrow({ where: { id: grant.id } })).endsAt.getTime()).toBeGreaterThan(Date.now());
    expect((await developer.agent.patch(`/api/users/admin/end-plan-grant/${grant.id}`)).status).toBe(200);
  });

  // 3 Dec 2026, the user's wish: Business for life on one map for some people, First Class on
  // all three for others, each set on its own
  it('gives a membership for life with extra maps: the 3 free maps and its extra ones on its plan', async () => {
    const admin = await signUp('LifeAdmin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    const friend = await signUp('LifeFriend');
    const main = await defaultMapOf(friend.agent);
    const url = `/api/users/admin/plan-grants/${friend.user.id}`;
    for (const body of [
      { plan: 'PREMIUM', forLife: true, months: 12 },
      { plan: 'PREMIUM', forLife: 'yes' },
      { plan: 'PREMIUM', forLife: false },
      { plan: 'PREMIUM', forLife: true, extraMaps: -1 },
      { plan: 'PREMIUM', forLife: true, extraMaps: 1.5 },
      { plan: 'PREMIUM', months: 12, extraMaps: '2' },
      { plan: 'FREE', forLife: true },
    ]) {
      expect((await admin.agent.post(url).send(body)).status).toBe(400);
    }

    const newMap = async (name) => data(await friend.agent.post('/api/maps').send({ name, groupType: 'SOLO', travellers: [{ name: 'Me' }] })).map;
    const second = await newMap('Second');
    const third = await newMap('Third');
    const tiers = async () => Object.fromEntries(data(await friend.agent.get('/api/maps')).maps.map((m) => [m.id, m.tier]));
    const planOfMap = async (mapId) => data(await friend.agent.get(`/api/maps/${mapId}`)).map;

    // Business for life, no extra maps: all three free maps are Business (25 Dec 2026, the
    // user's wish; it was the main map only, the other two on Economy)
    const business = await admin.agent.post(url).send({ plan: 'REGULAR', forLife: true, reason: 'A friend' });
    expect(business.status).toBe(201);
    expect(data(business).grant).toMatchObject({ plan: 'REGULAR', extraMaps: 0, endsAt: FOR_LIFE_ENDS_AT.toISOString(), active: true });
    expect(await tiers()).toEqual({ [main.id]: 'PLAN', [second.id]: 'PLAN', [third.id]: 'PLAN' });
    expect(await planOfMap(second.id)).toMatchObject({
      plan: { id: 'REGULAR' },
      accountPlan: { id: 'REGULAR' },
      tier: 'PLAN',
      uploadRules: { plan: 'REGULAR', tier: 'PLAN', keepsOriginals: true },
    });
    expect(data(await friend.agent.get('/api/billing'))).toMatchObject({ plan: 'REGULAR', extraMapsPaid: 0, extraMapsGiven: 0, economyMapIds: [] });

    // First Class for life with 2 extra maps: the three are First Class, and two more maps can be
    const premium = data(await admin.agent.post(url).send({ plan: 'PREMIUM', forLife: true, extraMaps: 2 })).grant;
    expect(premium).toMatchObject({ plan: 'PREMIUM', extraMaps: 2, endsAt: FOR_LIFE_ENDS_AT.toISOString() });
    expect(await tiers()).toEqual({ [main.id]: 'PLAN', [second.id]: 'PLAN', [third.id]: 'PLAN' });
    expect(await planOfMap(third.id)).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN', uploadRules: { keepsOriginals: true } });
    expect(data(await friend.agent.get('/api/billing'))).toMatchObject({
      plan: 'PREMIUM',
      source: 'COMPLIMENTARY',
      extraMapsPaid: 0,
      extraMapsGiven: 2,
      ownedMaps: 3,
      economyMapIds: [],
      lockedMapIds: [],
    });
    // A fourth map is one of the extra ones, First Class too
    const fourth = await newMap('Fourth');
    expect(await planOfMap(fourth.id)).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN' });

    // Ending it takes its extra maps with it (nothing is deleted): back to Business on the
    // three free maps, and the fourth locked
    expect((await admin.agent.patch(`/api/users/admin/end-plan-grant/${premium.id}`)).status).toBe(200);
    expect(data(await friend.agent.get('/api/billing'))).toMatchObject({ plan: 'REGULAR', extraMapsGiven: 0 });
    expect(await tiers()).toEqual({ [main.id]: 'PLAN', [second.id]: 'PLAN', [third.id]: 'PLAN', [fourth.id]: 'LOCKED' });

    const detail = await vi.waitFor(async () => {
      const rows = await prisma.appEvent.findMany({ where: { domain: 'billing', targetId: friend.user.id, action: 'Grant Create Success' } });
      expect(rows).toHaveLength(2);
      return rows.map((e) => e.message).join(' ');
    });
    expect(detail).toContain('forLife extraMaps=2');
  });
});

describe('the daily clean-up', () => {
  it('purges webhook event ids over 90 days old', async () => {
    const old = `evt_it_old_${RUN}`;
    const recent = `evt_it_recent_${RUN}`;
    eventIds.push(old, recent);
    await prisma.stripeEvent.createMany({
      data: [
        { id: old, type: 'invoice.paid', processedAt: new Date(Date.now() - 91 * 24 * 60 * 60 * 1000) },
        { id: recent, type: 'invoice.paid', processedAt: new Date(Date.now() - 89 * 24 * 60 * 60 * 1000) },
      ],
    });
    // Its own secret, as cleanup.test.js does, so the run needs none on the command line
    vi.stubEnv('CRON_SECRET', 'it-cron-secret');
    const res = await request(app).get('/api/media-services/cron/cleanup-orphans').set('Authorization', 'Bearer it-cron-secret');
    vi.unstubAllEnvs();
    expect(res.status).toBe(200);
    expect(data(res).oldStripeEvents).toBeGreaterThanOrEqual(1);
    expect(await prisma.stripeEvent.findUnique({ where: { id: old } })).toBeNull();
    expect(await prisma.stripeEvent.findUnique({ where: { id: recent } })).not.toBeNull();
  });
});

// The invite offer (19 Nov 2026, docs/API.md "The invite offer"): half price for 3 months on the
// invited map's paid plan, for a new account that subscribes within 7 days
describe('the invite offer', () => {
  /** A First Class owner invites a new address; it signs up from the link. */
  async function invitedNewcomer(label) {
    const owner = await signUp(`${label}Owner`);
    await givePlan(owner.user.id, { plan: 'PREMIUM' });
    const map = await defaultMapOf(owner.agent);
    const email = testEmail(label);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email, role: 'VIEWER' })).status).toBe(201);
    await vi.waitFor(() => expect(sentEmails().filter((e) => e.to === email && e.template === 'shareEmail')).toHaveLength(1));
    const mail = sentEmails().find((e) => e.to === email && e.template === 'shareEmail');
    expect(mail.context).toMatchObject({ offerPlanName: 'First Class', offerYearly: '£11.99' });
    const token = mail.context.actionUrl.split('/').pop();
    expect(data(await anon().get(`/api/invites/${token}`)).invite.offer).toEqual({ plan: 'PREMIUM', planName: 'First Class' });
    const agent = anon();
    const res = await agent.post('/api/auth/sign-up/email').send({ agreedToTerms: true, email, password: PASSWORD, name: label, inviteToken: token, currency: 'GBP' });
    expect(res.status).toBe(200);
    const user = await prisma.user.findUniqueOrThrow({ where: { email } });
    trackUser(user.id);
    return { agent, user, map };
  }

  it('gives the new account the map’s plan at half price, for monthly and yearly Checkouts', async () => {
    const { agent, user } = await invitedNewcomer('Halfprice');
    await vi.waitFor(async () => expect(data(await agent.get('/api/billing')).inviteOffer).toMatchObject({ plan: 'PREMIUM' }));

    expect((await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0]).toMatchObject({
      discounts: [{ coupon: 'invite-offer-half-3-months' }],
      subscription_data: { metadata: { userId: user.id, inviteOffer: 'PREMIUM' } },
    });
    expect(callsTo('coupons.create').at(-1).args[0]).toMatchObject({ id: 'invite-offer-half-3-months', percent_off: 50, duration: 'repeating', duration_in_months: 3 });

    // Yearly: the same saving off the first year, never half the year
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'YEAR' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0].discounts).toEqual([{ coupon: 'invite-offer-year-regular-899' }]);
    expect(callsTo('coupons.create').at(-1).args[0]).toMatchObject({ amount_off: 899, currency: 'gbp', duration: 'once' });
    // Not with extra maps in the same Checkout
    await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH', extraMaps: 1 });
    expect(callsTo('checkout.sessions.create').at(-1).args[0].discounts).toBeUndefined();

    // The subscription it started: used, once
    const sub = subscriptionObject({ id: `sub_it_${RUN}_offer`, customer: `cus_it_${RUN}_offer`, userId: user.id, lines: [['price_it_premium_month', 1]] });
    sub.metadata.inviteOffer = 'PREMIUM';
    expect((await sendEvent('customer.subscription.created', sub)).status).toBe(200);
    expect((await prisma.profile.findUnique({ where: { userId: user.id } })).inviteOfferUsedAt).toBeInstanceOf(Date);
    expect(data(await agent.get('/api/billing')).inviteOffer).toBeNull();
  });

  it('ends 7 days after signing up', async () => {
    const { agent, user } = await invitedNewcomer('Lateone');
    await vi.waitFor(async () => expect(data(await agent.get('/api/billing')).inviteOffer).not.toBeNull());
    await prisma.profile.update({ where: { userId: user.id }, data: { inviteOfferEndsAt: new Date(Date.now() - 1000) } });
    expect(data(await agent.get('/api/billing')).inviteOffer).toBeNull();
    await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH' });
    expect(callsTo('checkout.sessions.create').at(-1).args[0].discounts).toBeUndefined();
  });

  it('is never given to someone who already had an account', async () => {
    const owner = await signUp('PaidOwner');
    await givePlan(owner.user.id, { plan: 'PREMIUM' });
    const map = await defaultMapOf(owner.agent);
    const old = await signUp('OldTimer');
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: old.email, role: 'EDITOR' })).status).toBe(201);
    expect(data(await old.agent.get('/api/billing')).inviteOffer).toBeNull();
  });
});

// Prices in each visitor's currency (docs/API.md "Prices in your currency"; job 5, 19 Dec 2026)
describe('prices in your currency', () => {
  it('shows the account’s currency: saved at sign-up, else asked, else guessed, else US dollars', async () => {
    const pounds = await signUp('Pounds');
    expect(data(await pounds.agent.get('/api/billing'))).toMatchObject({ currency: 'GBP', currencyFixed: false, savedCurrency: 'GBP' });
    const none = await signUp('Nocurrency', { currency: null });
    const plain = data(await none.agent.get('/api/billing'));
    expect(plain).toMatchObject({ currency: 'USD', savedCurrency: null, prices: { currency: 'USD' } });
    expect(plain.prices.plans.REGULAR).toEqual({ MONTH: 799, YEAR: 5999 });
    expect(data(await none.agent.get('/api/billing?guess=AUD')).currency).toBe('AUD');
    const euros = data(await none.agent.get('/api/billing?currency=eur&guess=AUD'));
    expect(euros).toMatchObject({ currency: 'EUR', prices: { currency: 'EUR', extraMap: { PREMIUM: { MONTH: 499, YEAR: 4900 } } } });
  });

  it('keeps a pick on the account, refusing one it doesn’t have', async () => {
    const { agent, user } = await signUp('Picker', { currency: null });
    const res = await agent.put('/api/billing/currency').send({ currency: 'cad' });
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ currency: 'CAD', fixed: false });
    expect((await prisma.profile.findUnique({ where: { userId: user.id } })).currency).toBe('cad');
    expect(data(await agent.get('/api/billing?guess=AUD')).currency).toBe('CAD');
    expect((await agent.put('/api/billing/currency').send({ currency: 'JPY' })).status).toBe(400);
    expect((await anon().put('/api/billing/currency').send({ currency: 'EUR' })).status).toBe(401);
  });

  it('charges a Checkout in the currency asked, else the one guessed', async () => {
    const { agent } = await signUp('Dollarbuyer', { currency: null });
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH', currency: 'USD' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0]).toMatchObject({ currency: 'usd' });
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH', currencyGuess: 'AUD' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0]).toMatchObject({ currency: 'aud' });
  });

  it('keeps the currency Stripe bills in, for good', async () => {
    const { agent, user } = await signUp('Billedusd', { currency: null });
    const id = `sub_it_${RUN}_usd`;
    const sub = { ...subscriptionObject({ id, customer: `cus_it_${RUN}_usd`, userId: user.id, lines: [['price_it_regular_month', 1]] }), currency: 'usd' };
    fake.subscriptions.set(id, sub);
    expect((await sendEvent('customer.subscription.created', sub)).status).toBe(200);
    expect((await prisma.subscription.findUnique({ where: { userId: user.id } })).currency).toBe('usd');
    expect(data(await agent.get('/api/billing?currency=GBP'))).toMatchObject({ currency: 'USD', currencyFixed: true, prices: { currency: 'USD' } });
    expect(data(await agent.put('/api/billing/currency').send({ currency: 'GBP' }))).toEqual({ currency: 'USD', fixed: true });
  });
});
