// Creator payouts (docs/API.md "Creator payouts"; job 6): the rule. $5 for a follower paying for
// Business, $10 for First Class, earned at two monthly payments or one yearly, payable once the
// last is past its 14-day refund window; a trial's $0 invoice never counts.
import { describe, expect, it } from 'vitest';
import {
  BOUNTY_CENTS,
  bountyCodeProblem,
  bountyEarned,
  bountyStatus,
  bountyTotals,
  countBountyPayment,
  invoicePayment,
  parseMarkPaid,
  payableFrom,
  refundCancels,
} from '../src/utils/creatorBounties.js';

// The site's prices, as priceKind reads them
const KINDS = {
  price_regular_month: { kind: 'plan', plan: 'REGULAR', interval: 'MONTH', founding: false },
  price_regular_year: { kind: 'plan', plan: 'REGULAR', interval: 'YEAR', founding: false },
  price_premium_month: { kind: 'plan', plan: 'PREMIUM', interval: 'MONTH', founding: false },
  price_premium_founding_month: { kind: 'plan', plan: 'PREMIUM', interval: 'MONTH', founding: true },
  price_extra_month: { kind: 'extraMap', interval: 'MONTH' },
};
const kindOf = (id) => KINDS[id] ?? null;
const PAID_AT = 1_796_000_000; // 30 Nov 2026, in seconds as Stripe sends it

// An invoice as Stripe sends it since 2025: price and proration under `pricing` and `parent`
const line = (price, amount, { proration = false } = {}) => ({
  amount,
  pricing: { type: 'price_details', price_details: { price } },
  parent: { type: 'subscription_item_details', subscription_item_details: { proration } },
});
const invoice = (over = {}) => ({
  id: 'in_1',
  object: 'invoice',
  customer: 'cus_1',
  status: 'paid',
  amount_paid: 499,
  currency: 'gbp',
  status_transitions: { paid_at: PAID_AT },
  lines: { data: [line('price_regular_month', 499)] },
  payments: { data: [{ payment: { type: 'payment_intent', payment_intent: 'pi_1' } }] },
  ...over,
});
const payment = (over = {}) => ({ ...invoicePayment(invoice(), kindOf), ...over });

describe('the creator’s code', () => {
  it('earns on an admin’s code that’s on, for anyone but the creator', () => {
    const code = { id: 'c1', ownerId: null, freePlan: null, active: true, creatorId: 'creator' };
    expect(bountyCodeProblem(code, 'follower')).toBeNull();
    expect(bountyCodeProblem(code, 'creator')).toBe('CREATOR');
    expect(bountyCodeProblem({ ...code, creatorId: null }, 'creator')).toBeNull();
    expect(bountyCodeProblem(null, 'follower')).toBe('NO_CODE');
    // A member's invite code has its own reward; a code for life is the user's own
    expect(bountyCodeProblem({ ...code, ownerId: 'member' }, 'follower')).toBe('MEMBER_CODE');
    expect(bountyCodeProblem({ ...code, freePlan: 'PREMIUM' }, 'follower')).toBe('LIFE_CODE');
    // Bounties stop when the code is turned off
    expect(bountyCodeProblem({ ...code, active: false }, 'follower')).toBe('CODE_OFF');
  });
});

