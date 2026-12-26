// @vitest-environment node
// What members say (src/utils/members/membersSay.js; docs/history/HISTORY.md job 15): the checks on each
// quote, review and the review site, and the words the Pricing and home pages show.
import { describe, expect, it } from 'vitest';
import {
  QUOTE_MAX_CHARS,
  REVIEW_MAX_CHARS,
  colouredInText,
  homeQuote,
  memberWordsProblems,
  quoteByline,
  quoteProblems,
  reviewByline,
  reviewProblems,
  reviewSiteLine,
  reviewSiteProblems,
  starWords,
} from '@/utils/members/membersSay';

const QUOTE = { words: 'I finally have every trip in one place.', name: 'Sam', from: 'Manchester', plan: 'PREMIUM', agreed: '2027-01-12, by email' };
const REVIEW = { rating: 4, words: 'The passport is my favourite thing.', name: 'Jo T.', date: '2027-02-03', site: 'Trustpilot', url: 'https://www.trustpilot.com/reviews/1' };
const SITE = { name: 'Trustpilot', url: 'https://www.trustpilot.com/review/example', rating: 4.8, count: 1234, checked: '2027-03-01' };

describe('the checks', () => {
  it('passes a whole quote, review and review site', () => {
    expect(quoteProblems(QUOTE)).toEqual([]);
    expect(quoteProblems({ ...QUOTE, home: true })).toEqual([]);
    expect(reviewProblems(REVIEW)).toEqual([]);
    expect(reviewSiteProblems(SITE)).toEqual([]);
    expect(memberWordsProblems({ quotes: [QUOTE], reviews: [REVIEW], site: SITE })).toEqual([]);
    expect(memberWordsProblems()).toEqual([]);
  });

  it('wants a quote’s words, a first name, where from, the plan and the yes in writing', () => {
    expect(quoteProblems({})).toHaveLength(5);
    expect(quoteProblems({ ...QUOTE, words: 'x'.repeat(QUOTE_MAX_CHARS + 1) })).toHaveLength(1);
    expect(quoteProblems({ ...QUOTE, words: ' Padded ' })).toHaveLength(1);
    expect(quoteProblems({ ...QUOTE, name: 'Sam Carter' })).toEqual(['a first name']);
    expect(quoteProblems({ ...QUOTE, plan: 'GOLD' })).toEqual(['their plan (FREE, REGULAR or PREMIUM)']);
    // Never shown without a yes: the day and the way
    expect(quoteProblems({ ...QUOTE, agreed: undefined })).toEqual(['the day and the way they said yes ("2027-01-12, by email")']);
    expect(quoteProblems({ ...QUOTE, agreed: '2027-01-12' })).toHaveLength(1);
    expect(quoteProblems({ ...QUOTE, agreed: 'yes' })).toHaveLength(1);
    expect(quoteProblems({ ...QUOTE, home: 'yes' })).toEqual(['`home` only as true']);
  });

  it('wants a review’s stars, words, name, day, site and its own link', () => {
    expect(reviewProblems({})).toHaveLength(6);
    for (const rating of [0, 6, 4.5, '5']) expect(reviewProblems({ ...REVIEW, rating })).toEqual(['its stars (1 to 5)']);
    expect(reviewProblems({ ...REVIEW, words: 'x'.repeat(REVIEW_MAX_CHARS + 1) })).toHaveLength(1);
    expect(reviewProblems({ ...REVIEW, date: '2027-02-30x' })).toEqual(['the day it was posted (YYYY-MM-DD)']);
    expect(reviewProblems({ ...REVIEW, url: 'http://www.trustpilot.com/reviews/1' })).toEqual(['its https link']);
  });

  it('wants the review site’s name, link, rating to one decimal, count and the day it was checked', () => {
    expect(reviewSiteProblems({})).toHaveLength(5);
    expect(reviewSiteProblems({ ...SITE, rating: 4.85 })).toEqual(['its rating (0 to 5, one decimal)']);
    expect(reviewSiteProblems({ ...SITE, rating: 5.1 })).toHaveLength(1);
    expect(reviewSiteProblems({ ...SITE, count: 0 })).toEqual(['how many reviews']);
  });

  it('names each entry with a problem, and allows one home quote', () => {
    expect(memberWordsProblems({ quotes: [QUOTE, { ...QUOTE, plan: 'X' }], reviews: [{ ...REVIEW, rating: 9 }], site: { ...SITE, count: 0 } })).toEqual([
      'Quote 2: their plan (FREE, REGULAR or PREMIUM)',
      'Review 1: its stars (1 to 5)',
      'The review site: how many reviews',
    ]);
    expect(memberWordsProblems({ quotes: [{ ...QUOTE, home: true }, { ...QUOTE, home: true }] })).toEqual(['Only one quote is the home page’s']);
  });
});

describe('the words', () => {
  it('picks the home page’s quote: the one marked, else the first, else none', () => {
    const other = { ...QUOTE, name: 'Jo' };
    expect(homeQuote([QUOTE, { ...other, home: true }])).toEqual({ ...other, home: true });
    expect(homeQuote([QUOTE, other])).toBe(QUOTE);
    expect(homeQuote([])).toBeNull();
    expect(homeQuote()).toBeNull();
  });

  it('says who and where', () => {
    expect(quoteByline(QUOTE)).toBe('Sam from Manchester, First Class member');
    expect(quoteByline({ ...QUOTE, plan: 'FREE' })).toBe('Sam from Manchester, Economy member');
    expect(reviewByline(REVIEW)).toBe('Jo T. on Trustpilot, 3 February 2027');
    expect(reviewByline(REVIEW, { us: true })).toBe('Jo T. on Trustpilot, 02/03/2027');
    expect(starWords(4)).toBe('4 out of 5 stars');
    expect(reviewSiteLine(SITE)).toBe('Rated 4.8 out of 5 from 1,234 reviews on Trustpilot (March 2027)');
    expect(reviewSiteLine({ ...SITE, rating: 5, count: 1 })).toBe('Rated 5.0 out of 5 from 1 review on Trustpilot (March 2027)');
    expect(colouredInText(48210)).toBe('48,210 countries coloured in on My Planet View');
  });
});
