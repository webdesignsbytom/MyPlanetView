// The founding members' price (docs/API.md "Founding members' price"; job 14): Business £4.49 /
// £35.99 and First Class £5.99 / £47.99 for the first 250 paying members, kept while they keep paying.
// The server counts the places under a lock. Against a fake Stripe client, the webhook with real
// signatures (the SDK's own signing code), as trials.test.js does.
import request from 'supertest';
import { afterAll, beforeEach, describe, expect, it, vi } from 'vitest';

// A fake Stripe: records each call and keeps subscriptions in memory
const fake = vi.hoisted(() => ({ calls: [], subscriptions: new Map(), next: 1 }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  const record = (name, fn) => async (...args) => {
    fake.calls.push({ name, args });
    return fn(...args);
  };
  // Stripe's update: lines with an id change, the rest are added
  const update = (id, params) => {
    const sub = fake.subscriptions.get(id);
    let items = [...sub.items.data];
    for (const change of params.items ?? []) {
      if (change.id) items = items.map((item) => (item.id === change.id ? { ...item, price: { id: change.price }, quantity: change.quantity ?? item.quantity } : item));
      else items.push({ id: `si_fake_${fake.next++}`, price: { id: change.price }, quantity: change.quantity ?? 1, current_period_end: sub.items.data[0]?.current_period_end });
    }
    const updated = { ...sub, items: { data: items } };
    fake.subscriptions.set(id, updated);
    return updated;
  };
  class FakeStripe {
    constructor() {
      this.customers = { create: record('customers.create', (params) => ({ id: `cus_fake_${fake.next++}`, ...params })) };
      this.checkout = {
        sessions: {
          create: record('checkout.sessions.create', () => ({ id: `cs_fake_${fake.next++}`, url: 'https://checkout.stripe.test/c/pay/cs_founding' })),
          list: record('checkout.sessions.list', () => ({ data: [] })),
          expire: record('checkout.sessions.expire', (id) => ({ id, status: 'expired' })),
        },
      };
      this.subscriptions = {
        retrieve: record('subscriptions.retrieve', (id) => fake.subscriptions.get(id)),
        list: record('subscriptions.list', (params) => ({ data: [...fake.subscriptions.values()].filter((sub) => sub.customer === params.customer) })),
        update: record('subscriptions.update', update),
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_founding_placeholder';
const CRON = 'founding-cron-secret';
// Placeholders only (test mode shape), read by the billing service when used
Object.assign(process.env, {
  STRIPE_PRICE_REGULAR_MONTH: 'price_fo_regular_month',
  STRIPE_PRICE_REGULAR_YEAR: 'price_fo_regular_year',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_fo_premium_month',
  STRIPE_PRICE_PREMIUM_YEAR: 'price_fo_premium_year',
  STRIPE_PRICE_REGULAR_FOUNDING_MONTH: 'price_fo_regular_founding_month',
  STRIPE_PRICE_REGULAR_FOUNDING_YEAR: 'price_fo_regular_founding_year',
  STRIPE_PRICE_PREMIUM_FOUNDING_MONTH: 'price_fo_premium_founding_month',
  STRIPE_PRICE_PREMIUM_FOUNDING_YEAR: 'price_fo_premium_founding_year',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_fo_extra_month',
  STRIPE_PRICE_EXTRA_MAP_YEAR: 'price_fo_extra_year',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_fo_premium_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR: 'price_fo_premium_extra_year',
  STRIPE_SECRET_KEY: 'sk_test_founding_placeholder',
  STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET,
});

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, data, givePlan, prisma, sentEmails, signUp } = await import('./helpers.js');
const { countTakenPlaces } = await import('../../src/domain/foundingPlaces.js');
const { forgetPlacesLeft } = await import('../../src/services/billing/founding.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const MINUTE = 60 * 1000;
const DAY = 24 * 60 * MINUTE;
// Rows standing in for other people's places (a deleted account's paid place has no user)
const FILLER = `filler_${RUN}`;
const eventIds = [];
const userIds = [];
let eventCounter = 0;

afterAll(async () => {
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await prisma.foundingPlace.deleteMany({ where: { OR: [{ subscriptionRef: FILLER }, { userId: { in: userIds } }] } });
  await cleanUp();
});

beforeEach(async () => {
  fake.calls.length = 0;
  await prisma.foundingPlace.deleteMany({ where: { subscriptionRef: FILLER } });
  forgetPlacesLeft();
});

const callsTo = (name) => fake.calls.filter((c) => c.name === name);
const billingOf = async (agent) => data(await agent.get('/api/billing'));
const seconds = (ms) => Math.floor(ms / 1000);

async function member(label) {
  const account = await signUp(label);
  userIds.push(account.user.id);
  return account;
}

/** Other people's places, until `taken` count (paid ones, for good). */
async function fillTo(taken) {
  const missing = taken - (await countTakenPlaces());
  if (missing > 0) await prisma.foundingPlace.createMany({ data: Array.from({ length: missing }, () => ({ paidAt: new Date(), subscriptionRef: FILLER })) });
  forgetPlacesLeft();
}

/** A Stripe event, signed as Stripe signs it. */
async function sendEvent(type, object) {
  const id = `evt_fo_${RUN}_${++eventCounter}`;
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  const res = await request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
  expect(res.status).toBe(200);
  return res;
}

/** A Stripe subscription, kept in the fake, with its lines as [priceId, quantity]. */
function subscription({ id, customer, userId, status = 'active', lines, trialDays = null }) {
  const now = Date.now();
  const end = seconds(now + (trialDays ?? 30) * DAY);
  const sub = {
    id,
    object: 'subscription',
    customer,
    status,
    cancel_at_period_end: false,
    cancel_at: null,
    metadata: { userId },
    ...(trialDays == null ? {} : { trial_start: seconds(now), trial_end: end }),
    items: { data: lines.map(([price, quantity], i) => ({ id: `si_${id}_${i}`, price: { id: price }, quantity, current_period_end: end })) },
  };
  fake.subscriptions.set(id, sub);
  return sub;
}

/** The last Checkout's line items and settings for an account. */
const checkoutFor = (userId) => callsTo('checkout.sessions.create').map((c) => c.args[0]).filter((p) => p.client_reference_id === userId).at(-1);

/** A founding member of `plan`: a Checkout on the founding price, then Stripe's first payment. */
async function foundingMember(label, plan = 'REGULAR', interval = 'MONTH') {
  const account = await member(label);
  expect((await account.agent.post('/api/billing/checkout').send({ plan, interval })).status).toBe(200);
  const price = checkoutFor(account.user.id).line_items[0].price;
  expect(price).toMatch(/_founding_/);
  const sub = subscription({ id: `sub_fo_${account.user.id}`, customer: `cus_fo_${account.user.id}`, userId: account.user.id, lines: [[price, 1]] });
  await sendEvent('customer.subscription.created', sub);
  return { ...account, sub };
}

describe('the offer as the Pricing page shows it', () => {
  it('is counted for anyone, kept a minute, and off without all four founding prices', async () => {
    const left = 250 - (await countTakenPlaces());
    const res = await anon().get('/api/billing/founding');
    expect(res.status).toBe(200);
    expect(res.headers['cache-control']).toBe('public, max-age=60');
    // US dollars unless a currency is asked for (docs/API.md "Prices in your currency")
    expect(data(res).founding).toEqual({
      places: 250,
      left,
      currency: 'USD',
      prices: { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } },
    });
    expect(data(await anon().get('/api/billing/founding?currency=gbp')).founding).toEqual({
      places: 250,
      left,
      currency: 'GBP',
      prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } },
    });

    // Three more taken: the kept count stands for its minute, then the new one shows
    await prisma.foundingPlace.createMany({ data: Array.from({ length: 3 }, () => ({ paidAt: new Date(), subscriptionRef: FILLER })) });
    expect(data(await anon().get('/api/billing/founding')).founding.left).toBe(left);
    forgetPlacesLeft();
    expect(data(await anon().get('/api/billing/founding')).founding.left).toBe(left - 3);

    const price = process.env.STRIPE_PRICE_PREMIUM_FOUNDING_YEAR;
    delete process.env.STRIPE_PRICE_PREMIUM_FOUNDING_YEAR;
    try {
      expect(data(await anon().get('/api/billing/founding')).founding).toBeNull();
      const someone = await member('Founding offer off');
      expect((await billingOf(someone.agent)).founding).toBeNull();
      expect((await someone.agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'YEAR' })).status).toBe(200);
      expect(checkoutFor(someone.user.id).line_items).toEqual([{ price: 'price_fo_premium_year', quantity: 1 }]);
      expect(await prisma.foundingPlace.findUnique({ where: { userId: someone.user.id } })).toBeNull();
    } finally {
      process.env.STRIPE_PRICE_PREMIUM_FOUNDING_YEAR = price;
    }
  });
});

