// Free trials (docs/API.md "Free trials"; 7 Dec 2026, the user's wishes): 30 days of Business
// or First Class with a card, charged when they end unless cancelled; once per plan per
// account; a Business member's subscription moves to First Class in a trial of its own; the
// reminders a week and a day before the first payment. Against a fake Stripe client, the
// webhook with real signatures (the SDK's own signing code), as billing.test.js does.
import request from 'supertest';
import { afterAll, beforeEach, describe, expect, it, vi } from 'vitest';

// A fake Stripe: records each call and keeps subscriptions in memory
// (and the cards given, for one free trial per card)
const fake = vi.hoisted(() => ({ calls: [], subscriptions: new Map(), paymentMethods: new Map(), customerCards: new Map(), next: 1 }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  const record = (name, fn) => async (...args) => {
    fake.calls.push({ name, args });
    return fn(...args);
  };
  // Stripe's update: lines with an id change, the rest are added; a `trial_end` puts the
  // subscription in a trial until then
  const update = (id, params) => {
    const sub = fake.subscriptions.get(id);
    let items = [...sub.items.data];
    for (const change of params.items ?? []) {
      if (change.id) items = items.map((item) => (item.id === change.id ? { ...item, price: { id: change.price }, quantity: change.quantity ?? item.quantity } : item));
      else items.push({ id: `si_fake_${fake.next++}`, price: { id: change.price }, quantity: change.quantity ?? 1 });
    }
    const trial = Number.isFinite(params.trial_end)
      ? { status: 'trialing', trial_start: Math.floor(Date.now() / 1000), trial_end: params.trial_end, current_period_end: params.trial_end }
      : {};
    const updated = { ...sub, ...trial, items: { data: items.map((item) => ({ ...item, current_period_end: trial.trial_end ?? item.current_period_end })) } };
    fake.subscriptions.set(id, updated);
    return updated;
  };
  class FakeStripe {
    constructor() {
      this.customers = {
        create: record('customers.create', (params) => ({ id: `cus_fake_${fake.next++}`, ...params })),
        listPaymentMethods: record('customers.listPaymentMethods', (customer) => ({ data: fake.customerCards.has(customer) ? [fake.customerCards.get(customer)] : [] })),
      };
      this.paymentMethods = { retrieve: record('paymentMethods.retrieve', (id) => fake.paymentMethods.get(id)) };
      this.checkout = {
        sessions: {
          create: record('checkout.sessions.create', () => ({ id: `cs_fake_${fake.next++}`, url: 'https://checkout.stripe.test/c/pay/cs_trial' })),
          list: record('checkout.sessions.list', () => ({ data: [] })),
          expire: record('checkout.sessions.expire', (id) => ({ id, status: 'expired' })),
        },
      };
      this.subscriptions = {
        retrieve: record('subscriptions.retrieve', (id) => fake.subscriptions.get(id)),
        list: record('subscriptions.list', (params) => ({ data: [...fake.subscriptions.values()].filter((sub) => sub.customer === params.customer) })),
        update: record('subscriptions.update', update),
        cancel: record('subscriptions.cancel', (id) => {
          const sub = fake.subscriptions.get(id);
          if (!sub) throw Object.assign(new Error('No such subscription'), { code: 'resource_missing' });
          const ended = { ...sub, status: 'canceled', ended_at: Math.floor(Date.now() / 1000) };
          fake.subscriptions.set(id, ended);
          return ended;
        }),
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

const WEBHOOK_SECRET = 'whsec_trials_placeholder';
// Placeholders only (test mode shape), read by the billing service when used
Object.assign(process.env, {
  STRIPE_PRICE_REGULAR_MONTH: 'price_tr_regular_month',
  STRIPE_PRICE_REGULAR_YEAR: 'price_tr_regular_year',
  STRIPE_PRICE_PREMIUM_MONTH: 'price_tr_premium_month',
  STRIPE_PRICE_PREMIUM_YEAR: 'price_tr_premium_year',
  STRIPE_PRICE_EXTRA_MAP_MONTH: 'price_tr_extra_month',
  STRIPE_PRICE_EXTRA_MAP_YEAR: 'price_tr_extra_year',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_MONTH: 'price_tr_premium_extra_month',
  STRIPE_PRICE_PREMIUM_EXTRA_MAP_YEAR: 'price_tr_premium_extra_year',
  STRIPE_SECRET_KEY: 'sk_test_trials_placeholder',
  STRIPE_WEBHOOK_SECRET: WEBHOOK_SECRET,
});

const { default: Stripe } = await import('stripe');
const { default: app } = await import('../../src/server.js');
const { anon, cleanUp, data, defaultMapOf, givePlan, prisma, sentEmails, signUp } = await import('./helpers.js');
const { sendTrialNotices } = await import('../../src/services/billing/trials.js');

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
const DAY = 24 * 60 * 60 * 1000;
const CRON = 'trials-cron-secret';
const eventIds = [];
let eventCounter = 0;

const promoIds = [];
afterAll(async () => {
  await prisma.stripeEvent.deleteMany({ where: { id: { in: eventIds } } });
  // A card's rows outlive their account (SET NULL): these tests' own go
  await prisma.trialCard.deleteMany({ where: { stripeSubscriptionId: { startsWith: `sub_tc_${RUN}` } } });
  await cleanUp();
  await prisma.promoCode.deleteMany({ where: { id: { in: promoIds } } });
});

beforeEach(() => {
  fake.calls.length = 0;
});

const callsTo = (name) => fake.calls.filter((c) => c.name === name);
const billingOf = async (agent) => data(await agent.get('/api/billing'));
const capOf = async (agent, mapId) => data(await agent.get(`/api/maps/${mapId}`)).map.uploadRules.photosPerCountry;
const seconds = (ms) => Math.floor(ms / 1000);

/** A Stripe event, signed as Stripe signs it. */
async function sendEvent(type, object) {
  const id = `evt_tr_${RUN}_${++eventCounter}`;
  eventIds.push(id);
  const payload = JSON.stringify({ id, object: 'event', type, data: { object } });
  const signature = Stripe.webhooks.generateTestHeaderString({ payload, secret: WEBHOOK_SECRET });
  return request(app).post('/api/billing/webhook').set('Stripe-Signature', signature).set('Content-Type', 'application/json').send(payload);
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

const runEmails = () => anon().get('/api/emails/on-this-day/cron').set('Authorization', `Bearer ${CRON}`);
const trialEmailsTo = (email) => sentEmails().filter((e) => e.kind === 'billing' && e.to === email);

describe('starting a free trial', () => {
  it('Economy tries Business: Stripe’s Checkout takes a card, and the trial counts once Stripe starts it', async () => {
    const { agent, user } = await signUp('Trial economy');
    const map = await defaultMapOf(agent);
    expect(await billingOf(agent)).toMatchObject({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'], trial: null, subscriptionPlan: null });

    const started = await agent.post('/api/billing/trials').send({ plan: 'REGULAR', interval: 'YEAR' });
    expect(started.status).toBe(200);
    expect(data(started)).toEqual({ url: 'https://checkout.stripe.test/c/pay/cs_trial' });
    const [params] = callsTo('checkout.sessions.create').at(-1).args;
    expect(params).toMatchObject({
      mode: 'subscription',
      line_items: [{ price: 'price_tr_regular_year', quantity: 1 }],
      payment_method_collection: 'always',
      client_reference_id: user.id,
      subscription_data: { metadata: { userId: user.id }, trial_period_days: 30 },
    });
    // Back to the account page, which says the trial has started
    expect(params.success_url).toMatch(/\/account\?billing=trial$/);
    expect(params.cancel_url).toMatch(/\/account\?billing=cancelled$/);
    // Nothing yet: a Checkout left unfinished keeps the trial for later
    expect(await billingOf(agent)).toMatchObject({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'] });

    // Stripe makes the subscription in its trial
    const sub = subscription({
      id: `sub_tr_${RUN}_economy`,
      customer: `cus_tr_${RUN}_economy`,
      userId: user.id,
      status: 'trialing',
      lines: [['price_tr_regular_year', 1]],
      trialDays: 30,
    });
    expect((await sendEvent('customer.subscription.created', sub)).status).toBe(200);
    const billing = await billingOf(agent);
    // Nothing more to try while it runs: free days never follow free days
    expect(billing).toMatchObject({ plan: 'REGULAR', source: 'STRIPE', status: 'trialing', trials: [] });
    expect(billing.trial).toMatchObject({ plan: 'REGULAR', planName: 'Business', daysLeft: 30, interval: 'YEAR', cancelling: false });
    expect(data(await agent.get('/api/billing/trial')).trial).toMatchObject({ plan: 'REGULAR', daysLeft: 30 });
    expect(await capOf(agent, map.id)).toBe(200);
    expect(await prisma.planTrial.findUnique({ where: { userId_plan: { userId: user.id, plan: 'REGULAR' } } })).toMatchObject({
      endsAt: new Date(sub.trial_end * 1000),
    });

    // Not twice, nor First Class on top, and never a plan that isn't paid or an interval that isn't one
    expect((await agent.post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(409);
    expect((await agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(409);
    expect((await agent.post('/api/billing/trials').send({ plan: 'FREE' })).status).toBe(400);
    expect((await agent.post('/api/billing/trials').send({ plan: 'PREMIUM', interval: 'WEEK' })).status).toBe(400);

    // Cancelled during the trial: it runs to its end, and nothing will be charged
    // (the webhook reads the subscription as Stripe has it now)
    const cancelled = { ...sub, cancel_at_period_end: true };
    fake.subscriptions.set(sub.id, cancelled);
    await sendEvent('customer.subscription.updated', cancelled);
    expect((await billingOf(agent)).trial).toMatchObject({ plan: 'REGULAR', cancelling: true });

    // Not cancelled, the 30 days end and Stripe charges: a paying member, no trial left to show,
    // and none of First Class either (28 Dec 2026): an upgrade
    const paid = { ...sub, status: 'active', cancel_at_period_end: false };
    fake.subscriptions.set(sub.id, paid);
    await sendEvent('customer.subscription.updated', paid);
    expect(await billingOf(agent)).toMatchObject({ plan: 'REGULAR', status: 'active', trial: null, trials: [] });
    expect((await agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(409);
    // Paid for, it stays so once cancelled: back on Economy, still nothing to try
    const ended = { ...paid, status: 'canceled', ended_at: seconds(Date.now()) };
    fake.subscriptions.set(sub.id, ended);
    await sendEvent('customer.subscription.deleted', ended);
    expect(await billingOf(agent)).toMatchObject({ plan: 'FREE', trials: [] });
    expect(await prisma.planTrial.count({ where: { userId: user.id } })).toBe(1);
  });

  // 25 Dec 2026, the user's decision: the plan page straight after sign-up goes on to Stripe
  // before the email link is clicked, and comes back to the map's setup
  it('starts from the sign-up plan page with no verified address, back to the map setup', async () => {
    const { agent } = await signUp('Trial straight away', { verified: false });
    const started = await agent.post('/api/billing/trials').send({ plan: 'PREMIUM', interval: 'MONTH', from: 'sign-up' });
    expect(started.status).toBe(200);
    const [params] = callsTo('checkout.sessions.create').at(-1).args;
    expect(params.success_url).toMatch(/\/welcome\?billing=trial$/);
    expect(params.cancel_url).toMatch(/\/welcome\/plan\?billing=cancelled$/);
  });

  // 9 Dec 2026, the user's decision: a creator's code gives 60 days, a member's invite code 30;
  // the trial a code-holder starts is the code's free days, marked used with it
  it('with a creator’s code, the trial is the code’s 60 days; with a member’s invite code, 30', async () => {
    const creator = await prisma.promoCode.create({ data: { code: `TRC${RUN}`.toUpperCase().slice(0, 24), label: 'A creator' } });
    promoIds.push(creator.id);
    const { agent, user } = await signUp('Trial creator code');
    await prisma.profile.upsert({ where: { userId: user.id }, update: { promoCodeId: creator.id }, create: { userId: user.id, promoCodeId: creator.id } });
    expect(await billingOf(agent)).toMatchObject({ trials: ['REGULAR', 'PREMIUM'], promoTrial: { code: creator.code, days: 60 } });

    expect((await agent.post('/api/billing/trials').send({ plan: 'PREMIUM', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0]).toMatchObject({
      payment_method_collection: 'always',
      subscription_data: { metadata: { userId: user.id, promoCode: creator.code }, trial_period_days: 60 },
    });

    const sub = subscription({
      id: `sub_tr_${RUN}_creator`,
      customer: `cus_tr_${RUN}_creator`,
      userId: user.id,
      status: 'trialing',
      lines: [['price_tr_premium_month', 1]],
      trialDays: 60,
    });
    sub.metadata.promoCode = creator.code;
    expect((await sendEvent('customer.subscription.created', sub)).status).toBe(200);
    const billing = await billingOf(agent);
    expect(billing).toMatchObject({ plan: 'PREMIUM', status: 'trialing', promoTrial: null, trials: [] });
    expect(billing.trial).toMatchObject({ plan: 'PREMIUM', daysLeft: 60 });
    expect((await prisma.profile.findUnique({ where: { userId: user.id } })).promoTrialUsedAt).toBeInstanceOf(Date);

    // A member's invite code: the trial stays 30 days
    const member = await signUp('Trial code owner');
    const friendCode = await prisma.promoCode.create({ data: { code: `TRF${RUN}`.toUpperCase().slice(0, 24), label: 'Invite', ownerId: member.user.id } });
    promoIds.push(friendCode.id);
    const friend = await signUp('Trial friend code');
    await prisma.profile.upsert({ where: { userId: friend.user.id }, update: { promoCodeId: friendCode.id }, create: { userId: friend.user.id, promoCodeId: friendCode.id } });
    expect((await billingOf(friend.agent)).promoTrial).toEqual({ code: friendCode.code, days: 30 });
    expect((await friend.agent.post('/api/billing/trials').send({ plan: 'REGULAR', interval: 'MONTH' })).status).toBe(200);
    expect(callsTo('checkout.sessions.create').at(-1).args[0].subscription_data).toMatchObject({ metadata: { promoCode: friendCode.code }, trial_period_days: 30 });
  });

  // 28 Dec 2026, the user: "dont offer them first class free just tell them about upgrades"
  it('a paying Business member is offered no trial: First Class is an upgrade', async () => {
    const { agent, user } = await signUp('Trial business');
    await givePlan(user.id, { plan: 'REGULAR' });
    subscription({ id: `sub_it_${user.id}`, customer: `cus_it_${user.id}`, userId: user.id, lines: [['price_tr_regular_month', 1]] });
    expect(await billingOf(agent)).toMatchObject({ plan: 'REGULAR', trials: [], subscriptionPlan: 'REGULAR' });
    expect((await agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(409);
    expect(callsTo('subscriptions.update')).toHaveLength(0);
  });

  it('an Economy member paying for extra maps alone tries First Class: the subscription moves to it in a trial', async () => {
    const { agent, user } = await signUp('Trial extra maps');
    const map = await defaultMapOf(agent);
    await givePlan(user.id, { plan: 'FREE', extraMaps: 2 });
    subscription({ id: `sub_it_${user.id}`, customer: `cus_it_${user.id}`, userId: user.id, lines: [['price_tr_extra_month', 2]] });
    expect(await billingOf(agent)).toMatchObject({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'], subscriptionPlan: 'FREE' });

    const before = Date.now();
    const res = await agent.post('/api/billing/trials').send({ plan: 'PREMIUM' });
    expect(res.status).toBe(200);
    expect(callsTo('checkout.sessions.create')).toHaveLength(0);
    const [id, params] = callsTo('subscriptions.update').at(-1).args;
    expect(id).toBe(`sub_it_${user.id}`);
    // First Class's line added on the subscription's own interval, its extra maps at First Class's price
    expect(params).toMatchObject({
      items: [
        { price: 'price_tr_premium_month', quantity: 1 },
        { id: `si_sub_it_${user.id}_0`, price: 'price_tr_premium_extra_month', quantity: 2 },
      ],
      proration_behavior: 'create_prorations',
    });
    expect(params.trial_end * 1000).toBeGreaterThanOrEqual(before + 30 * DAY - 2000);
    expect(params.trial_end * 1000).toBeLessThanOrEqual(Date.now() + 30 * DAY);

    const { billing } = data(res);
    expect(billing).toMatchObject({ plan: 'PREMIUM', status: 'trialing', trials: [] });
    expect(billing.trial).toMatchObject({ plan: 'PREMIUM', planName: 'First Class', daysLeft: 30, interval: 'MONTH' });
    expect(await capOf(agent, map.id)).toBe(1000);
    expect(await prisma.planTrial.count({ where: { userId: user.id, plan: 'PREMIUM' } })).toBe(1);
  });

  it('none for First Class, for a plan once paid for, or with payments off; signed out, refused', async () => {
    const top = await signUp('Trial first');
    await givePlan(top.user.id, { plan: 'PREMIUM' });
    expect((await billingOf(top.agent)).trials).toEqual([]);
    expect((await top.agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(409);

    // A Business trial cancelled before its first payment: First Class only
    const lapsed = await signUp('Trial lapsed');
    await givePlan(lapsed.user.id, { plan: 'REGULAR', status: 'canceled' });
    expect(await billingOf(lapsed.agent)).toMatchObject({ plan: 'FREE', trials: ['PREMIUM'] });
    // Paid for Business once, cancelled since: nothing (its subscription's record was paid)
    const former = await signUp('Trial former member');
    await givePlan(former.user.id, { plan: 'REGULAR', status: 'canceled' });
    await prisma.subscriptionRun.create({
      data: { userId: former.user.id, stripeSubscriptionId: `sub_it_${former.user.id}`, plan: 'REGULAR', paidAt: new Date(Date.now() - 60 * DAY), endedAt: new Date(Date.now() - DAY), startedAt: new Date(Date.now() - 60 * DAY) },
    });
    expect(await billingOf(former.agent)).toMatchObject({ plan: 'FREE', trials: [] });
    expect((await former.agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(409);

    // A trial takes a card: with payments off there's none to offer
    const key = process.env.STRIPE_SECRET_KEY;
    delete process.env.STRIPE_SECRET_KEY;
    try {
      expect((await billingOf(lapsed.agent)).trials).toEqual([]);
      expect((await lapsed.agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(503);
    } finally {
      process.env.STRIPE_SECRET_KEY = key;
    }

    // An unverified address may start one (25 Dec 2026, the user's decision: straight after
    // sign-up); signed out may not
    const unverified = await signUp('Trial unverified', { verified: false });
    expect((await unverified.agent.post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(200);
    expect((await anon().post('/api/billing/trials').send({ plan: 'REGULAR' })).status).toBe(401);
  });
});

describe('the reminders before the first payment', () => {
  /** An account in a trial of `plan` whose first payment is `days` from now. */
  async function inTrial(name, plan, days, subscription = {}, signUpOptions = {}) {
    const account = await signUp(name, signUpOptions);
    const endsAt = new Date(Date.now() + days * DAY);
    await givePlan(account.user.id, { plan, status: 'trialing' });
    await prisma.subscription.update({ where: { userId: account.user.id }, data: { currentPeriodEnd: endsAt, ...subscription } });
    await prisma.planTrial.create({ data: { userId: account.user.id, plan, startedAt: new Date(endsAt.getTime() - 30 * DAY), endsAt } });
    return account;
  }

  /** Move the trial (and its first payment) to `days` from now. */
  async function moveTo(userId, plan, days) {
    const endsAt = new Date(Date.now() + days * DAY);
    await prisma.planTrial.update({ where: { userId_plan: { userId, plan } }, data: { endsAt } });
    await prisma.subscription.update({ where: { userId }, data: { currentPeriodEnd: endsAt } });
  }

  it('a week before and the day before, once each, saying what will be charged', async () => {
    process.env.CRON_SECRET = CRON;
    const { user } = await inTrial('Trial reminders', 'PREMIUM', 20);
    expect((await runEmails()).status).toBe(200);
    expect(trialEmailsTo(user.email)).toHaveLength(0);

    await moveTo(user.id, 'PREMIUM', 6.9);
    const run = await runEmails();
    expect(data(run).trials).toMatchObject({ quotaReached: false });
    const [week] = trialEmailsTo(user.email);
    expect(week).toMatchObject({ subject: 'Your First Class trial ends in 7 days', template: 'trialEndingEmail' });
    expect(week.context.charge).toMatch(/^From \w+ \d+ \w+, First Class is £7\.99 a month, paid with the card you gave\.$/);
    expect(week.context.manageUrl).toMatch(/\/account#account-plan-heading$/);
    await runEmails();
    expect(trialEmailsTo(user.email)).toHaveLength(1);

    await moveTo(user.id, 'PREMIUM', 0.5);
    await runEmails();
    await runEmails();
    expect(trialEmailsTo(user.email).map((e) => e.subject)).toEqual(['Your First Class trial ends in 7 days', 'Your First Class trial ends tomorrow']);
  });

  // 31 Dec 2026, the bug hunt: a trial that took a special offer was told its usual price
  it('names the special offer’s price when the trial took one, as the account’s trial does', async () => {
    process.env.CRON_SECRET = CRON;
    const { agent, user } = await inTrial('Offer trial reminder', 'PREMIUM', 6.9);
    const { stripeSubscriptionId } = await prisma.subscription.findUnique({ where: { userId: user.id } });
    await prisma.dealOffer.create({
      // Sent and taken a day ago, with the trial's Checkout; its week is still running
      data: {
        userId: user.id,
        percentOff: 25,
        sentAt: new Date(Date.now() - 86400000),
        endsAt: new Date(Date.now() + 6 * 86400000),
        takenAt: new Date(Date.now() - 86400000),
        plan: 'PREMIUM',
        subscriptionRef: stripeSubscriptionId,
      },
    });
    await runEmails();
    const [week] = trialEmailsTo(user.email);
    expect(week.context.charge).toMatch(/^From \w+ \d+ \w+, First Class is £5\.99 a month, 25% off for as long as you keep paying, paid with the card you gave\.$/);
    expect(data(await agent.get('/api/billing/trial')).trial).toMatchObject({ plan: 'PREMIUM', founding: false, percentOff: 25 });
    expect(data(await agent.get('/api/billing')).trial).toMatchObject({ plan: 'PREMIUM', percentOff: 25 });
  });

  // 25 Dec 2026: a trial may start straight after sign-up, before the email link is clicked, and
  // whoever gave a card is told before it's charged
  it('reaches an address not yet verified too', async () => {
    process.env.CRON_SECRET = CRON;
    const { user } = await inTrial('Trial not verified', 'REGULAR', 6.9, {}, { verified: false });
    await runEmails();
    expect(trialEmailsTo(user.email).map((e) => e.subject)).toEqual(['Your Business trial ends in 7 days']);
  });

  it('none once cancelled (nothing will be charged), or once paying', async () => {
    process.env.CRON_SECRET = CRON;
    const cancelled = await inTrial('Trial cancelled', 'REGULAR', 3, { cancelAtPeriodEnd: true });
    const paying = await inTrial('Trial paying', 'REGULAR', 3, { status: 'active' });
    await runEmails();
    expect(trialEmailsTo(cancelled.user.email)).toHaveLength(0);
    expect(trialEmailsTo(paying.user.email)).toHaveLength(0);
    // The paying member has no trial to show either
    expect(data(await paying.agent.get('/api/billing/trial')).trial).toBeNull();
  });

  const noticesOf = (userId, plan) => prisma.planTrial.findUnique({ where: { userId_plan: { userId, plan } }, select: { weekNoticeAt: true, dayNoticeAt: true } });

  // 1 Jan 2027, the bug hunt: a reminder that didn't go (Resend down) stayed claimed, so the
  // trial could end and charge the card with none
  it('one that doesn’t go is sent by the next day’s run, saying the days there are then', async () => {
    process.env.CRON_SECRET = CRON;
    const { user } = await inTrial('Trial outage', 'REGULAR', 6.9);
    globalThis.__failEmailsTo = new Set([user.email]);
    try {
      expect((await runEmails()).status).toBe(200);
    } finally {
      delete globalThis.__failEmailsTo;
    }
    expect(trialEmailsTo(user.email)).toHaveLength(0);
    expect(await noticesOf(user.id, 'REGULAR')).toEqual({ weekNoticeAt: null, dayNoticeAt: null });

    await moveTo(user.id, 'REGULAR', 5.9);
    await runEmails();
    expect(trialEmailsTo(user.email).map((e) => e.subject)).toEqual(['Your Business trial ends in 6 days']);
    expect((await noticesOf(user.id, 'REGULAR')).weekNoticeAt).not.toBeNull();

    // The day's one too
    await moveTo(user.id, 'REGULAR', 0.9);
    globalThis.__failEmailsTo = new Set([user.email]);
    try {
      await runEmails();
    } finally {
      delete globalThis.__failEmailsTo;
    }
    expect((await noticesOf(user.id, 'REGULAR')).dayNoticeAt).toBeNull();
    await runEmails();
    expect(trialEmailsTo(user.email).map((e) => e.subject)).toEqual(['Your Business trial ends in 6 days', 'Your Business trial ends tomorrow']);
  });

  // 1 Jan 2027, the bug hunt: with no time limit, a slow Resend ran the whole daily run past
  // Vercel's 60 seconds
  it('stop at their time limit, the rest left unclaimed for the next run', async () => {
    const { user } = await inTrial('Trial out of time', 'REGULAR', 0.5);
    const short = await sendTrialNotices({ budgetMs: -1 });
    expect(short).toMatchObject({ sent: 0, complete: false });
    expect(trialEmailsTo(user.email)).toHaveLength(0);
    expect(await noticesOf(user.id, 'REGULAR')).toEqual({ weekNoticeAt: null, dayNoticeAt: null });

    const next = await sendTrialNotices();
    expect(next.complete).toBe(true);
    expect(trialEmailsTo(user.email).map((e) => e.subject)).toEqual(['Your Business trial ends tomorrow']);
  });
});

// 26 Dec 2026, the user's wish: one free trial per card. Stripe's fingerprint for a card is the
// same whatever account gives it, so a new email with the same card gets no second free trial:
// its subscription is cancelled while nothing has been charged, and the account is told.
describe('one free trial per card', () => {
  /** A card Stripe has, by its fingerprint (`type` another kind than a card, for one with none). */
  function card(label, fingerprint, { type = 'card' } = {}) {
    const id = `pm_tc_${RUN}_${label}`;
    const pm = { id, object: 'payment_method', type, ...(type === 'card' ? { card: { brand: 'visa', last4: '4242', fingerprint } } : { [type]: {} }) };
    fake.paymentMethods.set(id, pm);
    return pm;
  }

  /** A Checkout's subscription in its free days, on `pm` (its own default, or else the customer's first card). */
  function freeDays(label, user, pm, { onCustomer = false, plan = 'price_tr_premium_month' } = {}) {
    const sub = subscription({ id: `sub_tc_${RUN}_${label}`, customer: `cus_tc_${RUN}_${label}`, userId: user.id, status: 'trialing', lines: [[plan, 1]], trialDays: 30 });
    const withCard = { ...sub, metadata: { userId: user.id, freeDays: '1' }, default_payment_method: onCustomer ? null : pm.id };
    if (onCustomer) fake.customerCards.set(sub.customer, pm);
    fake.subscriptions.set(sub.id, withCard);
    return withCard;
  }

  const refusalEmailsTo = (email) => trialEmailsTo(email).filter((e) => e.template === 'trialRefusedEmail');

  it('the Checkout marks its free days, so the webhook checks the card', async () => {
    const { agent, user } = await signUp('Card marked');
    expect((await agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(200);
    const [params] = callsTo('checkout.sessions.create').at(-1).args;
    expect(params.subscription_data.metadata).toEqual({ userId: user.id, freeDays: '1' });
  });

  it('a second account with the same card has its trial cancelled before anything is charged, and is told once', async () => {
    const fingerprint = `fp_${RUN}_shared`;
    const first = await signUp('Card first');
    const firstSub = freeDays('first', first.user, card('first', fingerprint));
    expect((await sendEvent('customer.subscription.created', firstSub)).status).toBe(200);
    expect(await billingOf(first.agent)).toMatchObject({ plan: 'PREMIUM', status: 'trialing', trialRefused: null });
    // Kept as a hash of the fingerprint, never the fingerprint itself
    const kept = await prisma.trialCard.findUnique({ where: { stripeSubscriptionId: firstSub.id } });
    expect(kept).toMatchObject({ userId: first.user.id, refusedAt: null });
    expect(kept.cardHash).toMatch(/^[0-9a-f]{64}$/);
    expect(kept.cardHash).not.toContain(fingerprint);
    expect(callsTo('subscriptions.cancel')).toHaveLength(0);

    // A new email, the same card (not verified yet: a trial needs no verified address)
    const second = await signUp('Card second', { verified: false });
    const secondSub = freeDays('second', second.user, card('second', fingerprint));
    expect((await sendEvent('customer.subscription.created', secondSub)).status).toBe(200);
    expect(callsTo('subscriptions.cancel').map((c) => c.args[0])).toEqual([secondSub.id]);
    expect(fake.subscriptions.get(secondSub.id).status).toBe('canceled');
    const billing = await billingOf(second.agent);
    // Nothing given and nothing used: no plan tried, so another card may still start one
    expect(billing).toMatchObject({ plan: 'FREE', status: 'canceled', trial: null, trials: ['REGULAR', 'PREMIUM'] });
    expect(billing.trialRefused).toEqual({ at: expect.any(String) });
    expect(data(await second.agent.get('/api/billing/trial'))).toMatchObject({ trial: null, trialRefused: { at: billing.trialRefused.at } });
    expect(await prisma.planTrial.count({ where: { userId: second.user.id } })).toBe(0);
    await vi.waitFor(() => expect(refusalEmailsTo(second.email)).toHaveLength(1));
    expect(refusalEmailsTo(second.email)[0]).toMatchObject({
      subject: 'Your free trial wasn’t started',
      context: expect.objectContaining({ greeting: 'Hello Card second,', paidPlans: 'Business or First Class' }),
    });

    // Stripe's later news about it changes nothing more: no second cancel, no second email
    fake.calls.length = 0;
    expect((await sendEvent('customer.subscription.updated', secondSub)).status).toBe(200);
    expect((await sendEvent('customer.subscription.deleted', fake.subscriptions.get(secondSub.id))).status).toBe(200);
    expect(callsTo('subscriptions.cancel')).toHaveLength(0);
    expect(callsTo('paymentMethods.retrieve')).toHaveLength(0);
    expect(await billingOf(second.agent)).toMatchObject({ plan: 'FREE', trials: ['REGULAR', 'PREMIUM'], trialRefused: { at: billing.trialRefused.at } });
    expect(refusalEmailsTo(second.email)).toHaveLength(1);
    // The first account's trial goes on
    expect(await billingOf(first.agent)).toMatchObject({ plan: 'PREMIUM', status: 'trialing' });

    // Another card goes through, and the notice goes with it
    const other = freeDays('second-other', second.user, card('second-other', `fp_${RUN}_other`));
    expect((await sendEvent('customer.subscription.created', other)).status).toBe(200);
    expect(await billingOf(second.agent)).toMatchObject({ plan: 'PREMIUM', status: 'trialing', trialRefused: null });
  });

  it('back from a refused trial before Stripe’s news, a new Checkout goes ahead instead of a 409', async () => {
    const fingerprint = `fp_${RUN}_back`;
    const first = await signUp('Card back first');
    await sendEvent('customer.subscription.created', freeDays('back-first', first.user, card('back-first', fingerprint)));
    // The second account's trial Checkout: Stripe has its subscription, its news not here yet
    const second = await signUp('Card back second');
    expect((await second.agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(200);
    const { stripeCustomerId } = await prisma.subscription.findUniqueOrThrow({ where: { userId: second.user.id } });
    const pending = freeDays('back-second', second.user, card('back-second', fingerprint));
    fake.subscriptions.set(pending.id, { ...pending, customer: stripeCustomerId });
    fake.calls.length = 0;
    // A plan chosen again to pay for: the refused one is ended, and this Checkout goes ahead
    const again = await second.agent.post('/api/billing/checkout').send({ plan: 'PREMIUM', interval: 'MONTH' });
    expect(again.status).toBe(200);
    expect(data(again)).toEqual({ url: 'https://checkout.stripe.test/c/pay/cs_trial' });
    expect(callsTo('subscriptions.cancel').map((c) => c.args[0])).toEqual([pending.id]);
    expect(await billingOf(second.agent)).toMatchObject({ plan: 'FREE', status: 'canceled', trialRefused: { at: expect.any(String) } });
  });

  it('the same account may use its card again; a deleted account’s card stays used; a card with no fingerprint goes through', async () => {
    const fingerprint = `fp_${RUN}_kept`;
    const owner = await signUp('Card owner');
    const firstSub = freeDays('owner', owner.user, card('owner', fingerprint), { plan: 'price_tr_regular_month' });
    await sendEvent('customer.subscription.created', firstSub);
    // Its own card again, on a later subscription: the account's own rules decide, not the card
    fake.subscriptions.set(firstSub.id, { ...firstSub, status: 'canceled' });
    await sendEvent('customer.subscription.deleted', fake.subscriptions.get(firstSub.id));
    const again = freeDays('owner-again', owner.user, card('owner-again', fingerprint));
    expect((await sendEvent('customer.subscription.created', again)).status).toBe(200);
    expect(await billingOf(owner.agent)).toMatchObject({ plan: 'PREMIUM', status: 'trialing', trialRefused: null });

    // The account goes; its card is still one that had a free trial
    await prisma.user.delete({ where: { id: owner.user.id } });
    expect(await prisma.trialCard.findUnique({ where: { stripeSubscriptionId: again.id } })).toMatchObject({ userId: null, refusedAt: null });
    const after = await signUp('Card after');
    // The card found on the customer, when the subscription has no default of its own
    const afterSub = freeDays('after', after.user, card('after', fingerprint), { onCustomer: true });
    expect((await sendEvent('customer.subscription.created', afterSub)).status).toBe(200);
    expect(callsTo('customers.listPaymentMethods').at(-1).args[0]).toBe(afterSub.customer);
    expect(await billingOf(after.agent)).toMatchObject({ plan: 'FREE', trialRefused: { at: expect.any(String) } });
    // Then a plan paid for, with no free days: the notice goes
    const paidAfter = subscription({ id: `sub_tc_${RUN}_after-paid`, customer: afterSub.customer, userId: after.user.id, lines: [['price_tr_regular_month', 1]] });
    expect((await sendEvent('customer.subscription.created', paidAfter)).status).toBe(200);
    expect(await billingOf(after.agent)).toMatchObject({ plan: 'REGULAR', status: 'active', trialRefused: null });
    expect(data(await after.agent.get('/api/billing/trial')).trialRefused).toBeNull();

    // Stripe gives no fingerprint (Link keeps the card to itself): nothing to tell it by
    const linked = await signUp('Card linked');
    const linkedSub = freeDays('linked', linked.user, card('linked', null, { type: 'link' }));
    expect((await sendEvent('customer.subscription.created', linkedSub)).status).toBe(200);
    expect(await billingOf(linked.agent)).toMatchObject({ plan: 'PREMIUM', status: 'trialing', trialRefused: null });
    expect(await prisma.trialCard.count({ where: { userId: linked.user.id } })).toBe(0);
  });

  it('a subscription’s own move to First Class in a trial is never checked', async () => {
    const fingerprint = `fp_${RUN}_member`;
    const someone = await signUp('Card someone');
    await sendEvent('customer.subscription.created', freeDays('someone', someone.user, card('someone', fingerprint)));
    // An Economy member's subscription for an extra map, no free days from a Checkout: its trial
    // of First Class is a change to it (POST /billing/trials), so its card is never looked at
    const member = await signUp('Card member');
    const paid = subscription({ id: `sub_tc_${RUN}_member`, customer: `cus_tc_${RUN}_member`, userId: member.user.id, lines: [['price_tr_extra_month', 1]] });
    fake.subscriptions.set(paid.id, { ...paid, default_payment_method: card('member', fingerprint).id });
    await sendEvent('customer.subscription.created', fake.subscriptions.get(paid.id));
    fake.calls.length = 0;
    expect((await member.agent.post('/api/billing/trials').send({ plan: 'PREMIUM' })).status).toBe(200);
    expect(callsTo('paymentMethods.retrieve')).toHaveLength(0);
    expect(callsTo('subscriptions.cancel')).toHaveLength(0);
    expect(await billingOf(member.agent)).toMatchObject({ plan: 'PREMIUM', status: 'trialing', trialRefused: null });
  });
});
