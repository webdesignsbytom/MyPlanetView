// The numbers that show whether the prices are right (docs/history/HISTORY.md job 21; 19 Dec 2026, the
// user's wish: "Price numbers on the admin overview: members by plan, how free trials end, and
// cancellations by month"): a trial's ending and each subscription's start, first payment and
// end, written by the webhook (real signatures, a fake Stripe client, as trials.test.js does),
// and the admin overview's GET /api/users/admin/price-numbers. Counts are compared before and
// after, as other tests' accounts share the database.
import request from 'supertest';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';

const fake = vi.hoisted(() => ({ subscriptions: new Map(), cancelled: [], deletedCustomers: [] }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  class FakeStripe {
    constructor() {
      this.subscriptions = {
        retrieve: async (id) => fake.subscriptions.get(id),
        // A deleted account's customer: every subscription Stripe has for it is ended too
        list: async ({ customer }) => ({ data: [...fake.subscriptions.values()].filter((s) => s.customer === customer) }),
        cancel: async (id) => {
          fake.cancelled.push(id);
          return { id, status: 'canceled' };
        },
      };
      // Then the deleted account's customer goes too (the browser test run's finding 56)
      this.customers = {
        del: async (id) => {
          fake.deletedCustomers.push(id);
          return { id, deleted: true };
        },
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_price_numbers_placeholder';
Object.assign(process.env, {
  STRIPE_PRICE_REGULAR_MONTH: 'price_pn_regular_month',
  STRIPE_PRICE_REGULAR_YEAR: 'price_pn_regular_year',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_pn_premium_month',
  STRIPE_PRICE_PREMIUM_YEAR: 'price_pn_premium_year',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_pn_extra_month',
  STRIPE_PRICE_EXTRA_MAP_YEAR: 'price_pn_extra_year',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_pn_premium_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR: 'price_pn_premium_extra_year',
  STRIPE_SECRET_KEY: 'sk_test_price_numbers_placeholder',
  STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET,
});

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, data, prisma, signUp } = await import('./helpers.js');
const { endSubscriptionOfDeletedAccount } = await import('../../src/services/billing/subscriptions.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const DAY = 24 * 60 * 60 * 1000;
const seconds = (ms) => Math.floor(ms / 1000);
const eventIds = [];
const subIds = [];
let counter = 0;

let admin;

beforeAll(async () => {
  admin = await signUp('PriceNumbersAdmin');
  await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
});

afterAll(async () => {
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await prisma.subscriptionRun.deleteMany({ where: { stripeSubscriptionId: { in: subIds } } });
  await cleanUp();
});

/** A Stripe event, signed as Stripe signs it. */
async function sendEvent(type, object) {
  const id = `evt_pn_${RUN}_${++counter}`;
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  const res = await request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
  expect(res.status).toBe(200);
  return res;
}

/** A subscription on `price`, kept in the fake Stripe as it is now. */
function subscription({ userId, price, status = 'active', trialDays = null, ended = false }) {
  const id = `sub_pn_${RUN}_${++counter}`;
  subIds.push(id);
  const now = Date.now();
  const end = seconds(now + (trialDays ?? 30) * DAY);
  const sub = {
    id,
    object: 'subscription',
    customer: `cus_pn_${RUN}_${counter}`,
    status,
    currency: 'gbp',
    start_date: seconds(now - 1000),
    cancel_at_period_end: false,
    cancel_at: null,
    metadata: { userId },
    ...(trialDays == null ? {} : { trial_start: seconds(now - 1000), trial_end: end }),
    ...(ended ? { ended_at: seconds(now) } : {}),
    items: { data: [{ id: `si_${id}`, price: { id: price }, quantity: 1, current_period_end: end }] },
  };
  fake.subscriptions.set(id, sub);
  return sub;
}

/** Stripe's subscription changed: the fake keeps the new one, and the webhook is told. */
async function change(sub, changes, type = 'customer.subscription.updated') {
  const next = { ...sub, ...changes };
  fake.subscriptions.set(sub.id, next);
  await sendEvent(type, next);
  return next;
}

const priceNumbers = async () => {
  const res = await admin.agent.get('/api/users/admin/price-numbers');
  expect(res.status).toBe(200);
  return data(res).priceNumbers;
};
const planOf = (list, plan) => list.find((entry) => entry.plan === plan);
const runOf = (id) => prisma.subscriptionRun.findUnique({ where: { stripeSubscriptionId: id } });

describe('a free trial’s ending', () => {
  it('a trial that takes its first payment is paid, and its member joins this month', async () => {
    const before = await priceNumbers();
    const { user } = await signUp('PriceNumbersPaid');
    const sub = subscription({ userId: user.id, price: 'price_pn_regular_month', status: 'trialing', trialDays: 30 });
    await sendEvent('customer.subscription.created', sub);
    let trial = await prisma.planTrial.findFirst({ where: { userId: user.id, plan: 'REGULAR' } });
    expect(trial).toMatchObject({ endedAt: null, outcome: null });
    expect(await runOf(sub.id)).toMatchObject({ userId: user.id, plan: 'REGULAR', interval: 'MONTH', paidAt: null, endedAt: null });
    const running = await priceNumbers();
    expect(planOf(running.trials.recent.plans, 'REGULAR').running).toBe(planOf(before.trials.recent.plans, 'REGULAR').running + 1);
    expect(planOf(running.members.trialing.plans, 'REGULAR').count).toBe(planOf(before.members.trialing.plans, 'REGULAR').count + 1);

    await change(sub, { status: 'active' });
    trial = await prisma.planTrial.findFirst({ where: { userId: user.id, plan: 'REGULAR' } });
    expect(trial.outcome).toBe('PAID');
    expect(trial.endedAt).toBeInstanceOf(Date);
    expect((await runOf(sub.id)).paidAt).toBeInstanceOf(Date);

    const after = await priceNumbers();
    expect(planOf(after.trials.recent.plans, 'REGULAR').paid).toBe(planOf(before.trials.recent.plans, 'REGULAR').paid + 1);
    expect(planOf(after.trials.allTime.plans, 'REGULAR').paid).toBe(planOf(before.trials.allTime.plans, 'REGULAR').paid + 1);
    expect(planOf(after.members.plans, 'REGULAR').MONTH).toBe(planOf(before.members.plans, 'REGULAR').MONTH + 1);
    expect(after.months[0].joined.byPlan.REGULAR).toBe(before.months[0].joined.byPlan.REGULAR + 1);
    expect(after.months[0].joined.byInterval.MONTH).toBe(before.months[0].joined.byInterval.MONTH + 1);
  });

  it('a trial cancelled before its first payment is cancelled, and no member leaves', async () => {
    const before = await priceNumbers();
    const { user } = await signUp('PriceNumbersCancelled');
    const sub = subscription({ userId: user.id, price: 'price_pn_premium_year', status: 'trialing', trialDays: 30 });
    await sendEvent('customer.subscription.created', sub);
    await change(sub, { status: 'canceled', ended_at: seconds(Date.now()) }, 'customer.subscription.deleted');
    const trial = await prisma.planTrial.findFirst({ where: { userId: user.id, plan: 'PREMIUM' } });
    expect(trial.outcome).toBe('CANCELLED');
    const run = await runOf(sub.id);
    expect(run).toMatchObject({ plan: 'PREMIUM', interval: 'YEAR', paidAt: null });
    expect(run.endedAt).toBeInstanceOf(Date);

    const after = await priceNumbers();
    expect(planOf(after.trials.recent.plans, 'PREMIUM').cancelled).toBe(planOf(before.trials.recent.plans, 'PREMIUM').cancelled + 1);
    expect(after.months[0].left.total).toBe(before.months[0].left.total);
  });

  it('a trial still waiting on its first payment hasn’t ended', async () => {
    const { user } = await signUp('PriceNumbersPastDue');
    const sub = subscription({ userId: user.id, price: 'price_pn_regular_year', status: 'trialing', trialDays: 30 });
    await sendEvent('customer.subscription.created', sub);
    await change(sub, { status: 'past_due' });
    const trial = await prisma.planTrial.findFirst({ where: { userId: user.id, plan: 'REGULAR' } });
    expect(trial).toMatchObject({ endedAt: null, outcome: null });
    expect((await runOf(sub.id)).paidAt).toBeNull();
  });
});

describe('a member leaving', () => {
  it('a paying member who cancels leaves this month, by the plan they were on', async () => {
    const before = await priceNumbers();
    const { user } = await signUp('PriceNumbersLeaver');
    const sub = subscription({ userId: user.id, price: 'price_pn_premium_month' });
    await sendEvent('customer.subscription.created', sub);
    expect((await runOf(sub.id)).paidAt).toBeInstanceOf(Date);
    // Set to end: still paying, counted as ending
    const ending = await change(sub, { cancel_at_period_end: true });
    const mid = await priceNumbers();
    expect(planOf(mid.members.plans, 'PREMIUM').ending).toBe(planOf(before.members.plans, 'PREMIUM').ending + 1);

    await change(ending, { status: 'canceled', ended_at: seconds(Date.now()) }, 'customer.subscription.deleted');
    const run = await runOf(sub.id);
    // The deleted subscription's state says FREE; the record keeps First Class
    expect(run).toMatchObject({ plan: 'PREMIUM', interval: 'MONTH' });
    expect(run.endedAt).toBeInstanceOf(Date);
    const after = await priceNumbers();
    expect(after.months[0].left.byPlan.PREMIUM).toBe(before.months[0].left.byPlan.PREMIUM + 1);
    expect(after.months[0].left.byInterval.MONTH).toBe(before.months[0].left.byInterval.MONTH + 1);
    expect(planOf(after.members.plans, 'PREMIUM').total).toBe(planOf(before.members.plans, 'PREMIUM').total);
  });

  it('an account deleted with a live subscription ends its record too', async () => {
    const { user } = await signUp('PriceNumbersDeleted');
    const sub = subscription({ userId: user.id, price: 'price_pn_regular_month' });
    await sendEvent('customer.subscription.created', sub);
    expect(await endSubscriptionOfDeletedAccount(user.id)).toBe(true);
    expect(fake.cancelled).toContain(sub.id);
    expect((await runOf(sub.id)).endedAt).toBeInstanceOf(Date);
    expect(fake.deletedCustomers).toContain(sub.customer);
  });
});

describe('GET /api/users/admin/price-numbers', () => {
  it('is the admins’ alone', async () => {
    const { agent } = await signUp('PriceNumbersMember');
    expect((await agent.get('/api/users/admin/price-numbers')).status).toBe(403);
    expect((await anon().get('/api/users/admin/price-numbers')).status).toBe(401);
  });

  it('gives the members, the trials, twelve months and the aim', async () => {
    const view = await priceNumbers();
    expect(Object.keys(view)).toEqual(['members', 'trials', 'months', 'leavingAim']);
    expect(view.members.plans.map((p) => p.plan)).toEqual(['REGULAR', 'PREMIUM']);
    expect(Object.keys(view.trials)).toEqual(['recent', 'allTime']);
    expect(view.months).toHaveLength(12);
    expect(view.months[0].month).toBe(new Date().toISOString().slice(0, 7));
    expect(view.leavingAim).toBe(0.05);
  });
});