describe('claiming a place', () => {
  it('a Checkout holds a place for its hour, and the first payment keeps it for good', async () => {
    const { agent, user } = await member('Founding checkout');
    const before = await billingOf(agent);
    expect(before.founding).toMatchObject({ places: 250, standing: null, since: null, applies: true });
    // The usual prices stay the usual prices: the founding ones are the offer's
    expect(before.prices.plans.REGULAR).toEqual({ MONTH: 599, YEAR: 4799 });

    const start = Date.now();
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'YEAR' })).status).toBe(200);
    const params = checkoutFor(user.id);
    expect(params.line_items).toEqual([{ price: 'price_fo_regular_founding_year', quantity: 1 }]);
    expect(params.subscription_data.metadata).toMatchObject({ userId: user.id, founding: '1' });
    // The Checkout expires after an hour, and the place is held a little longer
    expect(params.expires_at * 1000).toBeGreaterThanOrEqual(start + 60 * MINUTE - 2000);
    expect(params.expires_at * 1000).toBeLessThanOrEqual(Date.now() + 60 * MINUTE);
    const held = await prisma.foundingPlace.findUnique({ where: { userId: user.id } });
    expect(held).toMatchObject({ paidAt: null, endedAt: null });
    expect(held.holdUntil.getTime()).toBeGreaterThan(params.expires_at * 1000);
    expect((await billingOf(agent)).founding).toMatchObject({ standing: 'HELD', applies: true, left: before.founding.left - 1 });

    const sub = subscription({ id: `sub_fo_${RUN}_checkout`, customer: `cus_fo_${RUN}_checkout`, userId: user.id, lines: [['price_fo_regular_founding_year', 1]] });
    await sendEvent('customer.subscription.created', sub);
    const billing = await billingOf(agent);
    expect(billing).toMatchObject({ plan: 'REGULAR', status: 'active', interval: 'YEAR' });
    expect(billing.founding).toMatchObject({ standing: 'MEMBER', applies: true, left: before.founding.left - 1 });
    expect(new Date(billing.founding.since).getTime()).toBeGreaterThanOrEqual(start - 1000);
    expect(await prisma.foundingPlace.findUnique({ where: { userId: user.id } })).toMatchObject({ holdUntil: null, subscriptionRef: sub.id, endedAt: null });
    expect((await prisma.foundingPlace.findUnique({ where: { userId: user.id } })).paidAt).toBeInstanceOf(Date);
  });

  it('two Checkouts at once for the 250th place: one gets it, the other the usual price', async () => {
    await fillTo(249);
    const first = await member('Founding race one');
    const second = await member('Founding race two');
    const replies = await Promise.all([
      first.agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' }),
      second.agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' }),
    ]);
    expect(replies.map((r) => r.status)).toEqual([200, 200]);
    const prices = [first, second].map((a) => checkoutFor(a.user.id).line_items[0].price);
    expect([...prices].sort()).toEqual(['price_fo_regular_founding_month', 'price_fo_regular_month']);
    expect(await countTakenPlaces()).toBe(250);

    const [winner, loser] = prices[0] === 'price_fo_regular_founding_month' ? [first, second] : [second, first];
    expect(checkoutFor(loser.user.id).expires_at).toBeUndefined();
    expect(checkoutFor(loser.user.id).subscription_data.metadata.founding).toBeUndefined();
    expect((await billingOf(winner.agent)).founding).toMatchObject({ standing: 'HELD', left: 0, applies: true });
    expect((await billingOf(loser.agent)).founding).toMatchObject({ standing: null, left: 0, applies: false });
    forgetPlacesLeft();
    expect(data(await anon().get('/api/billing/founding')).founding.left).toBe(0);

    // The winner's Checkout is never finished: its hold runs out and the place goes back
    await prisma.foundingPlace.update({ where: { userId: winner.user.id }, data: { holdUntil: new Date(Date.now() - MINUTE) } });
    expect((await billingOf(loser.agent)).founding).toMatchObject({ left: 1, applies: true });
    expect((await loser.agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(checkoutFor(loser.user.id).line_items[0].price).toBe('price_fo_regular_founding_month');
    expect((await billingOf(winner.agent)).founding).toMatchObject({ standing: null, left: 0, applies: false });

    // The daily clean-up deletes a hold a day after it ran out
    await prisma.foundingPlace.update({ where: { userId: winner.user.id }, data: { holdUntil: new Date(Date.now() - 2 * DAY) } });
    process.env.CRON_SECRET = CRON;
    const cleanup = await anon().get('/api/media-services/cron/cleanup-orphans').set('Authorization', `Bearer ${CRON}`);
    expect(data(cleanup).lapsedFoundingHolds).toBeGreaterThanOrEqual(1);
    expect(await prisma.foundingPlace.findUnique({ where: { userId: winner.user.id } })).toBeNull();
    expect(await prisma.foundingPlace.findUnique({ where: { userId: loser.user.id } })).not.toBeNull();
  });
});

