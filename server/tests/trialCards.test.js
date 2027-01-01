// One free trial per card (docs/API.md "Free trials"; 26 Dec 2026, the user's wish): the rules
// (utils/trialCards.js) and the webhook's check (services/billing/trialCards.js), against a fake
// Stripe and database. tests/integration/trials.test.js runs it through the webhook for real.
import { beforeEach, describe, expect, it, vi } from 'vitest';

const db = vi.hoisted(() => ({ known: null, recorded: [], refuse: false, owner: { email: 'hannah@example.test', name: 'Hannah' } }));
const stripe = vi.hoisted(() => ({ calls: [], cancel: null }));
const emails = vi.hoisted(() => []);

vi.mock('../src/domain/trialCards.js', () => ({
  findTrialCard: vi.fn(async () => db.known),
  findTrialCardOwner: vi.fn(async () => db.owner),
  findLatestTrialCard: vi.fn(async () => null),
  recordTrialCardInDB: vi.fn(async (row) => {
    db.recorded.push(row);
    return { row: { userId: row.userId, refusedAt: db.refuse ? new Date() : null }, created: db.recorded.length === 1 };
  }),
}));
vi.mock('../src/services/billing/stripe.js', () => ({
  stripeClient: async () => ({
    paymentMethods: { retrieve: async (id) => (stripe.calls.push(['paymentMethods.retrieve', id]), { id, type: 'card', card: { fingerprint: `fp_${id}` } }) },
    customers: { listPaymentMethods: async (customer) => (stripe.calls.push(['customers.listPaymentMethods', customer]), { data: [{ type: 'card', card: { fingerprint: 'fp_customer' } }] }) },
    subscriptions: {
      cancel: async (id) => {
        stripe.calls.push(['subscriptions.cancel', id]);
        if (stripe.cancel) throw stripe.cancel;
        return { id, status: 'canceled' };
      },
      retrieve: async (id) => (stripe.calls.push(['subscriptions.retrieve', id]), { id, status: 'canceled' }),
    },
  }),
}));
vi.mock('../src/services/email/emailHandler.js', () => ({
  sendBillingEmail: vi.fn(async (...args) => (emails.push(args), true)),
}));
vi.mock('../src/utils/background.js', () => ({ runAfterResponse: (promise) => promise }));

const {
  FREE_DAYS_METADATA,
  TRIAL_REFUSAL_SHOWN_HOURS,
  cardHadFreeDaysElsewhere,
  cardHashOf,
  paymentMethodFingerprint,
  startedWithFreeDays,
  trialRefusalView,
} = await import('../src/utils/trialCards.js');
const { refuseRepeatTrial, trialRefusedEmail } = await import('../src/services/billing/trialCards.js');

const HOUR = 60 * 60 * 1000;
const freeDays = (overrides = {}) => ({
  id: 'sub_1',
  customer: 'cus_1',
  status: 'trialing',
  default_payment_method: 'pm_1',
  metadata: { userId: 'u1', [FREE_DAYS_METADATA]: '1' },
  ...overrides,
});
const called = (name) => stripe.calls.filter(([n]) => n === name).map(([, arg]) => arg);

beforeEach(() => {
  Object.assign(db, { known: null, refuse: false });
  db.recorded.length = 0;
  stripe.calls.length = 0;
  stripe.cancel = null;
  emails.length = 0;
});

