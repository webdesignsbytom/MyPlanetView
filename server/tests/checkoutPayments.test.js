// A one-off Checkout's payment (gifts and the print shop; docs/API.md "Late payments", 31 Dec
// 2026, the user's choice): paid at once by card, or later by a bank debit, which can fail.
import { describe, expect, it } from 'vitest';
import { CHECKOUT_EVENTS, LATE_PAYMENT_DAYS, checkoutPayment } from '../src/utils/checkoutPayments.js';

const COMPLETED = 'checkout.session.completed';
const CLEARED = 'checkout.session.async_payment_succeeded';
const FAILED = 'checkout.session.async_payment_failed';

describe('checkoutPayment', () => {
  it('a card’s Checkout is paid when it completes', () => {
    expect(checkoutPayment({ status: 'complete', payment_status: 'paid' }, COMPLETED)).toBe('paid');
    expect(checkoutPayment({ status: 'complete', payment_status: 'paid' })).toBe('paid');
  });

  it('a bank debit’s completes with its money on its way, then clears or fails', () => {
    expect(checkoutPayment({ status: 'complete', payment_status: 'unpaid' }, COMPLETED)).toBe('pending');
    expect(checkoutPayment({ status: 'complete', payment_status: 'paid' }, CLEARED)).toBe('paid');
    expect(checkoutPayment({ status: 'complete', payment_status: 'unpaid' }, FAILED)).toBe('failed');
  });

  it('is nothing to do otherwise', () => {
    expect(checkoutPayment({ status: 'complete', payment_status: 'no_payment_required' }, COMPLETED)).toBeNull();
    expect(checkoutPayment({ status: 'complete', payment_status: 'unpaid' }, CLEARED)).toBeNull();
    expect(checkoutPayment(null, COMPLETED)).toBeNull();
  });

  it('takes the webhook’s three Checkout events, and waits a month at most', () => {
    expect(CHECKOUT_EVENTS).toEqual([COMPLETED, CLEARED, FAILED]);
    expect(LATE_PAYMENT_DAYS).toBe(30);
  });
});
