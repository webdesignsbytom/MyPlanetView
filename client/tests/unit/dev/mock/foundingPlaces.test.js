// The founding members' price in mock mode (src/dev/mock/foundingPlaces.js; docs/API.md
// "Founding members' price"): the server's places over the store, counted on every request, and
// the billing routes that claim them, as the server's.
import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { setMockPlan, subscriptionOf } from '@/dev/mock/plans';
import { MOCK_FOUNDING_TAKEN_KEY, placeOf, takenPlaces } from '@/dev/mock/foundingPlaces';
import { USER, db, freshStore, get, post, registerAllRoutes, signOut } from './mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const PRICES = { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } };
const leave = (left) => localStorage.setItem(MOCK_FOUNDING_TAKEN_KEY, String(250 - left));

describe('GET /api/billing/founding', () => {
  it('counts the places for anyone: the seed’s 137 taken, or this browser’s number', async () => {
    signOut();
    // Priced in US dollars unless a currency is asked for (docs/API.md "Prices in your currency")
    const usd = { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } };
    expect((await get('/api/billing/founding')).data).toEqual({ founding: { places: 250, left: 113, currency: 'USD', prices: usd } });
    expect((await get('/api/billing/founding', { currency: 'gbp' })).data).toEqual({ founding: { places: 250, left: 113, currency: 'GBP', prices: PRICES } });
    leave(1);
    expect((await get('/api/billing/founding')).data.founding.left).toBe(1);
    localStorage.setItem(MOCK_FOUNDING_TAKEN_KEY, '900');
    expect((await get('/api/billing/founding')).data.founding.left).toBe(0);
  });
});

describe('claiming a place', () => {
  it('a Checkout on Economy pays for a place at once, and the account is a founding member', async () => {
    setMockPlan(USER, 'FREE', 0);
    leave(2);
    expect((await get('/api/billing', { currency: 'GBP' })).data.founding).toMatchObject({ places: 250, left: 2, standing: null, since: null, applies: true, prices: PRICES });
    expect((await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'YEAR' })).data).toEqual({ url: '/account?billing=success' });
    expect(subscriptionOf(USER)).toMatchObject({ plan: 'REGULAR', status: 'active', founding: true });
    expect(placeOf(USER)).toMatchObject({ holdUntil: null, endedAt: null, subscriptionRef: `sub_mock_${USER}` });
    const { founding } = (await get('/api/billing')).data;
    expect(founding).toMatchObject({ left: 1, standing: 'MEMBER', applies: true });
    expect(typeof founding.since).toBe('string');
  });

  it('a trial holds the last place through it and a month after; then none are left for anyone', async () => {
    setMockPlan(USER, 'FREE', 0);
    leave(1);
    await post('/api/billing/trials', { plan: 'PREMIUM' });
    const sub = subscriptionOf(USER);
    expect(sub).toMatchObject({ status: 'trialing', founding: true });
    const place = placeOf(USER);
    expect(place.paidAt).toBeNull();
    expect(new Date(place.holdUntil).getTime()).toBe(new Date(sub.currentPeriodEnd).getTime() + 30 * 24 * 60 * 60 * 1000);
    expect(takenPlaces()).toBe(250);
    const billing = (await get('/api/billing')).data;
    expect(billing.trial).toMatchObject({ plan: 'PREMIUM', founding: true });
    expect(billing.founding).toMatchObject({ left: 0, standing: 'HELD', applies: true });
    expect((await get('/api/billing/trial')).data.trial).toMatchObject({ founding: true });
    signOut();
    expect((await get('/api/billing/founding')).data.founding.left).toBe(0);
  });

  it('none left: the usual price, and no place', async () => {
    setMockPlan(USER, 'FREE', 0);
    leave(0);
    await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' });
    expect(subscriptionOf(USER).founding).toBe(false);
    expect(placeOf(USER)).toBeNull();
    expect((await get('/api/billing')).data.founding).toMatchObject({ left: 0, standing: null, applies: false });
    expect((await get('/api/billing')).data.trial).toBeNull();
  });

  it('a member keeps the price on a change of plan with none left; a usual-price subscriber gets none then', async () => {
    setMockPlan(USER, 'FREE', 0);
    leave(1);
    await post('/api/billing/checkout', { plan: 'REGULAR', interval: 'MONTH' });
    await post('/api/billing/change-plan', { plan: 'PREMIUM', interval: 'MONTH' });
    expect(subscriptionOf(USER)).toMatchObject({ plan: 'PREMIUM', founding: true });
    expect((await get('/api/billing')).data.founding).toMatchObject({ left: 0, standing: 'MEMBER' });

    // The mock badge's fresh start: a usual-price subscriber, with no place and none left
    setMockPlan(USER, 'REGULAR', 0);
    leave(0);
    expect(placeOf(USER)).toBeNull();
    await post('/api/billing/change-plan', { plan: 'PREMIUM', interval: 'MONTH' });
    expect(subscriptionOf(USER).founding).toBe(false);
  });

  it('extra maps alone take no place', async () => {
    setMockPlan(USER, 'FREE', 0);
    leave(5);
    await post('/api/billing/checkout', { plan: 'FREE', interval: 'MONTH', extraMaps: 1 });
    expect(placeOf(USER)).toBeNull();
    expect(db().foundingPlaces).toEqual([]);
  });
});
