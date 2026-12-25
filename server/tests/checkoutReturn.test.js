import { describe, expect, it } from 'vitest';
import { CHECKOUT_FROM_SIGN_UP, checkoutReturnUrls } from '../src/utils/checkoutReturn.js';

const ORIGIN = 'https://myplanetview.me';

describe('checkoutReturn', () => {
  it('comes back to the account page by default', () => {
    expect(checkoutReturnUrls(ORIGIN)).toEqual({
      success_url: 'https://myplanetview.me/account?billing=success',
      cancel_url: 'https://myplanetview.me/account?billing=cancelled',
    });
    expect(checkoutReturnUrls(ORIGIN, { isTrial: true }).success_url).toBe('https://myplanetview.me/account?billing=trial');
  });

  it('from the sign-up plan page, goes on to the map setup, or back to the plan page', () => {
    expect(checkoutReturnUrls(ORIGIN, { from: CHECKOUT_FROM_SIGN_UP })).toEqual({
      success_url: 'https://myplanetview.me/welcome?billing=success',
      cancel_url: 'https://myplanetview.me/welcome/plan?billing=cancelled',
    });
    expect(checkoutReturnUrls(ORIGIN, { from: 'sign-up', isTrial: true }).success_url).toBe('https://myplanetview.me/welcome?billing=trial');
  });

  it('treats anything else as the account page', () => {
    for (const from of ['account', 'SIGN-UP', '', null, 1, 'https://evil.example']) {
      expect(checkoutReturnUrls(ORIGIN, { from }).success_url).toBe('https://myplanetview.me/account?billing=success');
    }
  });
});
