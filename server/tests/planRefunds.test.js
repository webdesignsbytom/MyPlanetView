import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { REFUND_DAYS, refundEndsAt, refundOfInvoices, refundOffer, rewardsDueBefore } from '../src/utils/planRefunds.js';
import { invoicePaymentIntentIds } from '../src/utils/stripeState.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const DAY = 24 * 60 * 60 * 1000;
const CHARGED = new Date('2026-12-20T10:00:00Z');
const sub = (over = {}) => ({ stripeSubscriptionId: 'sub_1', status: 'active', ...over });
const run = (over = {}) => ({ stripeSubscriptionId: 'sub_1', chargedAt: CHARGED, ...over });
const at = (days) => new Date(CHARGED.getTime() + days * DAY);

describe('"Cancel and refund": when it’s offered', () => {
  it('is 14 days, the same as the client’s', () => {
    expect(REFUND_DAYS).toBe(14);
    const billing = fs.readFileSync(path.join(here, '../../client/src/utils/plans/billing.js'), 'utf8');
    expect(Number(billing.match(/export const REFUND_DAYS = (\d+);/)[1])).toBe(REFUND_DAYS);
    expect(refundEndsAt(CHARGED)).toEqual(at(14));
  });

  it('runs for 14 days after the account’s first payment', () => {
    expect(refundOffer({ subscription: sub(), runs: [run()], now: at(0) })).toEqual({ until: at(14) });
    expect(refundOffer({ subscription: sub(), runs: [run()], now: at(13.9) })).toEqual({ until: at(14) });
    expect(refundOffer({ subscription: sub(), runs: [run()], now: at(14) })).toBeNull();
  });

  it('only while the subscription is active', () => {
    for (const status of ['trialing', 'past_due', 'paused', 'canceled', 'unpaid', 'incomplete']) {
      expect(refundOffer({ subscription: sub({ status }), runs: [run()], now: at(1) })).toBeNull();
    }
    expect(refundOffer({ subscription: null, runs: [run()], now: at(1) })).toBeNull();
    expect(refundOffer({ subscription: sub({ stripeSubscriptionId: null }), runs: [run()], now: at(1) })).toBeNull();
  });

  it('only on the first subscription ever charged', () => {
    // Never charged yet (its free days)
    expect(refundOffer({ subscription: sub(), runs: [run({ chargedAt: null })], now: at(1) })).toBeNull();
    // A second subscription, after an earlier one was paid
    const earlier = run({ stripeSubscriptionId: 'sub_0', chargedAt: at(-60) });
    expect(refundOffer({ subscription: sub(), runs: [earlier, run()], now: at(1) })).toBeNull();
    // An earlier one that never charged doesn't count
    expect(refundOffer({ subscription: sub(), runs: [run({ stripeSubscriptionId: 'sub_0', chargedAt: null }), run()], now: at(1) })).toEqual({ until: at(14) });
  });

  it('once per account, but a refund cut short on this subscription can be finished', () => {
    expect(refundOffer({ subscription: sub(), runs: [run()], refund: { stripeSubscriptionId: 'sub_0' }, now: at(1) })).toBeNull();
    expect(refundOffer({ subscription: sub(), runs: [run()], refund: { stripeSubscriptionId: 'sub_1' }, now: at(1) })).toEqual({ until: at(14) });
  });
});

describe('"Cancel and refund": what’s given back', () => {
  const invoice = (over = {}) => ({ status: 'paid', amount_paid: 599, currency: 'gbp', payment_intent: 'pi_1', ...over });

  it('every paid invoice of the subscription, and their total', () => {
    const later = invoice({ amount_paid: 200, payment_intent: null, payments: { data: [{ payment: { payment_intent: 'pi_2' } }] } });
    expect(refundOfInvoices([invoice(), later], invoicePaymentIntentIds)).toEqual({ paymentIntents: ['pi_1', 'pi_2'], amount: 799, currency: 'gbp' });
  });

  it('nothing for a free-days invoice or one not paid', () => {
    const none = refundOfInvoices([invoice({ amount_paid: 0 }), invoice({ status: 'open' })], invoicePaymentIntentIds);
    expect(none).toEqual({ paymentIntents: [], amount: 0, currency: null });
  });
});

describe('an invite’s month waits out the friend’s 14 days', () => {
  it('is due for a first payment made over 14 days ago', () => {
    expect(rewardsDueBefore(at(14))).toEqual(CHARGED);
  });
});