describe('the rules', () => {
  it('reads Stripe’s fingerprint of a card, or of a debit’s bank account, and none from Link', () => {
    expect(paymentMethodFingerprint({ type: 'card', card: { fingerprint: 'fp_a' } })).toBe('fp_a');
    expect(paymentMethodFingerprint({ type: 'sepa_debit', sepa_debit: { fingerprint: 'fp_b' } })).toBe('fp_b');
    expect(paymentMethodFingerprint({ type: 'link', link: { email: 'x' } })).toBeNull();
    expect(paymentMethodFingerprint({ type: 'card', card: { fingerprint: '' } })).toBeNull();
    for (const nothing of [null, undefined, 'pm_1', 7, {}]) expect(paymentMethodFingerprint(nothing)).toBeNull();
  });

  it('keeps a SHA-256 of the fingerprint, the same for the same card, never the fingerprint', () => {
    const hash = cardHashOf('fp_secretish');
    expect(hash).toMatch(/^[0-9a-f]{64}$/);
    expect(hash).toBe(cardHashOf('fp_secretish'));
    expect(hash).not.toBe(cardHashOf('fp_other'));
    expect(hash).not.toContain('secretish');
    expect(cardHashOf(null)).toBeNull();
    expect(cardHashOf('')).toBeNull();
  });

  it('counts a card’s free days on another account, or on one since deleted, never one refused or the account’s own', () => {
    expect(cardHadFreeDaysElsewhere([], 'u1')).toBe(false);
    expect(cardHadFreeDaysElsewhere([{ userId: 'u1', refusedAt: null }], 'u1')).toBe(false);
    expect(cardHadFreeDaysElsewhere([{ userId: 'u2', refusedAt: null }], 'u1')).toBe(true);
    expect(cardHadFreeDaysElsewhere([{ userId: null, refusedAt: null }], 'u1')).toBe(true);
    expect(cardHadFreeDaysElsewhere([{ userId: 'u2', refusedAt: new Date() }], 'u1')).toBe(false);
    expect(cardHadFreeDaysElsewhere(null, 'u1')).toBe(false);
  });

  it('checks only a Checkout’s free days, marked in its metadata', () => {
    expect(startedWithFreeDays(freeDays())).toBe(true);
    expect(startedWithFreeDays(freeDays({ metadata: { userId: 'u1' } }))).toBe(false);
    expect(startedWithFreeDays(freeDays({ metadata: { [FREE_DAYS_METADATA]: 'yes' } }))).toBe(false);
    expect(startedWithFreeDays(null)).toBe(false);
  });

  it('shows the notice for a day after a refusal, and not for one that went through', () => {
    const now = new Date('2026-12-26T12:00:00Z');
    const at = new Date(now.getTime() - 2 * HOUR);
    expect(trialRefusalView({ refusedAt: at }, now)).toEqual({ at: at.toISOString() });
    expect(trialRefusalView({ refusedAt: new Date(now.getTime() - TRIAL_REFUSAL_SHOWN_HOURS * HOUR) }, now)).not.toBeNull();
    expect(trialRefusalView({ refusedAt: new Date(now.getTime() - TRIAL_REFUSAL_SHOWN_HOURS * HOUR - 1) }, now)).toBeNull();
    expect(trialRefusalView({ refusedAt: null }, now)).toBeNull();
    expect(trialRefusalView(null, now)).toBeNull();
    expect(trialRefusalView({ refusedAt: 'not a date' }, now)).toBeNull();
    // A plan paid for since: no free days to record, and the notice goes
    expect(trialRefusalView({ refusedAt: at }, now, { hasSubscription: true })).toBeNull();
  });
});

