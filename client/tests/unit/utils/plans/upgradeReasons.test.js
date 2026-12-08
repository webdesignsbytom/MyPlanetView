// @vitest-environment node
// The upgrade dialog's words (src/utils/plans/upgradeReasons.js; 7 Dec 2026, the user's wish):
// one entry per limit, what each plan gives for it, and every limit the server can name has
// words (server/src/utils/planLimits.js PLAN_LIMITS).
import { describe, expect, it } from 'vitest';
import { PLAN_LIMITS } from '../../../../../server/src/utils/planLimits.js';
import {
  ECONOMY_MAP_TEXT,
  TOP_PLAN_TEXT,
  UPGRADE_LIMITS,
  askOwnerText,
  hasUpgradeWords,
  upgradeChoices,
  upgradeWords,
} from '@/utils/plans/upgradeReasons';

describe('every limit has words', () => {
  it('each one the server can send, and the site’s own notes on originals and ads', () => {
    for (const limit of PLAN_LIMITS) expect(hasUpgradeWords(limit), limit).toBe(true);
    expect(UPGRADE_LIMITS).toEqual(expect.arrayContaining([...PLAN_LIMITS, 'originals', 'ads']));
    expect(hasUpgradeWords('nonsense')).toBe(false);
    for (const limit of UPGRADE_LIMITS) {
      const words = upgradeWords(limit, { used: 3, max: 3, place: 'FR' });
      expect(words.title, limit).toBeTruthy();
      expect(words.why, limit).toBeTruthy();
    }
  });
});

describe('what each plan gives', () => {
  const plans = (limit, from) => upgradeChoices(limit, from).map((c) => c.plan);

  it('Economy sees two plans, Business one, First Class none', () => {
    expect(plans('photosPerCountry', 'FREE')).toEqual(['REGULAR', 'PREMIUM']);
    expect(plans('photosPerCountry', 'REGULAR')).toEqual(['PREMIUM']);
    expect(plans('photosPerCountry', 'PREMIUM')).toEqual([]);
    expect(plans('photoShows', 'FREE')).toEqual(['REGULAR', 'PREMIUM']);
    expect(plans('photoShows', 'REGULAR')).toEqual(['PREMIUM']);
  });

  it('only the plans that lift that limit', () => {
    // Videos and their counts: First Class alone
    expect(plans('videos', 'FREE')).toEqual(['PREMIUM']);
    expect(plans('videos', 'REGULAR')).toEqual(['PREMIUM']);
    expect(plans('videosPerCountry', 'PREMIUM')).toEqual([]);
    // Storage is a paid map's (Economy keeps print copies, with no storage limit)
    expect(plans('storage', 'REGULAR')).toEqual(['PREMIUM']);
    expect(plans('storage', 'PREMIUM')).toEqual([]);
    // Originals and postcard fronts: Business has them, so a Business member is offered nothing
    expect(plans('originals', 'FREE')).toEqual(['REGULAR', 'PREMIUM']);
    expect(plans('originals', 'REGULAR')).toEqual([]);
    expect(plans('postcardFront', 'FREE')).toEqual(['REGULAR', 'PREMIUM']);
    expect(plans('postcardFront', 'REGULAR')).toEqual([]);
    // No ads (9 Dec 2026): any paid plan, so Business and First Class for Economy, nothing above
    expect(plans('ads', 'FREE')).toEqual(['REGULAR', 'PREMIUM']);
    expect(plans('ads', 'REGULAR')).toEqual([]);
    expect(upgradeChoices('ads', 'FREE')[0].gives).toBe('no ads, on any map you open');
    expect(upgradeWords('ads')).toEqual({
      title: 'No ads with Business or First Class',
      detail: 'On Economy, photo galleries show a travel offer after every 12 photos, and slideshows one at the end.',
      why: 'Business and First Class show none, on your maps or anyone else’s.',
    });
    // An extra map is its own purchase
    expect(plans('extraMap', 'FREE')).toEqual([]);
    expect(upgradeChoices('nonsense', 'FREE')).toEqual([]);
  });

  it('in words, from the plans’ own numbers', () => {
    expect(upgradeChoices('photosPerCountry', 'FREE')).toEqual([
      { plan: 'REGULAR', name: 'Business', gives: '200 photos of each country' },
      { plan: 'PREMIUM', name: 'First Class', gives: '1,000 photos of each country' },
    ]);
    expect(upgradeChoices('storage', 'REGULAR')[0].gives).toBe('200 GB of photos on each map');
    expect(upgradeChoices('videos', 'FREE')[0].gives).toBe('videos: 20 of each country, up to 3 minutes each');
    expect(upgradeChoices('photoShows', 'REGULAR')[0].gives).toBe('100 saved slideshows on each map');
  });
});

describe('what was hit', () => {
  it('names the country and its numbers', () => {
    expect(upgradeWords('photosPerCountry', { used: 30, max: 30, place: 'FR' })).toMatchObject({
      title: 'France is full',
      detail: '30 of 30 photos of France on this map.',
    });
    expect(upgradeWords('photosPerCountry', { used: 30, max: 30 })).toMatchObject({
      title: 'This country is full',
      detail: '30 of 30 photos of this country on this map.',
    });
    expect(upgradeWords('storage', { used: 50e9, max: 50e9 }).detail).toBe('50 GB of 50 GB of photos on this map.');
    expect(upgradeWords('photoShows', { used: 2, max: 2 }).detail).toBe('2 of 2 slideshows saved on this map.');
  });

  it('a refusal’s own words come first, as they name the country', () => {
    const message = '30 of 30 photos of Spain on this map. Upgrade to add more.';
    expect(upgradeWords('photosPerCountry', { used: 30, max: 30, message }).detail).toBe(message);
    // Without numbers or a message: no count to give
    expect(upgradeWords('photoShows', {}).detail).toBe('');
    // A limit that counts nothing keeps its own line
    expect(upgradeWords('videos', { message: 'Videos are part of First Class.' }).detail).toBe('This map’s plan keeps photos only.');
    expect(upgradeWords('postcardFront').title).toBe('Landmark and photo fronts are part of Business');
  });

  it('who to ask, and the cases with nothing to buy', () => {
    expect(askOwnerText('Sam')).toBe('A map’s plan is its owner’s. Ask Sam, the map’s owner, if they’d like to upgrade it.');
    expect(askOwnerText(null)).toBe('A map’s plan is its owner’s. Ask the map’s owner if they’d like to upgrade it.');
    expect(ECONOMY_MAP_TEXT).toContain('two free maps');
    expect(TOP_PLAN_TEXT).toContain('First Class is our top plan');
  });
});
