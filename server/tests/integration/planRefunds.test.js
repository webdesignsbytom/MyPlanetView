// "Cancel and refund" (docs/API.md "Refunds"; 28 Dec 2026): in the 14 days after an account's
// first payment, POST /billing/refund gives back its subscription's payments, ends it at once
// (Economy) and gives its founding place back; once per account and once per card, with no
// verified email needed. Stripe is a fake: subscriptions, invoices and cards kept in memory.
import request from 'supertest';
import { afterAll, beforeEach, describe, expect, it, vi } from 'vitest';

const fake = vi.hoisted(() => ({ calls: [], subscriptions: new Map(), invoices: [], cards: new Map(), cancelFails: false }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  const record = (name, fn) => async (...args) => {
    fake.calls.push({ name, args });
    return fn(...args);
  };
  class FakeStripe {
    constructor(key) {
      this.key = key;
      this.subscriptions = {
        retrieve: record('subscriptions.retrieve', (id) => fake.subscriptions.get(id)),
        cancel: record('subscriptions.cancel', (id) => {
          if (fake.cancelFails) throw Object.assign(new Error('An error occurred with our connection to Stripe.'), { type: 'StripeConnectionError' });
          const ended = { ...fake.subscriptions.get(id), status: 'canceled' };
          fake.subscriptions.set(id, ended);
          return ended;
        }),
      };
      this.invoices = {
        list: record('invoices.list', (params) => ({ data: fake.invoices.filter((i) => i.subscription === params.subscription && i.status === params.status) })),
      };
      // The card a payment was made with: Stripe's fingerprint
      this.paymentIntents = {
        retrieve: record('paymentIntents.retrieve', (id) => ({ id, payment_method: { id: `pm_${id}`, card: { fingerprint: fake.cards.get(id) } } })),
      };
      this.refunds = { create: record('refunds.create', (params) => ({ id: `re_${params.payment_intent}`, ...params })) };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_it_refunds';
Object.assign(process.env, {
  STRIPE_SECRET_KEY: 'sk_test_it_refunds',
  STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET,
  STRIPE_PRICE_REGULAR_MONTH: 'price_it_regular_month',
  STRIPE_PRICE_REGULAR_YEAR: 'price_it_regular_year',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_it_premium_month',
  STRIPE_PRICE_PREMIUM_YEAR: 'price_it_premium_year',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_it_extra_month',
  STRIPE_PRICE_EXTRA_MAP_YEAR: 'price_it_extra_year',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_it_premium_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR: 'price_it_premium_extra_year',
});

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, data, prisma, signUp } = await import('./helpers.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const DAY = 24 * 60 * 60 * 1000;
const eventIds = [];
let n = 0;

afterAll(async () => {
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await prisma.planRefund.deleteMany({ where: { stripeSubscriptionId: { startsWith: `sub_it_rf_${RUN}` } } });
  await cleanUp();
});

beforeEach(() => {
  fake.calls.length = 0;
  fake.cancelFails = false;
});

const callsTo = (name) => fake.calls.filter((c) => c.name === name);
const card = (label) => `fp_${RUN}_${label}`;

/** A subscription's news reaching the webhook, as Stripe sends it. */
async function sendSubscription(sub) {
  fake.subscriptions.set(sub.id, sub);
  const id = `evt_it_rf_${RUN}_${++n}`;
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type: 'customer.subscription.updated', data: { object: sub } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  const res = await request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
  expect(res.status).toBe(200);
}

/** A paid invoice of the subscription, on `fingerprint`'s card. */
function paidInvoice(subId, amount, fingerprint) {
  const paymentIntent = `pi_${RUN}_${++n}`;
  fake.cards.set(paymentIntent, fingerprint);
  fake.invoices.push({ id: `in_${RUN}_${n}`, subscription: subId, status: 'paid', amount_paid: amount, currency: 'gbp', payment_intent: paymentIntent });
  return paymentIntent;
}

/** A member whose subscription is `status` (paid for on `fingerprint`'s card when active). */
async function member(label, { fingerprint = card(label), status = 'active', verified = true, lines = [['price_it_regular_month', 1]] } = {}) {
  const account = await signUp(label, { verified });
  const sub = {
    id: `sub_it_rf_${RUN}_${++n}`,
    object: 'subscription',
    customer: `cus_it_rf_${RUN}_${n}`,
    status,
    cancel_at_period_end: false,
    cancel_at: null,
    currency: 'gbp',
    metadata: { userId: account.user.id },
    items: { data: lines.map(([price, quantity], i) => ({ id: `si_${RUN}_${n}_${i}`, price: { id: price }, quantity, current_period_end: 1893456000 })) },
  };
  const intents = status === 'active' ? [paidInvoice(sub.id, 599, fingerprint)] : [];
  await sendSubscription(sub);
  return { ...account, sub, intents };
}

const billingOf = async (account) => data(await account.agent.get('/api/billing'));
const backDate = (userId, days) =>
  prisma.subscriptionRun.updateMany({ where: { userId }, data: { chargedAt: new Date(Date.now() - days * DAY) } });

describe('"Cancel and refund": when it’s offered', () => {
  it('for 14 days after the first payment, never in the free days', async () => {
    const trying = await member('Tara Trial', { status: 'trialing' });
    expect((await billingOf(trying)).refund).toBeNull();
    expect((await trying.agent.post('/api/billing/refund').send({})).status).toBe(409);

    await sendSubscription({ ...trying.sub, status: 'active' });
    const { refund } = await billingOf(trying);
    const until = new Date(refund.until).getTime();
    expect(until).toBeGreaterThan(Date.now() + 13.9 * DAY);
    expect(until).toBeLessThanOrEqual(Date.now() + 14 * DAY);

    await backDate(trying.user.id, 15);
    expect((await billingOf(trying)).refund).toBeNull();
    const late = await trying.agent.post('/api/billing/refund').send({});
    expect(late.status).toBe(409);
    expect(late.body.message).toBe('Your first payment can only be refunded here in the 14 days after it. For anything else, please contact us.');
    expect(callsTo('refunds.create')).toHaveLength(0);
  });

  it('needs a signed-in account', async () => {
    expect((await anon().post('/api/billing/refund').send({})).status).toBe(401);
  });
});

describe('"Cancel and refund"', () => {
  it('gives back every payment, ends the plan now and the founding place goes back, with no verified email', async () => {
    const payer = await member('Rory Refund', { verified: false, lines: [['price_it_regular_month', 1], ['price_it_extra_month', 1]] });
    // More charged since, in the 14 days (an extra map)
    const later = paidInvoice(payer.sub.id, 299, card('Rory Refund'));
    await prisma.foundingPlace.create({ data: { userId: payer.user.id, subscriptionRef: payer.sub.id, paidAt: new Date() } });
    expect((await billingOf(payer)).refund).toEqual({ until: expect.any(String) });

    const res = await payer.agent.post('/api/billing/refund').send({});
    expect(res.status).toBe(200);
    const { billing, refunded } = data(res);
    expect(refunded).toEqual({ amount: 898, currency: 'GBP' });
    expect(billing).toMatchObject({ plan: 'FREE', status: 'canceled', extraMapsPaid: 0, refund: null });

    const refunds = callsTo('refunds.create').map((c) => c.args);
    expect(refunds.map(([params]) => params)).toEqual([
      { payment_intent: payer.intents[0], reason: 'requested_by_customer' },
      { payment_intent: later, reason: 'requested_by_customer' },
    ]);
    expect(refunds.map(([, options]) => options.idempotencyKey)).toEqual([`plan-refund-${payer.intents[0]}`, `plan-refund-${later}`]);
    expect(callsTo('subscriptions.cancel').map((c) => c.args[0])).toEqual([payer.sub.id]);

    expect(await prisma.foundingPlace.findUnique({ where: { userId: payer.user.id } })).toBeNull();
    const row = await prisma.planRefund.findUnique({ where: { userId: payer.user.id } });
    expect(row).toMatchObject({ stripeSubscriptionId: payer.sub.id, amount: 898, currency: 'GBP', refundedAt: expect.any(Date) });
    expect(row.cardHash).toMatch(/^[0-9a-f]{64}$/);
    expect(row.cardHash).not.toContain(card('Rory Refund'));

    // Once only
    fake.calls.length = 0;
    expect((await payer.agent.post('/api/billing/refund').send({})).status).toBe(409);
    expect(callsTo('refunds.create')).toHaveLength(0);
  });

  it('once per account: a later subscription has none', async () => {
    const again = await member('Andy Again');
    expect((await again.agent.post('/api/billing/refund').send({})).status).toBe(200);
    // Subscribed again: not the first payment, and the account had its refund
    const next = { ...again.sub, id: `sub_it_rf_${RUN}_${++n}`, status: 'active' };
    paidInvoice(next.id, 599, card('Andy Again'));
    await prisma.subscription.update({ where: { userId: again.user.id }, data: { stripeSubscriptionId: next.id, status: null } });
    await sendSubscription(next);
    expect(await billingOf(again)).toMatchObject({ plan: 'REGULAR', status: 'active', refund: null });
    expect((await again.agent.post('/api/billing/refund').send({})).status).toBe(409);
  });

  it('once per card: the same card on another account is refused, and nothing changes', async () => {
    const first = await member('Cara Card', { fingerprint: card('shared') });
    expect((await first.agent.post('/api/billing/refund').send({})).status).toBe(200);
    const second = await member('Cody Card', { fingerprint: card('shared') });
    fake.calls.length = 0;
    const res = await second.agent.post('/api/billing/refund').send({});
    expect(res.status).toBe(409);
    expect(res.body.message).toBe(
      "That card has already had a refund on another account, so it can't be refunded here. If it's within 14 days of your payment, please contact us.",
    );
    expect(callsTo('refunds.create')).toHaveLength(0);
    expect(callsTo('subscriptions.cancel')).toHaveLength(0);
    expect(await billingOf(second)).toMatchObject({ plan: 'REGULAR', status: 'active' });
    // Still refused once the first account has gone
    await prisma.user.delete({ where: { id: first.user.id } });
    expect((await second.agent.post('/api/billing/refund').send({})).status).toBe(409);
  });

  it('a refund cut short is finished by pressing again', async () => {
    const payer = await member('Fran Finish');
    fake.cancelFails = true;
    expect((await payer.agent.post('/api/billing/refund').send({})).status).toBe(500);
    expect(callsTo('refunds.create')).toHaveLength(1);
    expect(await billingOf(payer)).toMatchObject({ status: 'active', refund: { until: expect.any(String) } });

    fake.cancelFails = false;
    const res = await payer.agent.post('/api/billing/refund').send({});
    expect(res.status).toBe(200);
    expect(data(res).refunded).toEqual({ amount: 599, currency: 'GBP' });
    // The same refund asked again, under the same key: Stripe gives it once
    expect(callsTo('refunds.create').map((c) => c.args[1].idempotencyKey)).toEqual([`plan-refund-${payer.intents[0]}`, `plan-refund-${payer.intents[0]}`]);
    expect(await prisma.planRefund.count({ where: { userId: payer.user.id } })).toBe(1);
  });
});
