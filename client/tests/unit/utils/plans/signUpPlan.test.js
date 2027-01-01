import { describe, expect, it } from 'vitest';
import { afterSignUpPath, needsPlanChoice, pickedPlanInSearch, signUpPath, welcomePlanPath } from '@/utils/plans/signUpPlan';

const FREE = { plan: 'FREE', status: null, paymentsEnabled: true };

describe('signUpPlan', () => {
  it('carries a paid plan to the sign-up page and the plan page, Economy or none carrying nothing', () => {
    expect(signUpPath('REGULAR')).toBe('/sign-up?plan=business');
    expect(signUpPath('PREMIUM')).toBe('/sign-up?plan=first-class');
    expect(signUpPath('FREE')).toBe('/sign-up');
    expect(signUpPath(null)).toBe('/sign-up');
    expect(welcomePlanPath('PREMIUM')).toBe('/welcome/plan?plan=first-class');
    expect(welcomePlanPath(null)).toBe('/welcome/plan');
  });

  it('reads the plan back from an address, ignoring anything else', () => {
    expect(pickedPlanInSearch('?plan=business')).toBe('REGULAR');
    expect(pickedPlanInSearch('?code=SAMTRAVELS&plan=first-class')).toBe('PREMIUM');
    for (const search of ['', '?plan=economy', '?plan=REGULAR', '?plan=', undefined]) expect(pickedPlanInSearch(search)).toBeNull();
  });

  it('after sign-up, goes back to a page it came for, else to the plan page', () => {
    // Came for something: a gift, the shop, a sent trip, a join link, someone's map
    for (const page of ['/gifts', '/gift/ABCD-EFGH', '/shop/poster', '/sent-trip/tok-9', '/challenges/join/XY12', '/travel-showdown/join/AB', '/maps/map-1', '/scan?map=m1']) {
      expect(afterSignUpPath(page, '')).toBe(page);
    }
    // A sign-in guard's return to the site's own pages: nothing in them yet, so the plan page first
    for (const page of ['/map', '/account', '/account#account-plan-heading', '/welcome', '/welcome/plan', '/passport', '/bucket-list', '/scrapbook', '/trips', '/challenges', '/travel-showdown', '/map?country=FR']) {
      expect(afterSignUpPath(page, '')).toBe('/welcome/plan');
    }
    // Nowhere, or nothing usable: the plan page, naming a plan picked on the Pricing page
    expect(afterSignUpPath(null, '?plan=business')).toBe('/welcome/plan?plan=business');
    expect(afterSignUpPath('', '')).toBe('/welcome/plan');
    expect(afterSignUpPath({ pathname: '/gifts' }, '')).toBe('/welcome/plan');
    expect(afterSignUpPath('/map', '?plan=first-class')).toBe('/welcome/plan?plan=first-class');
  });

  it('asks only an Economy account with payments on and no subscription', () => {
    expect(needsPlanChoice(FREE)).toBe(true);
    // A code's plan for life, a gift: on a plan already
    expect(needsPlanChoice({ ...FREE, plan: 'PREMIUM' })).toBe(false);
    expect(needsPlanChoice({ ...FREE, status: 'trialing' })).toBe(false);
    expect(needsPlanChoice({ ...FREE, paymentsEnabled: false })).toBe(false);
    // An ended subscription is none
    expect(needsPlanChoice({ ...FREE, status: 'canceled' })).toBe(true);
    expect(needsPlanChoice(null)).toBe(false);
  });
});
