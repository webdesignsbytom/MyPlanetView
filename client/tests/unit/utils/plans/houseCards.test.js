// Our own cards in the galleries' ad slots while no travel offer is live (19 Dec 2026, the
// user's choice; a variety of them since 26 Dec 2026): src/utils/plans/houseCards.js
import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  FOUNDING_CARD_PICTURE,
  HOUSE_CARDS,
  HOUSE_CARD_KINDS,
  HOUSE_CARD_SLOT,
  forgetFoundingOffer,
  foundingCardWords,
  houseCardDay,
  houseCardFor,
  houseCardHref,
  houseCardWords,
  houseCardsByKind,
  loadFoundingOffer,
} from '@/utils/plans/houseCards';
import { TRIED_PARTS } from '@/utils/plans/triedParts';
import { getFoundingOffer } from '@/api/plansApi';

vi.mock('@/api/plansApi', () => ({ getFoundingOffer: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } } };
const OWNER = { every: 12, placement: 'GALLERY', isOwner: true, offersLive: false, founding: FOUNDING };

beforeEach(() => {
  vi.resetAllMocks();
  forgetFoundingOffer();
});

describe('houseCardFor', () => {
  it('gives the map’s owner one of our own cards in a photo gallery’s first slot', () => {
    expect(HOUSE_CARD_SLOT).toBe(0);
    const card = houseCardFor({ ...OWNER, seed: 'map:m1:FR@2026-12-26' });
    expect(['founding', ...Object.keys(HOUSE_CARDS)]).toContain(card);
    // The same gallery, the same day: the same card
    expect(houseCardFor({ ...OWNER, seed: 'map:m1:FR@2026-12-26' })).toBe(card);
  });

  it('gives none to anyone else, a paying viewer, a slideshow, or once a travel offer is live', () => {
    expect(houseCardFor({ ...OWNER, isOwner: false })).toBeNull();
    expect(houseCardFor({ ...OWNER, every: null })).toBeNull();
    expect(houseCardFor({ ...OWNER, placement: 'SLIDESHOW' })).toBeNull();
    expect(houseCardFor({ ...OWNER, offersLive: true })).toBeNull();
  });

  it('takes turns between the four kinds, a quarter each, and shows every card in time', () => {
    const counts = {};
    for (let i = 0; i < 4000; i++) {
      const card = houseCardFor({ ...OWNER, seed: `map:m${i}:FR@2026-12-26` });
      counts[card] = (counts[card] ?? 0) + 1;
    }
    const kindOf = (key) => (key === 'founding' ? 'plan' : HOUSE_CARDS[key].kind);
    const byKind = Object.entries(counts).reduce((all, [key, n]) => ({ ...all, [kindOf(key)]: (all[kindOf(key)] ?? 0) + n }), {});
    for (const kind of HOUSE_CARD_KINDS) expect(byKind[kind]).toBeGreaterThan(850);
    for (const key of ['founding', ...Object.keys(HOUSE_CARDS).filter((k) => k !== 'business')]) expect(counts[key]).toBeGreaterThan(0);
    // Business's card only once the founding places are gone
    expect(counts.business).toBeUndefined();
  });

  it('gives Business’s card in the founding one’s place once the places are gone, or the offer is off', () => {
    const plans = (founding) =>
      new Set(Array.from({ length: 400 }, (_, i) => houseCardFor({ ...OWNER, founding, seed: `g${i}` })).filter((key) => key === 'founding' || key === 'business'));
    expect(plans({ ...FOUNDING, left: 0 })).toEqual(new Set(['business']));
    expect(plans(null)).toEqual(new Set(['business']));
    expect(plans(FOUNDING)).toEqual(new Set(['founding']));
  });

  it('never offers to try a part already opened in this browser, and leaves that kind out once all are', () => {
    const some = new Set(['passport', 'scrapbook']);
    const seen = new Set(Array.from({ length: 2000 }, (_, i) => houseCardFor({ ...OWNER, tried: some, seed: `g${i}` })));
    expect(seen.has('passport')).toBe(false);
    expect(seen.has('scrapbook')).toBe(false);
    expect(seen.has('bucketList')).toBe(true);
    const all = new Set(TRIED_PARTS);
    const left = Array.from({ length: 400 }, (_, i) => houseCardFor({ ...OWNER, tried: all, seed: `g${i}` }));
    expect(left.some((key) => HOUSE_CARDS[key]?.kind === 'try')).toBe(false);
    expect(left.every(Boolean)).toBe(true);
  });
});

