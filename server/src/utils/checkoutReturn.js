// Where a plan's Stripe Checkout comes back to (docs/API.md "Plans and billing"): the account
// page, or, from the plan page straight after sign-up (`from: 'sign-up'`; 25 Dec 2026, the
// user's wish), on to setting up the map when it went through and back to the plan page when
// it didn't. Tested in tests/checkoutReturn.test.js.

export const CHECKOUT_FROM_SIGN_UP = 'sign-up';

/** Stripe's `success_url` and `cancel_url` on `origin`; a free trial's success says so. */
export function checkoutReturnUrls(origin, { from, isTrial = false } = {}) {
  const done = isTrial ? '?billing=trial' : '?billing=success';
  if (from === CHECKOUT_FROM_SIGN_UP) {
    return { success_url: `${origin}/welcome${done}`, cancel_url: `${origin}/welcome/plan?billing=cancelled` };
  }
  return { success_url: `${origin}/account${done}`, cancel_url: `${origin}/account?billing=cancelled` };
}
