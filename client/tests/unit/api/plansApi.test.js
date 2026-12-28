import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import client from '@/api/client';
import * as api from '@/api/plansApi';

vi.mock('@/api/client', async () => {
  const { makeFakeClient } = await import('./fakeClient.js');
  return { default: makeFakeClient(), apiHost: '' };
});

// The setup picks pounds; a browser in Paris guesses euros. Every billing request says both
// (docs/API.md "Prices in your currency"): a GET in its query, a POST in its body
beforeEach(() => {
  client.reset();
  vi.spyOn(Intl.DateTimeFormat.prototype, 'resolvedOptions').mockReturnValue({ timeZone: 'Europe/Paris' });
});
afterEach(() => vi.restoreAllMocks());

const ASK = { params: { currency: 'GBP', guess: 'EUR' } };
const SAY = { currency: 'GBP', currencyGuess: 'EUR' };

const CASES = [
  ['getBilling', () => api.getBilling(), 'get', ['/api/billing', true, ASK]],
  // Back from Checkout: what was paid for, recorded from Stripe (27 Dec 2026)
  ['syncBilling', () => api.syncBilling(), 'post', ['/api/billing/sync', SAY]],
  ['startCheckout', () => api.startCheckout({ plan: 'REGULAR', interval: 'month' }), 'post', ['/api/billing/checkout', { plan: 'REGULAR', interval: 'month', extraMaps: 0, ...SAY }]],
  ['startCheckout', () => api.startCheckout({ plan: 'FREE', interval: 'year', extraMaps: 2 }), 'post', ['/api/billing/checkout', { plan: 'FREE', interval: 'year', extraMaps: 2, ...SAY }]],
  // From the plan page after sign-up: Stripe comes back to the map's setup (server utils/checkoutReturn.js)
  ['startCheckout', () => api.startCheckout({ plan: 'REGULAR', interval: 'month', from: api.CHECKOUT_FROM_SIGN_UP }), 'post', ['/api/billing/checkout', { plan: 'REGULAR', interval: 'month', extraMaps: 0, from: 'sign-up', ...SAY }]],
  ['changePlan', () => api.changePlan({ plan: 'PREMIUM', interval: 'year', extra: 'dropped' }), 'post', ['/api/billing/change-plan', { plan: 'PREMIUM', interval: 'year', ...SAY }]],
  ['setExtraMaps', () => api.setExtraMaps({ quantity: 3 }), 'post', ['/api/billing/extra-maps', { quantity: 3, ...SAY }]],
  ['setExtraMaps', () => api.setExtraMaps({ quantity: 1, interval: 'month' }), 'post', ['/api/billing/extra-maps', { quantity: 1, interval: 'month', ...SAY }]],
  // The currency kept on the account (docs/API.md "Prices in your currency")
  ['saveCurrency', () => api.saveCurrency('AUD'), 'put', ['/api/billing/currency', { currency: 'AUD' }]],
  ['openBillingPortal', () => api.openBillingPortal(), 'post', ['/api/billing/portal', {}]],
  ['openBillingPortal', () => api.openBillingPortal({ flow: 'cancel' }), 'post', ['/api/billing/portal', { flow: 'cancel' }]],
  // "Cancel and refund": no choices, only the currency every billing call sends
  ['refundPlan', () => api.refundPlan(), 'post', ['/api/billing/refund', SAY]],
  // Free trials (docs/API.md "Free trials")
  ['startTrial', () => api.startTrial('PREMIUM'), 'post', ['/api/billing/trials', { plan: 'PREMIUM', interval: 'MONTH', ...SAY }]],
  // Paid yearly once the trial ends
  ['startTrial', () => api.startTrial('REGULAR', 'YEAR'), 'post', ['/api/billing/trials', { plan: 'REGULAR', interval: 'YEAR', ...SAY }]],
  ['startTrial', () => api.startTrial('PREMIUM', 'MONTH', { from: api.CHECKOUT_FROM_SIGN_UP }), 'post', ['/api/billing/trials', { plan: 'PREMIUM', interval: 'MONTH', from: 'sign-up', ...SAY }]],
  ['getTrial', () => api.getTrial(), 'get', ['/api/billing/trial', true, ASK]],
  // A special offer running (HISTORY.md job 22)
  ['getDeal', () => api.getDeal(), 'get', ['/api/billing/deal', true, ASK]],
  // The founding members' price (docs/API.md "Founding members' price"): anyone may ask
  ['getFoundingOffer', () => api.getFoundingOffer(), 'get', ['/api/billing/founding']],
  ['getLeavingOptions', () => api.getLeavingOptions(), 'get', ['/api/users/leaving-options']],
  ['putLeavingPlan', () => api.putLeavingPlan({ maps: [], leavePhotos: true }), 'put', ['/api/users/leaving-plan', { maps: [], leavePhotos: true }]],
  ['getPlanGrants', () => api.getPlanGrants('u 1'), 'get', ['/api/users/admin/plan-grants/u%201']],
  ['createPlanGrant', () => api.createPlanGrant('u1', { plan: 'REGULAR', months: 24, reason: 'Creator' }), 'post', ['/api/users/admin/plan-grants/u1', { plan: 'REGULAR', months: 24, reason: 'Creator' }]],
  // An empty reason isn't sent
  ['createPlanGrant', () => api.createPlanGrant('u1', { plan: 'REGULAR', months: 1, reason: '' }), 'post', ['/api/users/admin/plan-grants/u1', { plan: 'REGULAR', months: 1, reason: undefined }]],
  ['endPlanGrant', () => api.endPlanGrant('g1'), 'patch', ['/api/users/admin/end-plan-grant/g1', {}]],
  [
    'adminTransferMap',
    () => api.adminTransferMap({ mapId: 'm1', toEmail: 'jo@example.com', keepOldOwnerAsEditor: true }),
    'post',
    ['/api/users/admin/transfer-map', { mapId: 'm1', toEmail: 'jo@example.com', keepOldOwnerAsEditor: true }],
  ],
];

describe('plansApi', () => {
  it.each(CASES)('%s calls the right method and path', async (_name, call, method, args) => {
    client.answerWith({ url: '/x' });
    await expect(call()).resolves.toEqual({ url: '/x' });
    expect(client[method]).toHaveBeenCalledTimes(1);
    expect(client[method]).toHaveBeenCalledWith(...args);
  });

  it('covers every function it exports', () => {
    const calls = Object.keys(api).filter((name) => typeof api[name] === 'function');
    expect(calls.sort()).toEqual([...new Set(CASES.map(([name]) => name))].sort());
  });

  it('names the sign-up plan page as where a checkout or trial starts from, as the server reads it', () => {
    expect(api.CHECKOUT_FROM_SIGN_UP).toBe('sign-up');
  });
});