describe('houseCardsByKind', () => {
  it('lists every card under its kind, the try cards being the parts triedParts.js knows', () => {
    expect(houseCardsByKind({ founding: FOUNDING })).toEqual({
      plan: ['founding'],
      shop: ['shop', 'gift'],
      play: ['dailyGame', 'compare', 'challenges'],
      try: ['passport', 'bucketList', 'scrapbook', 'trips', 'import'],
    });
    expect(houseCardsByKind({ founding: FOUNDING }).try).toEqual([...TRIED_PARTS]);
  });
});

describe('houseCardWords and houseCardHref', () => {
  it('names each card as ours, from the plans’ own numbers', () => {
    expect(houseCardWords('business')).toEqual({
      stamp: 'Business',
      title: '200 photos a country',
      line: 'Not 30, your originals kept, no ads for you',
      label: 'From My Planet View: 200 photos a country. Not 30, your originals kept, no ads for you. See the plans',
    });
    expect(houseCardWords('shop').label).toBe('From My Planet View: Your photos, printed. Posters, canvases, mugs and postcards. Open the shop');
    for (const key of Object.keys(HOUSE_CARDS)) expect(houseCardWords(key).label).toMatch(/^From My Planet View: /);
  });

  it('opens the map’s own page for a part of it, else the page for the signed-in member’s map', () => {
    expect(houseCardHref('founding', 'm1')).toBe('/pricing');
    expect(houseCardHref('business', 'm1')).toBe('/pricing');
    expect(houseCardHref('shop', 'm1')).toBe('/shop');
    expect(houseCardHref('gift')).toBe('/gifts');
    expect(houseCardHref('dailyGame')).toBe('/daily-landmark-game');
    expect(houseCardHref('compare')).toBe('/travel-showdown');
    expect(houseCardHref('challenges')).toBe('/challenges');
    expect(houseCardHref('passport', 'm1')).toBe('/maps/m1/passport');
    expect(houseCardHref('bucketList', 'm1')).toBe('/maps/m1/bucket-list');
    expect(houseCardHref('scrapbook', 'm1')).toBe('/maps/m1/scrapbook');
    expect(houseCardHref('trips', 'm1')).toBe('/maps/m1/trips');
    expect(houseCardHref('import', 'm1')).toBe('/import?map=m1');
    expect(houseCardHref('passport')).toBe('/passport');
    expect(houseCardHref('import')).toBe('/import');
  });
});

describe('houseCardDay', () => {
  it('is the device’s own day', () => {
    expect(houseCardDay(new Date(2026, 0, 5, 23, 59))).toBe('2026-01-05');
    expect(houseCardDay(new Date(2026, 11, 26, 0, 1))).toBe('2026-12-26');
  });
});

describe('foundingCardWords', () => {
  it('names Business’s founding price in the currency shown, and the places left', () => {
    expect(foundingCardWords(FOUNDING, 'USD')).toEqual({
      title: 'Founding members’ price',
      price: 'Business $5.99 a month',
      left: '112 of 250 places left',
      label: 'From My Planet View: the founding members’ price, Business for $5.99 a month, 112 of 250 places left. See the plans',
    });
    // Another currency than the offer's: from the price table
    expect(foundingCardWords(FOUNDING, 'GBP').price).toBe('Business £4.49 a month');
  });
});

describe('loadFoundingOffer', () => {
  it('asks once a visit, and again after a failure', async () => {
    getFoundingOffer.mockRejectedValueOnce(new Error('offline'));
    expect(await loadFoundingOffer()).toBeNull();
    getFoundingOffer.mockResolvedValue({ founding: FOUNDING });
    expect(await loadFoundingOffer()).toEqual(FOUNDING);
    expect(await loadFoundingOffer()).toEqual(FOUNDING);
    expect(getFoundingOffer).toHaveBeenCalledTimes(2);
  });
});

describe('the cards’ pictures', () => {
  it('are stand-ins until the site’s own pictures are taken (docs/design/SITE-PICTURES.md)', () => {
    expect(FOUNDING_CARD_PICTURE.temporary).toBe(true);
    expect(FOUNDING_CARD_PICTURE.webp).toMatch(/founding-temp-480\.webp/);
    expect(FOUNDING_CARD_PICTURE.avif).toMatch(/founding-temp-480\.avif/);
    for (const [key, card] of Object.entries(HOUSE_CARDS)) {
      expect(card.picture.temporary).toBe(true);
      expect(card.picture.webp).toMatch(new RegExp(`${key}-temp-480\\.webp`));
      expect(card.picture.avif).toMatch(new RegExp(`${key}-temp-480\\.avif`));
    }
  });
});