describe('a trial on the founding price', () => {
  it('ends in the founding price while places are left; cancelled, it gives its place back when it ends', async () => {
    const { agent, user } = await member('Founding trial');
    const left = (await billingOf(agent)).founding.left;
    expect((await agent.post('/api/billing/trials').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    const params = checkoutFor(user.id);
    expect(params).toMatchObject({
      line_items: [{ price: 'price_fo_premium_founding_month', quantity: 1 }],
      payment_method_collection: 'always',
      subscription_data: { metadata: { userId: user.id, founding: '1' }, trial_period_days: 30 },
    });

    const sub = subscription({
      id: `sub_fo_${RUN}_trial`,
      customer: `cus_fo_${RUN}_trial`,
      userId: user.id,
      status: 'trialing',
      lines: [['price_fo_premium_founding_month', 1]],
      trialDays: 30,
    });
    await sendEvent('customer.subscription.created', sub);
    const billing = await billingOf(agent);
    expect(billing.trial).toMatchObject({ plan: 'PREMIUM', founding: true });
    expect(billing.founding).toMatchObject({ standing: 'HELD', left: left - 1 });
    expect(data(await agent.get('/api/billing/trial')).trial).toMatchObject({ plan: 'PREMIUM', founding: true });
    // Held until the trial ends, and a month after while the first payment is tried
    const place = await prisma.foundingPlace.findUnique({ where: { userId: user.id } });
    expect(place).toMatchObject({ subscriptionRef: sub.id, paidAt: null });
    expect(place.holdUntil.getTime()).toBe((sub.trial_end * 1000) + 30 * DAY);

    // Cancelled: it runs to its end, the place still held (it could be taken back up)
    const cancelled = { ...sub, cancel_at_period_end: true };
    fake.subscriptions.set(sub.id, cancelled);
    await sendEvent('customer.subscription.updated', cancelled);
    expect((await billingOf(agent)).founding).toMatchObject({ standing: 'HELD' });

    // The trial ends unpaid: the place goes back
    const ended = { ...cancelled, status: 'canceled' };
    fake.subscriptions.set(sub.id, ended);
    await sendEvent('customer.subscription.deleted', ended);
    expect(await prisma.foundingPlace.findUnique({ where: { userId: user.id } })).toBeNull();
    expect((await billingOf(agent)).founding).toMatchObject({ standing: null, left, applies: true });
  });

  it("the reminder before the first payment names the founding members' price", async () => {
    process.env.CRON_SECRET = CRON;
    const { user } = await member('Founding reminder');
    const endsAt = new Date(Date.now() + 6.9 * DAY);
    await givePlan(user.id, { plan: 'REGULAR', status: 'trialing' });
    await prisma.subscription.update({ where: { userId: user.id }, data: { currentPeriodEnd: endsAt } });
    await prisma.planTrial.create({ data: { userId: user.id, plan: 'REGULAR', startedAt: new Date(endsAt.getTime() - 30 * DAY), endsAt } });
    await prisma.foundingPlace.create({ data: { userId: user.id, holdUntil: new Date(endsAt.getTime() + 30 * DAY) } });
    expect((await anon().get('/api/emails/on-this-day/cron').set('Authorization', `Bearer ${CRON}`)).status).toBe(200);
    const [email] = sentEmails().filter((e) => e.kind === 'billing' && e.to === user.email);
    expect(email.context.charge).toMatch(/^From \w+ \d+ \w+, Business is £4\.49 a month, your founding member’s price for as long as you keep paying, paid with the card you gave\.$/);
  });
});

describe("keeping and losing a founding member's price", () => {
  it('a member keeps it on a change of plan, even with no places left; anyone else then pays the usual price', async () => {
    const { agent, user, sub } = await foundingMember('Founding changer');
    await fillTo(250);
    expect((await billingOf(agent)).founding).toMatchObject({ standing: 'MEMBER', left: 0, applies: true });

    const res = await agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'MONTH' });
    expect(res.status).toBe(200);
    const [id, params] = callsTo('subscriptions.update').at(-1).args;
    expect(id).toBe(sub.id);
    expect(params.items).toEqual([{ id: `si_${sub.id}_0`, price: 'price_fo_premium_founding_month', quantity: 1 }]);
    expect(data(res).billing).toMatchObject({ plan: 'PREMIUM', founding: { standing: 'MEMBER' } });
    expect(await prisma.foundingPlace.findUnique({ where: { userId: user.id } })).toMatchObject({ subscriptionRef: sub.id, endedAt: null });

    // A subscriber on the usual price changing plan now: no place left for them
    const usual = await member('Founding usual changer');
    await givePlan(usual.user.id, { plan: 'REGULAR' });
    subscription({ id: `sub_it_${usual.user.id}`, customer: `cus_it_${usual.user.id}`, userId: usual.user.id, lines: [['price_fo_regular_month', 1]] });
    expect((await usual.agent.post('/api/billing/change-plan').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('subscriptions.update').at(-1).args[1].items[0].price).toBe('price_fo_premium_month');
    expect(await prisma.foundingPlace.findUnique({ where: { userId: usual.user.id } })).toBeNull();
  });

  it('an ended subscription loses it for good, its place still counted', async () => {
    const { agent, user, sub } = await foundingMember('Founding leaver');
    const taken = await countTakenPlaces();
    const ended = { ...sub, status: 'canceled' };
    fake.subscriptions.set(sub.id, ended);
    await sendEvent('customer.subscription.deleted', ended);

    const place = await prisma.foundingPlace.findUnique({ where: { userId: user.id } });
    expect(place.endedAt).toBeInstanceOf(Date);
    expect(place.paidAt).toBeInstanceOf(Date);
    expect(await countTakenPlaces()).toBe(taken);
    const billing = await billingOf(agent);
    expect(billing.founding).toMatchObject({ standing: 'LOST', applies: false });
    expect(billing.founding.left).toBeGreaterThan(0);

    // Back later: the usual price, though places are left
    expect((await agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    const params = checkoutFor(user.id);
    expect(params.line_items).toEqual([{ price: 'price_fo_regular_month', quantity: 1 }]);
    expect(params.subscription_data.metadata.founding).toBeUndefined();
    expect(params.expires_at).toBeUndefined();
  });

  it("another subscription's end (a duplicate, an old one) leaves a member's place alone", async () => {
    const { agent, user } = await foundingMember('Founding duplicate');
    const other = { id: `sub_fo_${RUN}_old`, object: 'subscription', customer: `cus_fo_${user.id}`, status: 'canceled', metadata: { userId: user.id }, items: { data: [] } };
    fake.subscriptions.set(other.id, other);
    await sendEvent('customer.subscription.deleted', other);
    expect((await billingOf(agent)).founding).toMatchObject({ standing: 'MEMBER' });
  });
});
