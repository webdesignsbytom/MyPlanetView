// Special offers for free members (HISTORY.md job 22; docs/API.md "Special offers"): who is sent
// one and when, the email, the offer on GET /billing, Checkout's coupon, the webhook marking it
// taken, the unsubscribe link and "Your data". Stripe is faked; webhooks are signed for real.
import request from 'supertest';
import { afterAll, beforeEach, describe, expect, it, vi } from 'vitest';

// The fake Stripe's state, shared with the mock below
const fake = vi.hoisted(() => ({ calls: [], coupons: new Map(), subscriptions: new Map(), next: 1 }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  const record = (name, fn) => async (...args) => {
    fake.calls.push({ name, args });
    return fn(...args);
  };
  const missing = () => Object.assign(new Error('No such coupon'), { code: 'resource_missing', statusCode: 404 });
  class FakeStripe {
    constructor() {
      this.customers = { create: record('customers.create', (params) => ({ id: `cus_fake_${fake.next++}`, ...params })) };
      this.coupons = {
        retrieve: record('coupons.retrieve', (id) => {
          if (!fake.coupons.has(id)) throw missing();
          return fake.coupons.get(id);
        }),
        create: record('coupons.create', (params) => {
          fake.coupons.set(params.id, params);
          return params;
        }),
      };
      // Each plan price's product: the plan's
      this.prices = { retrieve: record('prices.retrieve', (id) => ({ id, product: `prod_${id.includes('premium') ? 'premium' : 'regular'}` })) };
      this.checkout = {
        sessions: {
          create: record('checkout.sessions.create', () => ({ id: `cs_fake_${fake.next++}`, url: 'https://checkout.stripe.test/c/pay/cs_deal' })),
          list: record('checkout.sessions.list', () => ({ data: [] })),
          expire: record('checkout.sessions.expire', (id) => ({ id, status: 'expired' })),
        },
      };
      this.subscriptions = {
        retrieve: record('subscriptions.retrieve', (id) => fake.subscriptions.get(id)),
        list: record('subscriptions.list', (params) => ({ data: [...fake.subscriptions.values()].filter((sub) => sub.customer === params.customer) })),
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_deal_placeholder';
const CRON = 'deal-offers-cron-secret';
// Placeholders only (test mode shape), read by the billing service when used
Object.assign(process.env, {
  STRIPE_PRICE_REGULAR_MONTH: 'price_do_regular_month',
  STRIPE_PRICE_REGULAR_YEAR: 'price_do_regular_year',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_do_premium_month',
  STRIPE_PRICE_PREMIUM_YEAR: 'price_do_premium_year',
  STRIPE_PRICE_REGULAR_FOUNDING_MONTH: 'price_do_regular_founding_month',
  STRIPE_PRICE_REGULAR_FOUNDING_YEAR: 'price_do_regular_founding_year',
  STRIPE_PRICE_PREMIUM_FOUNDING_MONTH: 'price_do_premium_founding_month',
  STRIPE_PRICE_PREMIUM_FOUNDING_YEAR: 'price_do_premium_founding_year',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_do_extra_month',
  STRIPE_PRICE_EXTRA_MAP_YEAR: 'price_do_extra_year',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_do_premium_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR: 'price_do_premium_extra_year',
  STRIPE_SECRET_KEY: 'sk_test_deal_placeholder',
  STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET,
});

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, data, givePlan, prisma, sentEmails, signUp } = await import('./helpers.js');
const { countTakenPlaces } = await import('../../src/domain/foundingPlaces.js');
const { forgetPlacesLeft } = await import('../../src/services/billing/founding.js');
const { sendDealEmails } = await import('../../src/services/billing/dealOffers.js');
const { EMAIL_LISTS, unsubscribeToken } = await import('../../src/utils/onThisDay.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const DAY = 24 * 60 * 60 * 1000;
const COUPON = 'special-offer-25-forever';
// Rows standing in for other people's founding places
const FILLER = `filler_deal_${RUN}`;
const eventIds = [];
const userIds = [];
let eventCounter = 0;

afterAll(async () => {
  delete globalThis.__memoryQuotaLeft;
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await prisma.foundingPlace.deleteMany({ where: { OR: [{ subscriptionRef: FILLER }, { userId: { in: userIds } }] } });
  forgetPlacesLeft();
  await cleanUp();
});

beforeEach(() => {
  fake.calls.length = 0;
  delete globalThis.__memoryQuotaLeft;
});

const secret = () => process.env.BETTER_AUTH_SECRET;
const callsTo = (name) => fake.calls.filter((c) => c.name === name);
const offersTo = (email) => sentEmails().filter((e) => e.template === 'dealEmail' && e.to === email);
const offersOf = (userId) => prisma.dealOffer.findMany({ where: { userId }, orderBy: { sentAt: 'asc' } });
const checkoutFor = (userId) => callsTo('checkout.sessions.create').map((c) => c.args[0]).filter((p) => p.client_reference_id === userId).at(-1);

/** The founding places taken, up to `taken` (other people's, paid for good). */
// `at`: the day they're counted on. A place other tests left held (an unpaid trial's) lapses in
// time, so a run months on counts only the paid ones (26 Dec 2026: failed after trial tests)
async function fillPlacesTo(taken, at = new Date()) {
  await prisma.foundingPlace.deleteMany({ where: { subscriptionRef: FILLER } });
  const missing = taken - (await countTakenPlaces(at));
  if (missing > 0) await prisma.foundingPlace.createMany({ data: Array.from({ length: missing }, () => ({ paidAt: new Date(), subscriptionRef: FILLER })) });
  forgetPlacesLeft();
}

/** A free member: signed up `daysAgo`, and whether they ticked "Email me special offers". */
async function member(label, { daysAgo = 40, yes = true, verified = true } = {}) {
  const account = await signUp(label, { verified });
  userIds.push(account.user.id);
  const createdAt = new Date(Date.now() - daysAgo * DAY);
  await prisma.user.update({ where: { id: account.user.id }, data: { createdAt } });
  if (yes) {
    await prisma.profile.upsert({
      where: { userId: account.user.id },
      create: { userId: account.user.id, offerEmails: true, offerEmailsAt: createdAt, offerEmailsVia: 'sign-up' },
      update: { offerEmails: true, offerEmailsAt: createdAt, offerEmailsVia: 'sign-up' },
    });
  }
  return account;
}

/** An offer straight into the table (the run sends one only once a day per account). */
const offerFor = (userId, { daysLeft = 5 } = {}) => {
  const endsAt = new Date(Date.now() + daysLeft * DAY);
  return prisma.dealOffer.create({ data: { userId, percentOff: 25, sentAt: new Date(endsAt.getTime() - 7 * DAY), endsAt } });
};

/** A Stripe event, signed as Stripe signs it. */
async function sendEvent(type, object) {
  const id = `evt_do_${RUN}_${++eventCounter}`;
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  const res = await request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
  expect(res.status).toBe(200);
}

describe('sending the offers', () => {
  it('waits while a founding place is left', async () => {
    const waiting = await member('Deal waiting');
    await fillPlacesTo(249);
    expect(await sendDealEmails()).toMatchObject({ waiting: true, sent: 0 });
    expect(await offersOf(waiting.user.id)).toEqual([]);
    expect(offersTo(waiting.email)).toEqual([]);
  });

  it('goes to free members who said yes, a month in, at most one every 90 days', async () => {
    await fillPlacesTo(250);
    const yes = await member('Deal yes');
    const newcomer = await member('Deal newcomer', { daysAgo: 10 });
    const no = await member('Deal no', { yes: false });
    const unverified = await member('Deal unverified', { verified: false });
    const paying = await member('Deal paying');
    await givePlan(paying.user.id, { plan: 'REGULAR' });
    const gifted = await member('Deal gifted');
    await prisma.planGrant.create({ data: { userId: gifted.user.id, plan: 'REGULAR', startsAt: new Date(Date.now() - DAY), endsAt: new Date(Date.now() + 30 * DAY), reason: 'A gift' } });

    const now = new Date();
    const totals = await sendDealEmails({ now });
    expect(totals).toMatchObject({ waiting: false, quotaReached: false });
    const [offer] = await offersOf(yes.user.id);
    expect(offer).toMatchObject({ percentOff: 25, takenAt: null, plan: null });
    // To the end of its seventh day, UTC, the day it went the first
    const firstDay = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
    expect(offer.endsAt.getTime()).toBe(firstDay + 7 * DAY);
    for (const other of [newcomer, no, unverified, paying, gifted]) {
      expect(await offersOf(other.user.id)).toEqual([]);
      expect(offersTo(other.email)).toEqual([]);
    }

    const [email] = offersTo(yes.email);
    expect(email.kind).toBe('memory');
    expect(email.subject).toBe('25% off Business or First Class, for as long as you keep it');
    expect(email.context.greeting).toBe('Hello Deal,');
    expect(email.context.plans[0]).toEqual({ name: 'Business', month: '£4.49', year: '£35.99', usualMonth: '£5.99', usualYear: '£47.99' });
    expect(email.context.offerUrl).toMatch(/\/account\?utm_source=email&utm_medium=email&utm_campaign=special-offer#account-plan$/);
    expect(email.context.unsubscribeUrl).toMatch(/\/unsubscribe\?u=.+&t=.+&l=offers$/);
    expect(email.headers['List-Unsubscribe']).toMatch(/^<.+\/api\/emails\/unsubscribe\?u=.+&t=.+&l=offers>$/);

    // The same day again, and 89 days on: nothing more. 91 days on: the next one
    await sendDealEmails({ now });
    await sendDealEmails({ now: new Date(now.getTime() + 89 * DAY) });
    expect(await offersOf(yes.user.id)).toHaveLength(1);
    // Every place still taken then, whatever other tests left held
    await fillPlacesTo(250, new Date(now.getTime() + 91 * DAY));
    await sendDealEmails({ now: new Date(now.getTime() + 91 * DAY) });
    expect(await offersOf(yes.user.id)).toHaveLength(2);
    expect(offersTo(yes.email)).toHaveLength(2);
  });

  it('keeps no offer whose email didn’t go, and stops at Resend’s quota', async () => {
    await fillPlacesTo(250);
    const refused = await member('Deal refused');
    globalThis.__memoryQuotaLeft = 0;
    const totals = await sendDealEmails();
    expect(totals).toMatchObject({ quotaReached: true, complete: false, sent: 0 });
    expect(await offersOf(refused.user.id)).toEqual([]);
    delete globalThis.__memoryQuotaLeft;
    await sendDealEmails();
    expect(await offersOf(refused.user.id)).toHaveLength(1);
  });

  it('runs in the daily emails call, which reports it', async () => {
    await fillPlacesTo(250);
    const daily = await member('Deal daily');
    process.env.CRON_SECRET = CRON;
    const res = await anon().get('/api/emails/on-this-day/cron').set('Authorization', `Bearer ${CRON}`);
    expect(res.status).toBe(200);
    expect(data(res).deals).toMatchObject({ waiting: false, quotaReached: false });
    expect(offersTo(daily.email)).toHaveLength(1);
  });
});

describe('taking the offer', () => {
  it('shows on GET /billing and /billing/deal while it runs', async () => {
    await fillPlacesTo(250);
    const { agent, user } = await member('Deal shown', { yes: false });
    expect(data(await agent.get('/api/billing')).deal).toBeNull();
    expect(data(await agent.get('/api/billing/deal'))).toEqual({ deal: null });

    const offer = await offerFor(user.id);
    const deal = { id: offer.id, percentOff: 25, endsAt: offer.endsAt.toISOString(), currency: 'GBP', prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };
    expect(data(await agent.get('/api/billing')).deal).toEqual(deal);
    expect(data(await agent.get('/api/billing/deal'))).toEqual({ deal });
    expect((await anon().get('/api/billing/deal')).status).toBe(401);

    // Ended: gone
    await prisma.dealOffer.update({ where: { id: offer.id }, data: { endsAt: new Date(Date.now() - 1000) } });
    expect(data(await agent.get('/api/billing')).deal).toBeNull();
  });

  it('Checkout takes it as the coupon, made once on the plans alone, and the webhook marks it taken', async () => {
    await fillPlacesTo(250);
    fake.coupons.clear();
    const { agent, user } = await member('Deal taken');
    const offer = await offerFor(user.id);

    expect((await agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'YEAR' })).status).toBe(200);
    const params = checkoutFor(user.id);
    expect(params.line_items).toEqual([{ price: 'price_do_premium_year', quantity: 1 }]);
    expect(params.discounts).toEqual([{ coupon: COUPON }]);
    expect(params.subscription_data.metadata).toMatchObject({ userId: user.id, deal: offer.id });
    expect(params.subscription_data.metadata.founding).toBeUndefined();
    const [create] = callsTo('coupons.create');
    expect(create.args[0]).toEqual({
      id: COUPON,
      percent_off: 25,
      duration: 'forever',
      name: 'Special offer: 25% off for as long as you keep it',
      applies_to: { products: ['prod_regular', 'prod_premium'] },
    });

    // A second Checkout finds the coupon made
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('coupons.create')).toHaveLength(1);
    expect(checkoutFor(user.id).discounts).toEqual([{ coupon: COUPON }]);

    const sub = {
      id: `sub_do_${user.id}`,
      object: 'subscription',
      customer: `cus_do_${user.id}`,
      status: 'active',
      cancel_at_period_end: false,
      cancel_at: null,
      metadata: { userId: user.id, deal: offer.id },
      items: { data: [{ id: `si_do_${user.id}`, price: { id: 'price_do_premium_year' }, quantity: 1, current_period_end: Math.floor((Date.now() + 365 * DAY) / 1000) }] },
    };
    fake.subscriptions.set(sub.id, sub);
    await sendEvent('customer.subscription.created', sub);
    const taken = await prisma.dealOffer.findUnique({ where: { id: offer.id } });
    expect(taken.plan).toBe('PREMIUM');
    expect(taken.takenAt).not.toBeNull();
    expect(taken.subscriptionRef).toBe(sub.id);
    // No offer now, and the one kept says what they pay
    const billing = data(await agent.get('/api/billing'));
    expect(billing.deal).toBeNull();
    expect(billing.dealKept).toEqual({ percentOff: 25, since: taken.takenAt.toISOString() });

    // A later subscription (after this one ended) doesn't have it
    await prisma.subscription.update({ where: { userId: user.id }, data: { stripeSubscriptionId: `sub_do_later_${user.id}` } });
    expect(data(await agent.get('/api/billing')).dealKept).toBeNull();
    await prisma.subscription.update({ where: { userId: user.id }, data: { stripeSubscriptionId: sub.id } });

    // Once only: a later event leaves the day it was taken
    await sendEvent('customer.subscription.updated', sub);
    expect((await prisma.dealOffer.findUnique({ where: { id: offer.id } })).takenAt).toEqual(taken.takenAt);
  });

  it('a free trial started while it runs ends in the offer’s price', async () => {
    await fillPlacesTo(250);
    const { agent, user } = await member('Deal trial');
    const offer = await offerFor(user.id);
    expect((await agent.post('/api/billing/trials').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    const params = checkoutFor(user.id);
    expect(params.subscription_data.trial_period_days).toBeGreaterThanOrEqual(30);
    expect(params.discounts).toEqual([{ coupon: COUPON }]);
    expect(params.subscription_data.metadata.deal).toBe(offer.id);
  });

  it('never goes with the founding price, nor once ended', async () => {
    await fillPlacesTo(249);
    const founding = await member('Deal founding');
    await offerFor(founding.user.id);
    expect((await founding.agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    const params = checkoutFor(founding.user.id);
    expect(params.line_items[0].price).toBe('price_do_regular_founding_month');
    expect(params.discounts).toBeUndefined();
    expect(params.subscription_data.metadata.deal).toBeUndefined();

    await fillPlacesTo(250);
    const ended = await member('Deal ended');
    await offerFor(ended.user.id, { daysLeft: -1 });
    expect((await ended.agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(checkoutFor(ended.user.id).discounts).toBeUndefined();
  });
});

describe('stopping them', () => {
  it('the email’s link turns them off without signing in, kept as said by unsubscribing', async () => {
    const { user } = await member('Deal stop');
    const u = encodeURIComponent(user.id);
    const t = unsubscribeToken(user.id, secret(), EMAIL_LISTS.offers);
    // Another list's token, or none, isn't enough
    expect((await anon().post(`/api/emails/unsubscribe?u=${u}&t=${unsubscribeToken(user.id, secret(), EMAIL_LISTS.tripShare)}&l=offers`)).status).toBe(400);
    const res = await anon().post(`/api/emails/unsubscribe?u=${u}&t=${t}&l=offers`);
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ offers: false });
    const profile = await prisma.profile.findUnique({ where: { userId: user.id } });
    expect(profile).toMatchObject({ offerEmails: false, offerEmailsVia: 'unsubscribe', onThisDayEmails: true, tripShareEmails: true });
    // Then none are sent
    await fillPlacesTo(250);
    await sendDealEmails();
    expect(await offersOf(user.id)).toEqual([]);
  });

  it('a gone account’s link answers as done', async () => {
    const t = unsubscribeToken('gone-account', secret(), EMAIL_LISTS.offers);
    expect((await anon().post(`/api/emails/unsubscribe?u=gone-account&t=${t}&l=offers`)).status).toBe(200);
  });
});

it('"Your data" lists the offers sent', async () => {
  const { agent, user } = await member('Deal export');
  const offer = await offerFor(user.id);
  const file = data(await agent.get('/api/users/export'));
  expect(file.account.specialOffers).toEqual([{ percentOff: 25, sent: offer.sentAt.toISOString(), ends: offer.endsAt.toISOString(), taken: null, plan: null }]);
});