describe('a paid invoice', () => {
  it('counts a full month or year of a paid plan, with its payment intents', () => {
    expect(invoicePayment(invoice(), kindOf)).toEqual({
      invoiceId: 'in_1',
      customerId: 'cus_1',
      plan: 'REGULAR',
      interval: 'MONTH',
      amountPaid: 499,
      currency: 'gbp',
      paidAt: new Date(PAID_AT * 1000),
      paymentIntentIds: ['pi_1'],
    });
    const yearly = invoicePayment(invoice({ amount_paid: 4900, lines: { data: [line('price_regular_year', 4900)] } }), kindOf);
    expect(yearly).toMatchObject({ plan: 'REGULAR', interval: 'YEAR' });
    // A founding member's price is the plan's all the same
    expect(invoicePayment(invoice({ lines: { data: [line('price_premium_founding_month', 799)] } }), kindOf)).toMatchObject({ plan: 'PREMIUM' });
    // An extra map beside the plan changes nothing
    expect(invoicePayment(invoice({ lines: { data: [line('price_extra_month', 399), line('price_premium_month', 999)] } }), kindOf)).toMatchObject({ plan: 'PREMIUM' });
  });

  it('never counts a trial’s $0 invoice, a credit that paid it, or one not paid', () => {
    expect(invoicePayment(invoice({ amount_paid: 0 }), kindOf)).toBeNull();
    expect(invoicePayment(invoice({ status: 'open' }), kindOf)).toBeNull();
    expect(invoicePayment(invoice({ customer: null }), kindOf)).toBeNull();
  });

  it('never counts only a change of plan’s prorations, or only extra maps', () => {
    const proration = invoice({ amount_paid: 250, lines: { data: [line('price_premium_month', 500, { proration: true }), line('price_regular_month', -250, { proration: true })] } });
    expect(invoicePayment(proration, kindOf)).toBeNull();
    expect(invoicePayment(invoice({ lines: { data: [line('price_extra_month', 399)] } }), kindOf)).toBeNull();
    expect(invoicePayment(invoice({ lines: { data: [line('price_unknown', 499)] } }), kindOf)).toBeNull();
  });

  it('reads Stripe’s older shape too', () => {
    const old = invoice({ payments: undefined, payment_intent: 'pi_old', lines: { data: [{ amount: 999, price: { id: 'price_premium_month' }, proration: false }] } });
    expect(invoicePayment(old, kindOf)).toMatchObject({ plan: 'PREMIUM', paymentIntentIds: ['pi_old'] });
  });
});

describe('earning a bounty', () => {
  const NOW = new Date('2026-12-01T12:00:00Z');

  it('takes two monthly payments, or one yearly', () => {
    expect(bountyEarned({ monthlyPayments: 1 })).toBe(false);
    expect(bountyEarned({ monthlyPayments: 2 })).toBe(true);
    expect(bountyEarned({ yearlyPayments: 1 })).toBe(true);
    expect(bountyEarned({ monthlyPayments: 1, yearlyPayments: 1 })).toBe(true);
  });

  it('counts the first monthly payment, then earns $5 at the second, payable 14 days on', () => {
    const first = countBountyPayment(null, payment(), { fingerprint: 'card_a', now: NOW });
    expect(first).toEqual({
      plan: 'REGULAR',
      monthlyPayments: 1,
      yearlyPayments: 0,
      invoiceIds: ['in_1'],
      paymentIntentIds: ['pi_1'],
      cardFingerprint: 'card_a',
      lastPaymentAt: new Date(PAID_AT * 1000),
    });
    const secondPaid = new Date('2027-01-01T09:00:00Z');
    const second = countBountyPayment(first, payment({ invoiceId: 'in_2', paymentIntentIds: ['pi_2'], paidAt: secondPaid }), { fingerprint: 'card_b', now: NOW });
    expect(second).toMatchObject({
      monthlyPayments: 2,
      invoiceIds: ['in_1', 'in_2'],
      paymentIntentIds: ['pi_1', 'pi_2'],
      // The first payment's card stays
      cardFingerprint: 'card_a',
      earnedAt: NOW,
      payableAt: new Date('2027-01-15T09:00:00Z'),
      amountCents: 500,
      currency: 'usd',
    });
  });

  it('earns $10 at once for a yearly First Class payment, and the latest payment’s plan', () => {
    const yearly = countBountyPayment(null, payment({ plan: 'PREMIUM', interval: 'YEAR' }), { now: NOW });
    expect(yearly).toMatchObject({ yearlyPayments: 1, amountCents: BOUNTY_CENTS.PREMIUM, earnedAt: NOW });
    // A month of Business, then of First Class: First Class earned it
    const first = countBountyPayment(null, payment(), { now: NOW });
    expect(countBountyPayment(first, payment({ invoiceId: 'in_2', plan: 'PREMIUM' }), { now: NOW }).amountCents).toBe(1000);
  });

  it('counts an invoice once, and nothing once earned, held, paid or cancelled', () => {
    const first = countBountyPayment(null, payment(), { now: NOW });
    expect(countBountyPayment(first, payment(), { now: NOW })).toBeNull();
    for (const settled of [{ earnedAt: NOW }, { cancelledAt: NOW }, { paidAt: NOW }]) {
      expect(countBountyPayment({ ...first, ...settled }, payment({ invoiceId: 'in_9' }), { now: NOW })).toBeNull();
    }
  });

  it('is payable 14 days after the payment that earned it', () => {
    expect(payableFrom('2027-01-01T00:00:00Z')).toEqual(new Date('2027-01-15T00:00:00Z'));
  });
});

