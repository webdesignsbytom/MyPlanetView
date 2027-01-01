// "Guess where I was": the client's copy of the server's scoring (utils/guess/guessScoring.js).
import { describe, expect, it } from 'vitest';
import { guessMatches, roundPoints } from '@/utils/guess/guessScoring';

describe('the scoring, as the server’s', () => {
  it('gives 1,000 for the right place and fewer the further off', () => {
    expect(roundPoints({ correct: true, distanceKm: 0 })).toBe(1000);
    expect(roundPoints({ correct: false, distanceKm: 1100 })).toBe(462);
    expect(roundPoints({ correct: false, distanceKm: Number.NaN })).toBe(0);
  });
  it('matches a place, a region in its country and a nation in an unsplit UK', () => {
    expect(guessMatches('IT', 'IT')).toBe(true);
    expect(guessMatches('XH', 'US')).toBe(true);
    expect(guessMatches('XC', 'GB')).toBe(true);
    expect(guessMatches('GB', 'XC')).toBe(false);
    expect(guessMatches('FR', 'IT')).toBe(false);
  });
});
