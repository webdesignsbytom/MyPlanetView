// A deactivated account's plan doesn't renew (services/billing/deactivationRenewal.js; docs/API.md
// "Accounts", deactivated accounts; 1 Jan 2027, the user's choice: nobody is charged for an account
// on its way to deletion). Coming back, by signing in or by an admin, turns renewal on again, but
// never undoes a cancel the member made themselves; the daily clean-up settles what Stripe refused.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';

// A fake Stripe holding subscriptions in memory; `updateFails` refuses that many updates
const fake = vi.hoisted(() => ({ calls: [], subscriptions: new Map(), updateFails: 0, periodEnd: 1893456000 }));

vi.mock('stripe', async (importOriginal) => {
  const actual = await importOriginal();
  class FakeStripe {
    constructor() {
      this.subscriptions = {
        retrieve: async (id) => {
          fake.calls.push({ name: 'retrieve', id });
          if (!fake.subscriptions.has(id)) throw Object.assign(new Error(`No such subscription: '${id}'`), { code: 'resource_missing' });
          return fake.subscriptions.get(id);
        },
        update: async (id, params) => {
          fake.calls.push({ name: 'update', id, params });
          if (fake.updateFails > 0) {
            fake.updateFails -= 1;
            throw Object.assign(new Error('An error occurred with our connection to Stripe.'), { type: 'StripeConnectionError' });
          }
          const stopping = params.cancel_at_period_end === true;
          // As Stripe does: a cancel at the period's end carries that day as `cancel_at` too
          const updated = { ...fake.subscriptions.get(id), cancel_at_period_end: stopping, cancel_at: stopping ? fake.periodEnd : null };
          fake.subscriptions.set(id, updated);
          return updated;
        },
        list: async ({ customer }) => ({ data: [...fake.subscriptions.values()].filter((sub) => sub.customer === customer) }),
        cancel: async (id) => {
          const ended = { ...fake.subscriptions.get(id), status: 'canceled' };
          fake.subscriptions.set(id, ended);
          return ended;
        },
      };
    }
  }
  FakeStripe.webhooks = actual.default.webhooks;
  return { default: FakeStripe };
});

// Placeholders only: payments on, and the plan's price known by its id
vi.stubEnv('STRIPE_SECRET_KEY', 'sk_test_it_placeholder');
vi.stubEnv('STRIPE_PRICE_REGULAR_MONTH', 'price_it_regular_month');

const { PASSWORD, anon, cleanUp, prisma, signUp } = await import('./helpers.js');
const { resumeRenewalOfReactivatedAccount, settleDeactivatedRenewals, stopRenewalOfDeactivatedAccount } = await import(
  '../../src/services/billing/deactivationRenewal.js'
);

afterAll(async () => {
  await cleanUp();
  vi.unstubAllEnvs();
});

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
let made = 0;

/** Someone on Business, paid monthly in Stripe; `cancelling`: they've already set it to end. */
async function paying(label, { cancelling = false } = {}) {
  const person = await signUp(label);
  made += 1;
  const subscriptionId = `sub_it_${RUN}_${made}`;
  const customer = `cus_it_${RUN}_${made}`;
  fake.subscriptions.set(subscriptionId, {
    id: subscriptionId,
    customer,
    status: 'active',
    currency: 'gbp',
    metadata: { userId: person.user.id },
    cancel_at_period_end: cancelling,
    cancel_at: cancelling ? fake.periodEnd : null,
    items: { data: [{ id: `si_it_${RUN}_${made}`, price: { id: 'price_it_regular_month' }, quantity: 1, current_period_end: fake.periodEnd }] },
  });
  await prisma.subscription.create({
    data: {
      userId: person.user.id,
      stripeCustomerId: customer,
      stripeSubscriptionId: subscriptionId,
      plan: 'REGULAR',
      interval: 'MONTH',
      status: 'active',
      cancelAtPeriodEnd: cancelling,
      currentPeriodEnd: new Date(fake.periodEnd * 1000),
      currency: 'gbp',
    },
  });
  return { ...person, subscriptionId };
}

const row = (person) =>
  prisma.subscription.findUniqueOrThrow({ where: { userId: person.user.id }, select: { cancelAtPeriodEnd: true, stoppedByDeactivation: true } });
const updatesOf = (person) => fake.calls.filter((call) => call.name === 'update' && call.id === person.subscriptionId).map((call) => call.params);
const signInAgain = async (person) => {
  const res = await anon().post('/api/auth/sign-in/email').send({ email: person.email, password: PASSWORD });
  expect(res.status).toBe(200);
};