describe('where a bounty stands', () => {
  const NOW = new Date('2027-01-20T00:00:00Z');
  const earned = { earnedAt: new Date('2027-01-01'), payableAt: new Date('2027-01-15'), amountCents: 500 };

  it('is earning, waiting out the refund window, then payable', () => {
    expect(bountyStatus({ monthlyPayments: 1 }, NOW)).toBe('EARNING');
    expect(bountyStatus({ ...earned, payableAt: new Date('2027-01-21') }, NOW)).toBe('WAITING');
    expect(bountyStatus(earned, NOW)).toBe('PAYABLE');
  });

  it('is held, paid or cancelled before anything else', () => {
    expect(bountyStatus({ ...earned, heldAt: NOW }, NOW)).toBe('HELD');
    expect(bountyStatus({ ...earned, paidAt: NOW }, NOW)).toBe('PAID');
    expect(bountyStatus({ ...earned, heldAt: NOW, cancelledAt: NOW }, NOW)).toBe('CANCELLED');
    // A refund cancels it until it's paid
    expect(refundCancels(earned)).toBe(true);
    expect(refundCancels({ ...earned, paidAt: NOW })).toBe(false);
    expect(refundCancels({ ...earned, cancelledAt: NOW })).toBe(false);
  });

  it('adds up a code’s bounties: counts by status, payable and paid cents', () => {
    const bounties = [
      { monthlyPayments: 1 },
      { ...earned },
      { ...earned, amountCents: 1000 },
      { ...earned, paidAt: NOW },
      { ...earned, heldAt: NOW },
      { ...earned, cancelledAt: NOW },
    ];
    expect(bountyTotals(bounties, NOW)).toEqual({
      counts: { EARNING: 1, WAITING: 0, PAYABLE: 2, HELD: 1, PAID: 1, CANCELLED: 1 },
      payableCents: 1500,
      paidCents: 500,
    });
  });
});

describe('marking bounties paid', () => {
  const isId = (id) => /^b\d$/.test(id);

  it('takes the bounties and the payment’s reference', () => {
    expect(parseMarkPaid({ bountyIds: ['b1', 'b2', 'b1'], note: ' PayPal 7XY12 ' }, isId)).toEqual({ ok: true, data: { bountyIds: ['b1', 'b2'], note: 'PayPal 7XY12' } });
    expect(parseMarkPaid({ bountyIds: [], note: 'x' }, isId)).toEqual({ ok: false, message: 'bountiesInvalid' });
    expect(parseMarkPaid({ bountyIds: ['nope'], note: 'x' }, isId).ok).toBe(false);
    expect(parseMarkPaid({ bountyIds: 'b1', note: 'x' }, isId).ok).toBe(false);
    expect(parseMarkPaid({ bountyIds: ['b1'], note: '  ' }, isId)).toEqual({ ok: false, message: 'bountyNoteMissing' });
    expect(parseMarkPaid({ bountyIds: ['b1'], note: 'x'.repeat(300) }, isId).data.note).toHaveLength(200);
  });
});
