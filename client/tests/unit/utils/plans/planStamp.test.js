// @vitest-environment node
// The plan stamp's words (src/utils/plans/planStamp.js; 19 Dec 2026, the user's wish: "a stamp for
// your plan level")
import { describe, expect, it } from 'vitest';
import { mapPlanLine, planStampWords, travelClass } from '@/utils/plans/planStamp';

describe('travelClass', () => {
  it('names each plan as a class of travel', () => {
    expect(travelClass('FREE')).toBe('Economy Class');
    expect(travelClass('REGULAR')).toBe('Business Class');
    expect(travelClass('PREMIUM')).toBe('First Class');
    expect(travelClass(undefined)).toBe('Economy Class');
  });
});

describe('planStampWords', () => {
  it('gives the class’s word in capitals and a star for each step up', () => {
    expect(planStampWords('FREE')).toEqual({ id: 'FREE', name: 'Economy Class', word: 'ECONOMY', stars: 1 });
    expect(planStampWords('REGULAR')).toEqual({ id: 'REGULAR', name: 'Business Class', word: 'BUSINESS', stars: 2 });
    expect(planStampWords('PREMIUM')).toEqual({ id: 'PREMIUM', name: 'First Class', word: 'FIRST', stars: 3 });
  });

  it('is Economy’s for a plan it doesn’t know', () => {
    expect(planStampWords('GOLD').id).toBe('FREE');
    expect(planStampWords(null).stars).toBe(1);
  });
});

describe('mapPlanLine', () => {
  const PLAN = { id: 'REGULAR' };
  it('says why the map travels in its class', () => {
    expect(mapPlanLine({ tier: 'PLAN', isDefault: true, accountPlan: PLAN })).toBe('Your main map, so it travels on your Business plan.');
    expect(mapPlanLine({ tier: 'PLAN', isDefault: false, accountPlan: PLAN })).toBe('One of your extra maps, so it travels on your Business plan.');
    expect(mapPlanLine({ tier: 'ECONOMY', isDefault: false, accountPlan: PLAN })).toBe('One of your free maps, so it travels Economy.');
    expect(mapPlanLine({ tier: 'LOCKED', accountPlan: PLAN })).toMatch(/^This map is locked/);
  });

  it('says nothing without the plan fields', () => {
    expect(mapPlanLine({})).toBeNull();
    expect(mapPlanLine(null)).toBeNull();
  });
});