describe('a deactivated account’s plan', () => {
  let admin;
  const deactivate = async (person) => expect((await admin.agent.patch(`/api/users/admin/deactivate-user/${person.user.id}`)).status).toBe(200);
  const reactivate = async (person) => expect((await admin.agent.patch(`/api/users/admin/reactivate-user/${person.user.id}`)).status).toBe(200);

  beforeAll(async () => {
    admin = await signUp('RenewalAdmin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
  });

  it('stops renewing when an admin deactivates the account, and renews again once they sign in', async () => {
    const person = await paying('RenewingMember');
    await deactivate(person);
    await vi.waitFor(async () => expect(await row(person)).toEqual({ cancelAtPeriodEnd: true, stoppedByDeactivation: true }));
    expect(updatesOf(person)).toEqual([{ cancel_at_period_end: true }]);
    await vi.waitFor(async () =>
      expect(await prisma.appEvent.count({ where: { action: 'Renewal Stopped By Deactivation', targetId: person.user.id } })).toBe(1)
    );

    await signInAgain(person);
    await vi.waitFor(async () => expect(await row(person)).toEqual({ cancelAtPeriodEnd: false, stoppedByDeactivation: false }));
    expect(updatesOf(person)).toEqual([{ cancel_at_period_end: true }, { cancel_at_period_end: false }]);
    expect(fake.subscriptions.get(person.subscriptionId)).toMatchObject({ cancel_at_period_end: false, cancel_at: null });
    await vi.waitFor(async () =>
      expect(await prisma.appEvent.count({ where: { action: 'Renewal Resumed On Return', targetId: person.user.id } })).toBe(1)
    );
  });

  it('renews again when an admin reactivates the account', async () => {
    const person = await paying('AdminBroughtBack');
    await deactivate(person);
    await vi.waitFor(async () => expect((await row(person)).stoppedByDeactivation).toBe(true));
    await reactivate(person);
    await vi.waitFor(async () => expect(await row(person)).toEqual({ cancelAtPeriodEnd: false, stoppedByDeactivation: false }));
    expect(updatesOf(person)).toEqual([{ cancel_at_period_end: true }, { cancel_at_period_end: false }]);
  });

  it('never undoes a cancel the member made, even one whose news hasn’t come yet', async () => {
    const cancelled = await paying('CancelledMember', { cancelling: true });
    expect(await stopRenewalOfDeactivatedAccount(cancelled.user.id)).toBe(false);
    expect(await resumeRenewalOfReactivatedAccount(cancelled.user.id)).toBe(false);
    expect(await row(cancelled)).toEqual({ cancelAtPeriodEnd: true, stoppedByDeactivation: false });

    // Stripe has their cancel; the row still says it renews
    const late = await paying('LateNewsMember');
    fake.subscriptions.set(late.subscriptionId, { ...fake.subscriptions.get(late.subscriptionId), cancel_at_period_end: true, cancel_at: fake.periodEnd });
    expect(await stopRenewalOfDeactivatedAccount(late.user.id)).toBe(false);
    expect(await resumeRenewalOfReactivatedAccount(late.user.id)).toBe(false);
    expect(updatesOf(cancelled)).toEqual([]);
    expect(updatesOf(late)).toEqual([]);
    expect(fake.subscriptions.get(late.subscriptionId).cancel_at_period_end).toBe(true);

    // Nothing to stop on the free plan
    const free = await signUp('FreeMember');
    expect(await stopRenewalOfDeactivatedAccount(free.user.id)).toBe(false);
  });

  it('has nothing to turn back on once its paid time ran out', async () => {
    const person = await paying('RanOutMember');
    await prisma.user.update({ where: { id: person.user.id }, data: { isActive: false, deactivatedAt: new Date() } });
    expect(await stopRenewalOfDeactivatedAccount(person.user.id)).toBe(true);
    // Stripe ended it at the period's end, and its news came
    fake.subscriptions.set(person.subscriptionId, { ...fake.subscriptions.get(person.subscriptionId), status: 'canceled' });
    await prisma.subscription.update({ where: { userId: person.user.id }, data: { status: 'canceled' } });
    expect(await resumeRenewalOfReactivatedAccount(person.user.id)).toBe(false);
    expect((await row(person)).stoppedByDeactivation).toBe(false);
    expect(updatesOf(person)).toEqual([{ cancel_at_period_end: true }]);
  });

  it('is settled by the daily clean-up when Stripe refused at the time', async () => {
    // Refused at deactivation: still renewing, and not noted as stopped
    const stopLater = await paying('StopLaterMember');
    fake.updateFails = 1;
    await deactivate(stopLater);
    await vi.waitFor(() => expect(updatesOf(stopLater)).toHaveLength(1));
    await vi.waitFor(async () => expect(await row(stopLater)).toEqual({ cancelAtPeriodEnd: false, stoppedByDeactivation: false }));

    // Refused when they came back: still noted, for the clean-up to try again
    const resumeLater = await paying('ResumeLaterMember');
    await deactivate(resumeLater);
    await vi.waitFor(async () => expect((await row(resumeLater)).stoppedByDeactivation).toBe(true));
    fake.updateFails = 1;
    await signInAgain(resumeLater);
    await vi.waitFor(() => expect(updatesOf(resumeLater)).toHaveLength(2));
    expect(await row(resumeLater)).toEqual({ cancelAtPeriodEnd: true, stoppedByDeactivation: true });

    const { count } = await settleDeactivatedRenewals();
    expect(count).toBeGreaterThanOrEqual(2);
    expect(await row(stopLater)).toEqual({ cancelAtPeriodEnd: true, stoppedByDeactivation: true });
    expect(await row(resumeLater)).toEqual({ cancelAtPeriodEnd: false, stoppedByDeactivation: false });
    expect(updatesOf(resumeLater).at(-1)).toEqual({ cancel_at_period_end: false });
  });
});
