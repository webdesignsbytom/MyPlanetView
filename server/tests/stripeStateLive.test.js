// Stripe's own view, read before a Checkout starts and when a duplicate is refunded (26 Dec 2026:
// no second subscription, and a duplicate's payment refunded without anyone doing it by hand)
import { describe, expect, it } from 'vitest';
import { invoicePaymentIntentIds, liveStripeSubscription } from '../src/utils/stripeState.js';

describe('liveStripeSubscription', () => {
  it('finds the first subscription that hasn’t ended', () => {
    const subs = [
      { id: 'sub_old', status: 'canceled' },
      { id: 'sub_gone', status: 'incomplete_expired' },
      { id: 'sub_trial', status: 'trialing' },
      { id: 'sub_later', status: 'active' },
    ];
    expect(liveStripeSubscription(subs)).toBe(subs[2]);
  });

  it('counts every status but the ended ones as live', () => {
    for (const status of ['active', 'trialing', 'past_due', 'unpaid', 'incomplete', 'paused']) {
      expect(liveStripeSubscription([{ id: 'sub_1', status }])?.id).toBe('sub_1');
    }
  });

  it('is null for none, only ended ones, or anything not a list', () => {
    expect(liveStripeSubscription([])).toBeNull();
    expect(liveStripeSubscription([{ id: 'sub_1', status: 'canceled' }])).toBeNull();
    expect(liveStripeSubscription(undefined)).toBeNull();
    expect(liveStripeSubscription({ data: [] })).toBeNull();
    expect(liveStripeSubscription([{ status: 'active' }, { id: 'sub_2' }, null])).toBeNull();
  });
});

describe('invoicePaymentIntentIds', () => {
  it('names each payment intent of a paid invoice once, the new shape and the old', () => {
    const invoice = {
      status: 'paid',
      amount_paid: 799,
      payments: { data: [{ payment: { payment_intent: 'pi_1' } }, { payment: { payment_intent: { id: 'pi_2' } } }, { payment: {} }] },
      payment_intent: 'pi_1',
    };
    expect(invoicePaymentIntentIds(invoice)).toEqual(['pi_1', 'pi_2']);
    expect(invoicePaymentIntentIds({ status: 'paid', amount_paid: 599, payment_intent: 'pi_old' })).toEqual(['pi_old']);
  });

  it('is empty when nothing was paid: a trial’s £0 invoice, one still open, or none', () => {
    expect(invoicePaymentIntentIds({ status: 'paid', amount_paid: 0, payment_intent: 'pi_1' })).toEqual([]);
    expect(invoicePaymentIntentIds({ status: 'open', amount_paid: 799, payment_intent: 'pi_1' })).toEqual([]);
    expect(invoicePaymentIntentIds({ status: 'void', amount_paid: 0 })).toEqual([]);
    expect(invoicePaymentIntentIds(null)).toEqual([]);
  });
});
