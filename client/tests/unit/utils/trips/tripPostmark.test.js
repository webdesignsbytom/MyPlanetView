import { describe, expect, it } from 'vitest';
import { tripPostmarkFor } from '@/utils/trips/tripPostmark';

// 23 Dec 2026, the user's wish: the daily landmark's mix of stamps, different per page
describe('tripPostmarkFor', () => {
  it('gives each country one of three postmarks, the same one every time', () => {
    expect([tripPostmarkFor('US'), tripPostmarkFor('IT'), tripPostmarkFor('FR')].map((mark) => [mark.ink, mark.bottom])).toEqual([
      ['postmark-green', 'VOYAGE'],
      ['postmark-blue', 'MAIL'],
      ['postmark-brown', 'ADVENTURE'],
    ]);
    expect(tripPostmarkFor('IT')).toBe(tripPostmarkFor('IT'));
  });

  it('gives a photo with no country the green “Bon voyage”', () => {
    expect(tripPostmarkFor(undefined).bottom).toBe('VOYAGE');
    expect(tripPostmarkFor(null).middle).toBe('ship');
  });
});
