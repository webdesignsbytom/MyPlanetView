// The share card's design and map style kept for each kind of card (22 Dec 2026, the user's wish:
// "next time for each share option it loads the previous style first in the options list")
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { CARD_DESIGN_KEY, designsKeptFirst, keepCardDesign, keptCardDesign } from '@/utils/shareCard/cardDesignChoice';

beforeEach(() => {
  window.localStorage.clear();
  vi.restoreAllMocks();
});

describe('keptCardDesign and keepCardDesign', () => {
  it('keeps each kind of card’s design and map style on the device', () => {
    expect(keptCardDesign('map')).toEqual({ design: null, mapStyle: null });
    keepCardDesign('map', { design: 'ticketCreamOpen', mapStyle: 'sepia' });
    keepCardDesign('trip', { design: 'tripRouteBurgundy' });
    expect(keptCardDesign('map')).toEqual({ design: 'ticketCreamOpen', mapStyle: 'sepia' });
    expect(keptCardDesign('trip')).toEqual({ design: 'tripRouteBurgundy', mapStyle: null });
    expect(JSON.parse(window.localStorage.getItem(CARD_DESIGN_KEY))).toEqual({
      map: { design: 'ticketCreamOpen', mapStyle: 'sepia' },
      trip: { design: 'tripRouteBurgundy', mapStyle: null },
    });
    // The design's own map again
    keepCardDesign('map', { design: 'ticketCreamOpen', mapStyle: null });
    expect(keptCardDesign('map').mapStyle).toBeNull();
  });

  it('starts afresh from anything it can’t read, and keeps nothing without a kind', () => {
    window.localStorage.setItem(CARD_DESIGN_KEY, 'not json');
    expect(keptCardDesign('map')).toEqual({ design: null, mapStyle: null });
    window.localStorage.setItem(CARD_DESIGN_KEY, JSON.stringify({ map: { design: 4, mapStyle: ['x'] } }));
    expect(keptCardDesign('map')).toEqual({ design: null, mapStyle: null });
    window.localStorage.setItem(CARD_DESIGN_KEY, '[]');
    keepCardDesign('map', { design: 'ticketNavyOpen' });
    expect(keptCardDesign('map').design).toBe('ticketNavyOpen');
    keepCardDesign(undefined, { design: 'ticketNavyOpen' });
    expect(Object.keys(JSON.parse(window.localStorage.getItem(CARD_DESIGN_KEY)))).toEqual(['map']);
  });

  it('carries on when storage is off', () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new Error('off');
    });
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('off');
    });
    expect(() => keepCardDesign('map', { design: 'ticketNavyOpen' })).not.toThrow();
    expect(keptCardDesign('map')).toEqual({ design: null, mapStyle: null });
  });
});

describe('designsKeptFirst', () => {
  const DESIGNS = [{ id: 'a' }, { id: 'b' }, { id: 'c' }];

  it('puts the kept design first, the rest in their order', () => {
    expect(designsKeptFirst(DESIGNS, 'c').map((design) => design.id)).toEqual(['c', 'a', 'b']);
    expect(designsKeptFirst(DESIGNS, 'a')).toEqual(DESIGNS);
    // One no longer offered (a year with no trips): their own order
    expect(designsKeptFirst(DESIGNS, 'gone')).toEqual(DESIGNS);
    expect(designsKeptFirst(DESIGNS, null)).toEqual(DESIGNS);
  });
});
