// A one-off Checkout's payment (gifts and the print shop; docs/API.md "Late payments"): a card's
// is paid when the Checkout completes; a bank debit's, or another slow method's, completes unpaid
// and clears days later, Stripe saying so with `checkout.session.async_payment_succeeded` or
// `_failed` (31 Dec 2026, the user's choice: the site picks the late ones up). Pure, tested.

/** How long a payment on its way keeps its gift or order from the clean-up, should Stripe never say. */
export const LATE_PAYMENT_DAYS = 30;

/** The webhook's Checkout events. */
export const CHECKOUT_EVENTS = Object.freeze([
  'checkout.session.completed',
  'checkout.session.async_payment_succeeded',
  'checkout.session.async_payment_failed',
]);

/**
 * What a Checkout event says of its payment. -> 'paid', 'pending' (completed, its money still on
 * its way), 'failed' (the late payment didn't clear), or null (nothing to do)
 */
export function checkoutPayment(session, eventType = 'checkout.session.completed') {
  if (eventType === 'checkout.session.async_payment_failed') return 'failed';
  if (session?.payment_status === 'paid') return 'paid';
  return eventType === 'checkout.session.completed' && session?.payment_status === 'unpaid' ? 'pending' : null;
}
