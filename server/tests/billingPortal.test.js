import { describe, expect, it } from 'vitest';
import { isPortalFlow, portalSessionParams } from '../src/utils/billingPortal.js';

const ASK = { customerId: 'cus_1', subscriptionId: 'sub_1', returnUrl: 'https://myplanetview.me/account' };

describe('billingPortal', () => {
  it('opens with no flow or "cancel", nothing else', () => {
    expect(isPortalFlow(undefined)).toBe(true);
    expect(isPortalFlow('cancel')).toBe(true);
    for (const flow of ['refund', '', null, 1, 'CANCEL']) expect(isPortalFlow(flow)).toBe(false);
  });

  it('the plain portal goes back to the account page', () => {
    expect(portalSessionParams(ASK)).toEqual({ customer: 'cus_1', return_url: 'https://myplanetview.me/account' });
  });

  // 24 Dec 2026, the user's wish: the account page's Economy ticket
  it('"cancel" opens it on cancelling the subscription, back to the account page when done', () => {
    expect(portalSessionParams({ ...ASK, flow: 'cancel' })).toEqual({
      customer: 'cus_1',
      return_url: 'https://myplanetview.me/account',
      flow_data: {
        type: 'subscription_cancel',
        subscription_cancel: { subscription: 'sub_1' },
        after_completion: { type: 'redirect', redirect: { return_url: 'https://myplanetview.me/account' } },
      },
    });
  });
});
