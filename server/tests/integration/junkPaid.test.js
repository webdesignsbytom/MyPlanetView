// The paid features with junk (26 Dec 2026, the test audit). junkInput.test.js runs with Stripe
// and the shop turned off, so their routes answer 503 before reading anything. Here a fake
// Stripe that answers every call, and the in-memory Printful (setup.js), turn them on, and every
// billing, gift and shop route gets the same junk (junk.js): never a 500. The webhooks' junk
// stops at their signature checks, which this reaches; only Stripe and Printful can sign.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';

// Every Stripe call answers one object shaped like whatever it asked for: a subscription with
// one line, a Checkout or portal session, a price, a coupon, an empty list
vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  let next = 0;
  const answer = () => ({
    id: `fake_${++next}`,
    object: 'fake',
    url: 'https://checkout.stripe.test/c/pay/fake',
    status: 'active',
    customer: 'cus_fake',
    metadata: {},
    cancel_at_period_end: false,
    current_period_end: 1893456000,
    items: { data: [{ id: 'si_fake', price: { id: 'price_it_regular_month', recurring: { interval: 'month' } }, quantity: 1, current_period_end: 1893456000 }] },
    unit_amount: 599,
    currency: 'gbp',
    recurring: { interval: 'month' },
    percent_off: 25,
    data: [],
    has_more: false,
  });
  // stripe.<anything>.<anything>(...) -> answer(); never a thenable, so it can be awaited whole
  const namespace = () => new Proxy(async () => answer(), { get: (_, prop) => (prop === 'then' ? undefined : namespace()) });
  class FakeStripe {
    constructor() {
      return namespace();
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

Object.assign(process.env, {
  STRIPE_SECRET_KEY: 'sk_test_it_junk',
  STRIPE_WEBHOOK_SECRET: 'whsec_it_junk',
  STRIPE_PRICE_REGULAR_MONTH: 'price_it_regular_month',
  STRIPE_PRICE_REGULAR_YEAR: 'price_it_regular_year',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_it_premium_month',
  STRIPE_PRICE_PREMIUM_YEAR: 'price_it_premium_year',
  STRIPE_PRICE_REGULAR_FOUNDING_MONTH: 'price_it_regular_founding_month',
  STRIPE_PRICE_REGULAR_FOUNDING_YEAR: 'price_it_regular_founding_year',
  STRIPE_PRICE_PREMIUM_FOUNDING_MONTH: 'price_it_premium_founding_month',
  STRIPE_PRICE_PREMIUM_FOUNDING_YEAR: 'price_it_premium_founding_year',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_it_extra_month',
  STRIPE_PRICE_EXTRA_MAP_YEAR: 'price_it_extra_year',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_it_premium_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR: 'price_it_premium_extra_year',
  PRINTFUL_API_KEY: 'pf_it_junk',
  PRINTFUL_STORE_ID: '123',
  PRINTFUL_WEBHOOK_TOKEN: 'printful-token-it-junk',
  SHOP_BASE_CURRENCY: 'GBP',
  SHOP_PRINT_TEST_ORDERS: 'true',
});

const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, defaultMapOf, givePlan, prisma, signUp } = await import('./helpers.js');
const { routesOf } = await import('../routeList.js');
const { probeRoute } = await import('./junk.js');

afterAll(cleanUp);

const isPaid = (route) =>
  ['/api/billing', '/api/shop', '/api/gifts'].some((prefix) => route.path.startsWith(prefix)) ||
  route.path.includes('/admin/shop-orders') ||
  route.path.includes('/admin/plan-grants');
const paid = routesOf(app).routes.filter(isPaid);

describe('junk sent to the paid features, switched on', () => {
  let member;
  let subscriber;
  let real;

  beforeAll(async () => {
    // Someone with no plan yet, and an admin with a live subscription (so the plan and
    // extra-map changes, the portal and the admin's shop tools read their input too)
    member = await signUp('JunkPaidMember');
    subscriber = await signUp('JunkPaidSubscriber');
    await prisma.user.update({ where: { id: subscriber.user.id }, data: { role: 'ADMIN' } });
    await givePlan(subscriber.user.id, { plan: 'REGULAR' });
    await defaultMapOf(member.agent);
    real = { userId: member.user.id };
  });

  it('is switched on: the paid routes answer, not 503', async () => {
    expect(paid.length).toBeGreaterThan(20);
    const checkout = await member.agent.post('/api/billing/checkout').send({ plan: 'REGULAR', interval: 'MONTH' });
    expect(checkout.status).not.toBe(503);
    const quote = await member.agent.post('/api/shop/quote').send({});
    expect(quote.status).not.toBe(503);
  });

  it.each([
    ['no plan yet', () => member],
    ['a subscriber and admin', () => subscriber],
  ])('never a 500, signed in with %s', async (name, who) => {
    const failures = [];
    for (const route of paid) failures.push(...(await probeRoute({ agent: who().agent, name }, route, real)));
    expect(failures).toEqual([]);
  }, 180_000);

  it('never a 500 for a visitor', async () => {
    const failures = [];
    for (const route of paid) failures.push(...(await probeRoute({ agent: anon(), name: 'visitor' }, route, real)));
    expect(failures).toEqual([]);
  }, 180_000);
});
