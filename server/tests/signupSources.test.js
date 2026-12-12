// Where sign-ups come from (src/utils/signupSources.js), pure.
import { describe, expect, it } from 'vitest';
import {
  DIRECT_SOURCE,
  FUNNEL_STEPS,
  REFERRER_SOURCES,
  SHARE_PAGE_SOURCES,
  cleanSignupSource,
  isNamedSource,
  signupSourcesView,
} from '../src/utils/signupSources.js';

describe('cleanSignupSource', () => {
  it('keeps the named sources and campaign tags, cleaned', () => {
    for (const source of [...SHARE_PAGE_SOURCES, ...REFERRER_SOURCES, DIRECT_SOURCE]) {
      expect(cleanSignupSource(source)).toBe(source);
    }
    expect(cleanSignupSource(' Creator ')).toBe('creator');
    expect(cleanSignupSource('spring_sale-2027')).toBe('spring_sale-2027');
    expect(cleanSignupSource('a'.repeat(40))).toBe('a'.repeat(40));
  });

  it('drops anything else: never a reason to refuse the sign-up', () => {
    for (const value of [null, undefined, 12, {}, '', '  ', '-starts-with-dash', 'has space', 'a'.repeat(41), 'ABCD-1234/x', 'https://x.com', 'é']) {
      expect(cleanSignupSource(value)).toBeNull();
    }
  });

  it('names the kinds apart from campaign tags', () => {
    expect(isNamedSource('shared-map')).toBe(true);
    expect(isNamedSource('google')).toBe(true);
    expect(isNamedSource('direct')).toBe(true);
    expect(isNamedSource('creator')).toBe(false);
  });
});

describe('signupSourcesView', () => {
  const row = (source, recent, n) => ({ source, recent, ...Object.fromEntries(FUNNEL_STEPS.map((step, i) => [step, Math.max(0, n - i)])) });

  it('adds up each source’s steps, all time and the last 30 days', () => {
    const view = signupSourcesView([row('shared-map', true, 5), row('shared-map', false, 3), row('google', false, 9), row('', false, 20)]);
    expect(view.sources.map((s) => s.source)).toEqual(['google', 'shared-map', null]);
    const shared = view.sources[1];
    expect(shared.allTime).toEqual({ signedUp: 8, verified: 6, markedCountry: 4, addedPhoto: 2, shared: 1, trial: 0, paying: 0 });
    expect(shared.recent).toEqual({ signedUp: 5, verified: 4, markedCountry: 3, addedPhoto: 2, shared: 1, trial: 0, paying: 0 });
    expect(view.totals.allTime.signedUp).toBe(37);
    expect(view.totals.recent.signedUp).toBe(5);
    expect(view.sources[0].recent.signedUp).toBe(0);
  });

  it('puts the accounts with no source last, ties by name, and copes with nothing', () => {
    const view = signupSourcesView([row('', false, 50), row('vs', false, 2), row('creator', false, 2)]);
    expect(view.sources.map((s) => s.source)).toEqual(['creator', 'vs', null]);
    expect(signupSourcesView([])).toEqual({ sources: [], totals: { recent: Object.fromEntries(FUNNEL_STEPS.map((s) => [s, 0])), allTime: Object.fromEntries(FUNNEL_STEPS.map((s) => [s, 0])) } });
    expect(signupSourcesView(undefined).sources).toEqual([]);
  });
});
