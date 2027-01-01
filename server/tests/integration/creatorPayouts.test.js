// Creator payouts (docs/API.md "Creator payouts"): a creator's code earns $5 for each follower
// who pays Business and $10 for First Class, at two monthly payments or one yearly one (the
// webhook's `invoice.paid`), payable 14 days after the last; a refund before then cancels it;
// one per follower; never for a member's invite code, the creator's own account, a code turned
// off or the same card as another follower's (held for an admin). The admins' page marks them paid.
import request from 'supertest';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';

// A fake Stripe: invoices (with their payments) and payment intents (with their cards) kept in
// memory. Webhook signing stays the SDK's.
const fake = vi.hoisted(() => ({ calls: [], invoices: new Map(), intents: new Map() }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  const record = (name, fn) => async (...args) => {
    fake.calls.push({ name, args });
    return fn(...args);
  };
  class FakeStripe {
    constructor(key) {
      this.key = key;
      this.invoices = { retrieve: record('invoices.retrieve', (id) => fake.invoices.get(id)) };
      this.paymentIntents = { retrieve: record('paymentIntents.retrieve', (id) => fake.intents.get(id)) };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_it_creator_payouts';
Object.assign(process.env, {
  STRIPE_SECRET_KEY: 'sk_test_it_creator_payouts',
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
const { PASSWORD, ORIGIN, cleanUp, data, givePlan, prisma, signUp, testEmail, trackUser } = await import('./helpers.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const DAY_S = 24 * 60 * 60;
const nowS = () => Math.floor(Date.now() / 1000);
const eventIds = [];
const promoIds = [];
let n = 0;

afterAll(async () => {
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  await cleanUp();
  await prisma.promoCode.deleteMany({ where: { id: { in: promoIds } } });
});

/** The webhook receiving `type` with `object`, signed as Stripe signs it. */
async function sendEvent(type, object) {
  const eventId = `evt_it_cp_${RUN}_${++n}`;
  eventIds.push(eventId);
  const payload = JSON.stringify({ id: eventId, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  const res = await request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
  expect(res.status).toBe(200);
}

/** A follower signing up with `code` (verified), then paying for `plan` (their subscription row). */
async function follower(code, label, plan = 'REGULAR') {
  const email = testEmail(label);
  const agent = request.agent(app).set('Origin', ORIGIN);
  const res = await agent.post('/api/auth/sign-up/email').send({ agreedToTerms: true, email, password: PASSWORD, name: label, promoCode: code });
  expect(res.status).toBe(200);
  const user = await prisma.user.update({ where: { email }, data: { emailVerified: true } });
  trackUser(user.id);
  await givePlan(user.id, { plan, status: 'active' });
  return { agent, user, customer: `cus_it_${user.id}` };
}

/**
 * An invoice the follower paid, kept in the fake Stripe as `invoices.retrieve` gives it (with its
 * payment and the card), then `invoice.paid` sent as Stripe sends it (without the payments).
 */
async function pays(who, { price = 'price_it_regular_month', amount = 399, daysAgo = 0, card = `fp_${who.user.id}`, invoiceId } = {}) {
  const id = invoiceId ?? `in_it_cp_${RUN}_${++n}`;
  const intent = `pi_${id}`;
  const invoice = {
    id,
    object: 'invoice',
    customer: who.customer,
    status: 'paid',
    amount_paid: amount,
    currency: 'usd',
    status_transitions: { paid_at: nowS() - daysAgo * DAY_S },
    parent: { subscription_details: { subscription: `sub_it_${who.user.id}` } },
    lines: { data: [{ amount, pricing: { price_details: { price } }, parent: { subscription_item_details: { proration: false } } }] },
  };
  fake.invoices.set(id, { ...invoice, payments: { data: amount > 0 ? [{ payment: { payment_intent: intent } }] : [] } });
  fake.intents.set(intent, { id: intent, payment_method: { id: `pm_${id}`, card: { fingerprint: card } } });
  await sendEvent('invoice.paid', invoice);
  return { invoiceId: id, intent };
}

const refund = (intent, amount = 399) =>
  sendEvent('charge.refunded', { id: `ch_${intent}`, object: 'charge', payment_intent: intent, amount_refunded: amount, refunded: true });

describe('creator payouts', () => {
  let admin;
  let creator;
  let code;
  const payouts = async () => data(await admin.agent.get('/api/users/admin/creator-payouts'));
  const row = async () => (await payouts()).creators.find((c) => c.id === code.id);
  const bountyOf = async (who) => (await row()).bounties.find((b) => b.follower === who.user.name);

  beforeAll(async () => {
    admin = await signUp('Payouts Admin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    creator = await signUp('Casey Creator');
  });

  it('links the creator’s own account on the code by its address', async () => {
    const body = { code: `ITCP${RUN.toUpperCase().slice(0, 10)}`, label: 'Casey (TikTok)' };
    const unknown = await admin.agent.post('/api/users/admin/promo-codes').send({ ...body, creatorEmail: testEmail('nobody-here') });
    expect(unknown.status).toBe(400);
    expect(unknown.body.message).toMatch(/No account has that email address/);
    expect((await admin.agent.post('/api/users/admin/promo-codes').send({ ...body, creatorEmail: 'not an address' })).status).toBe(400);

    const made = await admin.agent.post('/api/users/admin/promo-codes').send({ ...body, creatorEmail: creator.email.toUpperCase() });
    expect(made.status).toBe(201);
    code = data(made).promoCode;
    promoIds.push(code.id);
    expect(code.creator).toEqual({ name: creator.user.name, email: creator.email });
    expect(code).not.toHaveProperty('creatorId');

    const cleared = await admin.agent.patch(`/api/users/admin/promo-codes/${code.id}`).send({ creatorEmail: '' });
    expect(data(cleared).promoCode.creator).toBeNull();
    const back = await admin.agent.patch(`/api/users/admin/promo-codes/${code.id}`).send({ creatorEmail: creator.email });
    expect(data(back).promoCode.creator).toEqual({ name: creator.user.name, email: creator.email });
  });

  it('is the admins’ alone', async () => {
    const someone = await signUp('Payouts Nosy');
    expect((await someone.agent.get('/api/users/admin/creator-payouts')).status).toBe(403);
    expect((await someone.agent.post('/api/users/admin/creator-bounties/paid').send({ bountyIds: [], note: 'x' })).status).toBe(403);
    const listed = await payouts();
    expect(listed.rules).toEqual({ cents: { REGULAR: 500, PREMIUM: 1000 }, currency: 'usd', monthlyPayments: 2, yearlyPayments: 1, refundDays: 14 });
    expect(await row()).toMatchObject({ code: code.code, active: true, bounties: [], payableCents: 0, paidCents: 0 });
  });

  let monthly;
  it('counts two monthly payments, once each, then earns $5 payable 14 days after the second', async () => {
    monthly = await follower(code.code, 'Monty Monthly');
    // The free trial's $0 invoice counts for nothing
    await pays(monthly, { amount: 0, daysAgo: 40 });
    expect(await bountyOf(monthly)).toBeUndefined();

    const first = await pays(monthly, { daysAgo: 30 });
    expect(await bountyOf(monthly)).toMatchObject({ status: 'EARNING', plan: 'REGULAR', monthlyPayments: 1, amountCents: 500, earnedAt: null, payableAt: null });
    // The same invoice again (Stripe sends an event more than once) counts once
    await pays(monthly, { daysAgo: 30, invoiceId: first.invoiceId });
    expect((await bountyOf(monthly)).monthlyPayments).toBe(1);

    await pays(monthly, { daysAgo: 1 });
    const earned = await bountyOf(monthly);
    expect(earned).toMatchObject({ status: 'WAITING', monthlyPayments: 2, amountCents: 500, currency: 'usd' });
    const paidAt = (await prisma.creatorBounty.findFirst({ where: { followerId: monthly.user.id } })).lastPaymentAt;
    expect(new Date(earned.payableAt).getTime() - paidAt.getTime()).toBe(14 * DAY_S * 1000);
    // Never the card or the invoices on the page
    expect(JSON.stringify(await row())).not.toMatch(/fp_|in_it_|pi_/);
    // Not payable yet
    expect((await admin.agent.post('/api/users/admin/creator-bounties/paid').send({ bountyIds: [earned.id], note: 'PayPal 1' })).status).toBe(409);
  });

  it('is payable once the refund window has passed, and marked paid with its reference', async () => {
    const bounty = await bountyOf(monthly);
    await prisma.creatorBounty.update({ where: { id: bounty.id }, data: { payableAt: new Date(Date.now() - 1000) } });
    expect(await row()).toMatchObject({ payableCents: 500, paidCents: 0 });
    expect((await bountyOf(monthly)).status).toBe('PAYABLE');

    expect((await admin.agent.post('/api/users/admin/creator-bounties/paid').send({ bountyIds: [bounty.id], note: ' ' })).status).toBe(400);
    expect((await admin.agent.post('/api/users/admin/creator-bounties/paid').send({ bountyIds: ['nope'], note: 'PayPal 1' })).status).toBe(400);
    const paid = await admin.agent.post('/api/users/admin/creator-bounties/paid').send({ bountyIds: [bounty.id], note: 'PayPal 7XK2' });
    expect(paid.status).toBe(200);
    expect(data(paid).paid).toEqual({ count: 1, cents: 500 });
    expect(await bountyOf(monthly)).toMatchObject({ status: 'PAID', paidNote: 'PayPal 7XK2' });
    expect(await row()).toMatchObject({ payableCents: 0, paidCents: 500 });
    expect((await prisma.creatorBounty.findUnique({ where: { id: bounty.id } })).paidById).toBe(admin.user.id);
    // Paid once
    expect((await admin.agent.post('/api/users/admin/creator-bounties/paid').send({ bountyIds: [bounty.id], note: 'PayPal 7XK2' })).status).toBe(409);

    // Later payments change nothing, without asking Stripe; nor does a refund once it's paid
    const asked = fake.calls.length;
    const third = await pays(monthly, { daysAgo: 0 });
    expect(fake.calls.length).toBe(asked);
    await refund(third.intent);
    expect(await bountyOf(monthly)).toMatchObject({ status: 'PAID', monthlyPayments: 2 });
  });

  it('earns $10 at a First Class yearly payment, and a refund before it’s paid cancels it for good', async () => {
    const yearly = await follower(code.code, 'Yara Yearly', 'PREMIUM');
    const { intent } = await pays(yearly, { price: 'price_it_premium_year', amount: 7900 });
    expect(await bountyOf(yearly)).toMatchObject({ status: 'WAITING', plan: 'PREMIUM', yearlyPayments: 1, amountCents: 1000 });

    await refund(intent, 7900);
    expect(await bountyOf(yearly)).toMatchObject({ status: 'CANCELLED', cancelReason: 'REFUNDED' });
    await pays(yearly, { price: 'price_it_premium_year', amount: 7900 });
    expect(await bountyOf(yearly)).toMatchObject({ status: 'CANCELLED', yearlyPayments: 1 });
  });

  it('holds a follower who paid with the same card as another, for an admin to pay or cancel', async () => {
    const first = await follower(code.code, 'Sid Samecard');
    const second = await follower(code.code, 'Sal Samecard');
    const third = await follower(code.code, 'Sue Samecard');
    const card = `fp_shared_${RUN}`;
    await pays(first, { price: 'price_it_regular_year', amount: 3900, card });
    await pays(second, { price: 'price_it_regular_year', amount: 3900, card });
    expect(await bountyOf(first)).toMatchObject({ status: 'WAITING', holdReason: null });
    const held = await bountyOf(second);
    expect(held).toMatchObject({ status: 'HELD', holdReason: 'SAME_CARD' });

    const released = await admin.agent.post(`/api/users/admin/creator-bounties/${held.id}/release`);
    expect(released.status).toBe(200);
    expect(data(released).bounty).toEqual({ id: held.id, status: 'WAITING' });
    expect((await admin.agent.post(`/api/users/admin/creator-bounties/${held.id}/release`)).status).toBe(409);

    await pays(third, { price: 'price_it_regular_year', amount: 3900, card });
    const another = await bountyOf(third);
    expect(another.status).toBe('HELD');
    const cancelled = await admin.agent.post(`/api/users/admin/creator-bounties/${another.id}/cancel`);
    expect(data(cancelled).bounty).toEqual({ id: another.id, status: 'CANCELLED' });
    expect(await bountyOf(third)).toMatchObject({ status: 'CANCELLED', cancelReason: 'ADMIN' });

    expect((await admin.agent.post('/api/users/admin/creator-bounties/00000000-0000-4000-8000-000000000000/cancel')).status).toBe(404);
    expect((await admin.agent.post('/api/users/admin/creator-bounties/not-an-id/release')).status).toBe(404);
  });

  it('earns nothing on the creator’s own account, a code turned off or a member’s invite code', async () => {
    // The creator signed up with their own code
    await prisma.profile.upsert({ where: { userId: creator.user.id }, create: { userId: creator.user.id, promoCodeId: code.id }, update: { promoCodeId: code.id } });
    await givePlan(creator.user.id, { plan: 'REGULAR', status: 'active' });
    await pays({ ...creator, customer: `cus_it_${creator.user.id}` }, { price: 'price_it_regular_year', amount: 3900 });
    expect(await prisma.creatorBounty.findUnique({ where: { followerId: creator.user.id } })).toBeNull();

    // Paying while the code is off
    const late = await follower(code.code, 'Lou Late');
    await admin.agent.patch(`/api/users/admin/promo-codes/${code.id}`).send({ active: false });
    await pays(late, { price: 'price_it_regular_year', amount: 3900 });
    expect(await bountyOf(late)).toBeUndefined();
    await admin.agent.patch(`/api/users/admin/promo-codes/${code.id}`).send({ active: true });

    // A member's invite code is give a month, get a month's, never a creator's
    const member = await signUp('Mel Member');
    const own = data(await member.agent.post('/api/users/referral')).referral.code;
    const friend = await follower(own, 'Fred Friend');
    await pays(friend, { price: 'price_it_regular_year', amount: 3900 });
    expect(await prisma.creatorBounty.findUnique({ where: { followerId: friend.user.id } })).toBeNull();
  });

  it('shows each creator’s totals', async () => {
    const shown = await row();
    expect(shown.creator).toEqual({ name: creator.user.name, email: creator.email });
    expect(shown.signUps).toBeGreaterThanOrEqual(6);
    expect(shown.paying).toBeGreaterThanOrEqual(6);
    expect(shown.counts).toMatchObject({ PAID: 1, WAITING: 2, CANCELLED: 2, PAYABLE: 0, HELD: 0, EARNING: 0 });
    expect(shown.paidCents).toBe(500);
  });
});
