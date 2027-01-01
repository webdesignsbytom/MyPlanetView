// The test site's sample quotes, reviews and count (src/dev/memberSamples.js): whole entries, as
// real ones must be, so the pages show them exactly as they'll show real ones.
import { afterEach, describe, expect, it } from 'vitest';
import {
  MEMBER_SAMPLES_KEY,
  SAMPLE_COLOURED_IN,
  SAMPLE_QUOTES,
  SAMPLE_REVIEWS,
  SAMPLE_REVIEW_SITE,
  memberSamplesOn,
} from '@/dev/memberSamples';
import { COMMUNITY_COUNT_MIN } from '../../../../server/src/utils/communityCounts.js';
import { memberWordsProblems } from '@/utils/members/membersSay';

afterEach(() => localStorage.clear());

describe('the samples', () => {
  it('pass every check a real entry must', () => {
    expect(memberWordsProblems({ quotes: SAMPLE_QUOTES, reviews: SAMPLE_REVIEWS, site: SAMPLE_REVIEW_SITE })).toEqual([]);
  });

  it('fill the Pricing page’s rows, give the home page one short quote, and never repeat', () => {
    expect(SAMPLE_QUOTES).toHaveLength(6);
    expect(SAMPLE_REVIEWS).toHaveLength(3);
    const home = SAMPLE_QUOTES.filter((quote) => quote.home);
    expect(home).toHaveLength(1);
    expect(home[0].words.length).toBeLessThanOrEqual(80);
    expect(new Set(SAMPLE_QUOTES.map((quote) => quote.words)).size).toBe(SAMPLE_QUOTES.length);
    expect(new Set(SAMPLE_REVIEWS.map((review) => review.url)).size).toBe(SAMPLE_REVIEWS.length);
  });

  it('link nowhere real, and say they’re samples where they say how they were agreed', () => {
    for (const { url } of [...SAMPLE_REVIEWS, SAMPLE_REVIEW_SITE]) expect(new URL(url).hostname).toBe('example.com');
    for (const quote of SAMPLE_QUOTES) expect(quote.agreed).toMatch(/a sample for the test site$/);
  });

  it('count enough to show', () => {
    expect(SAMPLE_COLOURED_IN).toBeGreaterThanOrEqual(COMMUNITY_COUNT_MIN);
  });
});

describe('memberSamplesOn', () => {
  it('is on unless this browser switched it off', () => {
    localStorage.removeItem(MEMBER_SAMPLES_KEY);
    expect(memberSamplesOn()).toBe(true);
    localStorage.setItem(MEMBER_SAMPLES_KEY, 'off');
    expect(memberSamplesOn()).toBe(false);
  });
});