describe('the webhook’s check', () => {
  it('leaves alone anything but a Checkout’s free days, without asking Stripe', async () => {
    expect(await refuseRepeatTrial('u1', freeDays({ metadata: { userId: 'u1' } }))).toBeNull();
    expect(await refuseRepeatTrial(null, freeDays())).toBeNull();
    // Not in its free days and never checked: paid, or ended
    expect(await refuseRepeatTrial('u1', freeDays({ status: 'active' }))).toBeNull();
    expect(await refuseRepeatTrial('u1', freeDays(), { deleted: true })).toBeNull();
    expect(stripe.calls).toEqual([]);
    expect(db.recorded).toEqual([]);
  });

  it('records the card of free days that may go on, as a hash, and cancels nothing', async () => {
    expect(await refuseRepeatTrial('u1', freeDays())).toBeNull();
    expect(called('paymentMethods.retrieve')).toEqual(['pm_1']);
    expect(db.recorded).toEqual([{ stripeSubscriptionId: 'sub_1', userId: 'u1', cardHash: cardHashOf('fp_pm_1') }]);
    expect(called('subscriptions.cancel')).toEqual([]);
    expect(emails).toEqual([]);
  });

  it('cancels free days on a card that had them elsewhere, and emails the account once', async () => {
    db.refuse = true;
    expect(await refuseRepeatTrial('u1', freeDays())).toEqual({ subscription: { id: 'sub_1', status: 'canceled' } });
    expect(called('subscriptions.cancel')).toEqual(['sub_1']);
    expect(emails).toHaveLength(1);
    const [to, subject, template, context] = emails[0];
    expect([to, subject, template]).toEqual(['hannah@example.test', 'Your free trial wasn’t started', 'trialRefusedEmail']);
    expect(context).toMatchObject({ greeting: 'Hello Hannah,', paidPlans: 'Business or First Class' });
    expect(context.manageUrl).toMatch(/\/account#account-plan-heading$/);
    // A second event that checked the card at the same time: cancelled again, no second email
    expect(await refuseRepeatTrial('u1', freeDays())).not.toBeNull();
    expect(emails).toHaveLength(1);
  });

  it('a refused one found again is kept ended, without asking for the card again', async () => {
    db.known = { userId: 'u1', refusedAt: new Date() };
    // Still in its free days by this event: cancelled again
    expect(await refuseRepeatTrial('u1', freeDays())).toEqual({ subscription: { id: 'sub_1', status: 'canceled' } });
    expect(called('subscriptions.cancel')).toEqual(['sub_1']);
    // Ended already: nothing to ask Stripe
    stripe.calls.length = 0;
    const ended = freeDays({ status: 'canceled' });
    expect(await refuseRepeatTrial('u1', ended)).toEqual({ subscription: ended });
    expect(await refuseRepeatTrial('u1', freeDays(), { deleted: true })).not.toBeNull();
    expect(stripe.calls).toEqual([]);
    expect(called('paymentMethods.retrieve')).toEqual([]);
    expect(db.recorded).toEqual([]);
  });

  it('a card already checked and let through is never asked about again', async () => {
    db.known = { userId: 'u1', refusedAt: null };
    expect(await refuseRepeatTrial('u1', freeDays())).toBeNull();
    expect(stripe.calls).toEqual([]);
  });

  it('finds the customer’s card when the subscription has none of its own; with no fingerprint, lets it through', async () => {
    expect(await refuseRepeatTrial('u1', freeDays({ default_payment_method: null }))).toBeNull();
    expect(called('customers.listPaymentMethods')).toEqual(['cus_1']);
    expect(db.recorded[0].cardHash).toBe(cardHashOf('fp_customer'));
    db.recorded.length = 0;
    // An expanded payment method is read as it is
    expect(await refuseRepeatTrial('u1', freeDays({ default_payment_method: { type: 'link', link: {} } }))).toBeNull();
    expect(db.recorded).toEqual([]);
  });

  it('takes a subscription Stripe no longer has, or one another event ended first, as ended', async () => {
    db.refuse = true;
    stripe.cancel = Object.assign(new Error('No such subscription'), { code: 'resource_missing' });
    expect((await refuseRepeatTrial('u1', freeDays())).subscription).toMatchObject({ id: 'sub_1', status: 'canceled' });
    stripe.cancel = Object.assign(new Error('already canceled'), { code: 'subscription_canceled' });
    expect((await refuseRepeatTrial('u1', freeDays())).subscription).toEqual({ id: 'sub_1', status: 'canceled' });
    expect(called('subscriptions.retrieve')).toEqual(['sub_1']);
  });

  it('the email greets without a name when there is none', () => {
    expect(trialRefusedEmail({ name: '' }).context.greeting).toBe('Hello,');
    expect(trialRefusedEmail({ name: null }, new Date('2027-01-02T00:00:00Z')).context.year).toBe(2027);
  });
});
