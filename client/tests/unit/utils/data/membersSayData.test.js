// @vitest-environment node
// What members say (src/utils/data/membersSayData.js; docs/history/HISTORY.md job 15): every quote, review
// and the review site as the checks want them, so a quote without the person's yes in writing,
// or a review without its link, fails here before it can reach the site.
import { describe, expect, it } from 'vitest';
import { MEMBER_QUOTES, MEMBER_REVIEWS, REVIEW_SITE } from '@/utils/data/membersSayData';
import { memberWordsProblems } from '@/utils/members/membersSay';

describe('membersSayData', () => {
  it('has only whole, real entries', () => {
    expect(Array.isArray(MEMBER_QUOTES)).toBe(true);
    expect(Array.isArray(MEMBER_REVIEWS)).toBe(true);
    expect(memberWordsProblems({ quotes: MEMBER_QUOTES, reviews: MEMBER_REVIEWS, site: REVIEW_SITE })).toEqual([]);
  });

  it('has no quote or review twice', () => {
    const quotes = MEMBER_QUOTES.map((quote) => quote.words);
    expect(new Set(quotes).size).toBe(quotes.length);
    const reviews = MEMBER_REVIEWS.map((review) => review.url);
    expect(new Set(reviews).size).toBe(reviews.length);
  });
});
