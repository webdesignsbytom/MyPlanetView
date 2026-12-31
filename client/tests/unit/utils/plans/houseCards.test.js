// Our own cards in the ad slots wherever no partner offer fills one (19 Dec 2026, the user's
// choice; a variety since 26 Dec 2026; every slot and everyone who gets slots since 29 Dec 2026,
// owners mostly the shop, the people a map is shared with prices, deals and features):
// src/utils/plans/houseCards.js
import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  FOUNDING_CARD_PICTURE,
  HOUSE_AUDIENCES,
  HOUSE_CARDS,
  HOUSE_CARD_TURNS,
  HOUSE_FILL_CARDS,
  JOIN_ACTION,
  forgetFoundingOffer,
  foundingCardWords,
  houseAudience,
  houseCardAllowed,
  houseCardDay,
  houseCardCanFill,
  houseCardFor,
  houseCardHref,
  houseCardWords,
  houseCardsByKind,
  houseTicket,
  loadFoundingOffer,
} from '@/utils/plans/houseCards';
import { TRIED_PARTS } from '@/utils/plans/triedParts';
import { SHOP_PRODUCTS } from '@/utils/shop/shopProducts';
import { getFoundingOffer } from '@/api/plansApi';

vi.mock('@/api/plansApi', () => ({ getFoundingOffer: vi.fn() }));

const FOUNDING = { places: 250, left: 112, currency: 'USD', prices: { REGULAR: { MONTH: 599, YEAR: 4499 }, PREMIUM: { MONTH: 749, YEAR: 5999 } } };
const SHOP = ['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard', 'gift'];
const PLAY = ['dailyGame', 'challenges'];

// The kind each card is dealt under for `audience`
const kindIn = (audience, key, founding = FOUNDING) =>
  Object.entries(houseCardsByKind({ audience, founding })).find(([, keys]) => keys.includes(key))?.[0];

// The cards of slots 0..n-1 of many galleries
const galleries = (audience, { n = 1, count = 2000, ...rest } = {}) =>
  Array.from({ length: count }, (_, g) => Array.from({ length: n }, (_, slot) => houseCardFor({ audience, founding: FOUNDING, seed: `map:m${g}:FR@2026-12-29`, slot, ...rest })));

beforeEach(() => {
  vi.resetAllMocks();
  forgetFoundingOffer();
});

describe('houseAudience and houseCardAllowed', () => {
  it('is the owner for the map’s owner, else a member when signed in, else a visitor', () => {
    expect(houseAudience({ isOwner: true, signedIn: true })).toBe('owner');
    expect(houseAudience({ isOwner: false, signedIn: true })).toBe('member');
    expect(houseAudience({ isOwner: false, signedIn: false })).toBe('visitor');
    expect(HOUSE_AUDIENCES).toEqual(['owner', 'member', 'visitor']);
  });

  it('fills a gallery’s and a slideshow’s slots wherever there are slots, never for someone paying (no slots)', () => {
    expect(houseCardAllowed({ every: 12, placement: 'GALLERY' })).toBe(true);
    expect(houseCardAllowed({ every: 24, placement: 'SLIDESHOW' })).toBe(true);
    expect(houseCardAllowed({ every: null, placement: 'GALLERY' })).toBe(false);
    expect(houseCardAllowed({ every: 12, placement: 'COUNTRY_PAGE' })).toBe(false);
  });
});

describe('houseCardFor', () => {
  it('gives every slot a card, the same all day for the same gallery', () => {
    for (const audience of HOUSE_AUDIENCES) {
      const cards = Array.from({ length: 8 }, (_, slot) => houseCardFor({ audience, founding: FOUNDING, seed: 'map:m1:FR@2026-12-29', slot }));
      expect(cards.every(Boolean)).toBe(true);
      cards.forEach((card, slot) => expect(houseCardFor({ audience, founding: FOUNDING, seed: 'map:m1:FR@2026-12-29', slot })).toBe(card));
    }
  });

  it('gives an owner the shop’s cards half the time, and every card in time', () => {
    const seen = galleries('owner', { n: 6 }).flat();
    const shop = seen.filter((key) => SHOP.includes(key)).length;
    expect(shop / seen.length).toBeCloseTo(0.5, 1);
    for (const key of ['founding', 'firstClass', ...SHOP, ...PLAY, ...TRIED_PARTS]) expect(seen).toContain(key);
    // Never a card made for someone else
    for (const key of ['business', 'yearly', 'trial', 'ownMap']) expect(seen).not.toContain(key);
  });

  it('takes the kinds in turn along a gallery, and no card twice before the rest of its kind', () => {
    for (const cards of galleries('owner', { n: 6, count: 300 })) {
      const kinds = cards.map((key) => kindIn('owner', key));
      expect(kinds.filter((kind) => kind === 'shop')).toHaveLength(3);
      expect(new Set(cards.filter((key) => SHOP.includes(key))).size).toBe(3);
    }
    for (const cards of galleries('visitor', { n: 3, count: 300 })) {
      expect(new Set(cards.map((key) => kindIn('visitor', key)))).toEqual(new Set(['plan', 'feature', 'deal']));
    }
  });

  it('gives a member and a visitor the plans, deals and features, a third each, never the shop', () => {
    for (const audience of ['member', 'visitor']) {
      const seen = galleries(audience, { n: 3 }).flat();
      for (const kind of HOUSE_CARD_TURNS[audience]) {
        const share = seen.filter((key) => kindIn(audience, key) === kind).length / seen.length;
        expect(share).toBeCloseTo(1 / 3, 1);
      }
      for (const key of SHOP.filter((k) => k !== 'gift')) expect(seen).not.toContain(key);
      for (const key of ['founding', 'firstClass', 'yearly', 'gift', ...PLAY]) expect(seen).toContain(key);
    }
    expect(galleries('visitor', { n: 3 }).flat()).toContain('trial');
    expect(galleries('visitor', { n: 3 }).flat()).toContain('ownMap');
    // A member has signed up already, and a trial may be gone: neither card
    expect(galleries('member', { n: 3 }).flat()).not.toContain('trial');
    expect(galleries('member', { n: 3 }).flat()).not.toContain('ownMap');
  });

  it('gives Business’s card in the founding one’s place once the places are gone, or the offer is off, and First Class’s beside it', () => {
    const plans = (founding) =>
      new Set(
        Array.from({ length: 600 }, (_, i) => houseCardFor({ audience: 'member', founding, seed: `g${i}`, slot: 0 })).filter((key) => kindIn('member', key, founding) === 'plan'),
      );
    expect(plans({ ...FOUNDING, left: 0 })).toEqual(new Set(['business', 'firstClass']));
    expect(plans(null)).toEqual(new Set(['business', 'firstClass']));
    expect(plans(FOUNDING)).toEqual(new Set(['founding', 'firstClass']));
  });

  it('never offers to try a part already opened in this browser, and leaves that kind out once all are', () => {
    const some = new Set(['passport', 'trips']);
    for (const audience of ['owner', 'member']) {
      const seen = new Set(galleries(audience, { n: 6, count: 400, tried: some }).flat());
      expect(seen.has('passport')).toBe(false);
      expect(seen.has('trips')).toBe(false);
      expect(seen.has('bucketList')).toBe(true);
    }
    const left = galleries('owner', { n: 6, count: 200, tried: new Set(TRIED_PARTS) }).flat();
    expect(left.some((key) => TRIED_PARTS.includes(key))).toBe(false);
    expect(left.every(Boolean)).toBe(true);
    // Someone signed out has no map to have opened a part on: theirs all show
    expect(new Set(galleries('visitor', { n: 3, tried: new Set(TRIED_PARTS) }).flat())).toContain('passport');
  });
});

describe('houseCardsByKind', () => {
  it('lists each audience’s cards under its kinds, the try cards being the parts triedParts.js knows', () => {
    expect(houseCardsByKind({ audience: 'owner', founding: FOUNDING })).toEqual({
      shop: SHOP,
      plan: ['founding', 'firstClass'],
      play: PLAY,
      try: ['passport', 'bucketList', 'trips'],
    });
    expect(houseCardsByKind({ audience: 'owner', founding: FOUNDING }).try).toEqual([...TRIED_PARTS]);
    expect(houseCardsByKind({ audience: 'member', founding: null })).toEqual({
      plan: ['business', 'firstClass'],
      deal: ['yearly', 'gift'],
      feature: [...PLAY, ...TRIED_PARTS],
    });
    expect(houseCardsByKind({ audience: 'visitor', founding: null })).toEqual({
      plan: ['business', 'firstClass'],
      deal: ['yearly', 'trial', 'gift'],
      feature: ['ownMap', ...PLAY, ...TRIED_PARTS],
    });
    // Every kind an audience takes turns with has cards
    for (const audience of HOUSE_AUDIENCES) {
      const byKind = houseCardsByKind({ audience, founding: null });
      expect(Object.keys(byKind).sort()).toEqual([...new Set(HOUSE_CARD_TURNS[audience])].sort());
    }
  });

  it('cuts each kind to the cards a place can show (`only`), as a box shows only those that fill it', () => {
    // The plans and deals, and the finished features: the passport, then the challenges and the
    // bucket list (31 Dec 2026, the user: "just implement these two"), then the trips and the map
    // of your own as photo spreads (the same day: "ok these look great. use these"); the daily
    // game's look isn't a finished design
    expect(HOUSE_FILL_CARDS).toEqual(['founding', 'business', 'firstClass', 'yearly', 'trial', 'gift', 'passport', 'challenges', 'bucketList', 'trips', 'ownMap']);
    expect(houseCardCanFill('gift')).toBe(true);
    expect(houseCardCanFill('passport')).toBe(true);
    expect(houseCardCanFill('challenges')).toBe(true);
    expect(houseCardCanFill('bucketList')).toBe(true);
    expect(houseCardCanFill('trips')).toBe(true);
    expect(houseCardCanFill('ownMap')).toBe(true);
    expect(houseCardCanFill('dailyGame')).toBe(false);
    expect(houseCardCanFill('shopMug')).toBe(false);
    expect(houseCardsByKind({ audience: 'owner', founding: FOUNDING, only: houseCardCanFill })).toEqual({ shop: ['gift'], plan: ['founding', 'firstClass'], play: ['challenges'], try: ['passport', 'bucketList', 'trips'] });
    expect(houseCardsByKind({ audience: 'member', founding: null, only: houseCardCanFill }).feature).toEqual(['challenges', 'passport', 'bucketList', 'trips']);
    expect(houseCardsByKind({ audience: 'visitor', founding: null, only: houseCardCanFill })).toEqual({ plan: ['business', 'firstClass'], deal: ['yearly', 'trial', 'gift'], feature: ['ownMap', 'challenges', 'passport', 'bucketList', 'trips'] });
  });

  it('has a card for each of the shop’s products', () => {
    const products = SHOP.filter((key) => key !== 'gift').map((key) => HOUSE_CARDS[key].to());
    expect(products).toEqual(SHOP_PRODUCTS.map((product) => `/shop/${product.key}`));
  });

  // 31 Dec 2026, the user's wish: the shop's adverts fit every box, as the gift's
  it('gives each shop card a ticket: its product, the looks in turn, its facts from the shop\'s own products', () => {
    const tickets = Object.fromEntries(['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard'].map((key) => [key, houseTicket(key)]));
    for (const [key, ticket] of Object.entries(tickets)) {
      expect(ticket.art).toEqual({ product: HOUSE_CARDS[key].product });
      expect(ticket.stats).toHaveLength(3);
      // Its points the card's own (HouseCardTile hands them over), its price the catalogue's
      expect(ticket.points).toBeUndefined();
      expect(ticket.amount).toBeUndefined();
    }
    // Along the shop's cards, the gift last: cream, admit one, navy, and again
    expect([...Object.values(tickets), houseTicket('gift')].map((ticket) => ticket.theme)).toEqual(['cream', 'admit', 'navy', 'cream', 'admit', 'navy']);
    expect(Object.values(tickets).map((ticket) => ticket.corner)).toEqual(['Posters', 'Framed prints', 'Canvases', 'Mugs', 'Postcards']);
    const said = (key) => tickets[key].stats.map((stat) => `${stat.value} ${stat.label}`);
    expect(said('shopPoster')).toEqual(['6 Sizes', '100 cm Biggest', 'Matte Paper']);
    expect(said('shopFramed')).toEqual(['3 Frames', '5 Sizes', '84 cm Biggest']);
    expect(said('shopCanvas')).toEqual(['7 Sizes', '36 in Biggest', 'Ready To hang']);
    expect(said('shopMug')).toEqual(['2 Sizes', '15 oz Biggest', '2 Layouts']);
    expect(said('shopPostcard')).toEqual(['4″ × 6″ Card', '2 Sides', 'Thick Card stock']);
    // As the cards' points say
    expect(HOUSE_CARDS.shopPoster.points).toContain('Six sizes, from 21 × 30 cm up to 70 × 100 cm');
    expect(HOUSE_CARDS.shopCanvas.points).toContain('Seven sizes, from 8 × 10 up to 24 × 36 inches');
    expect(HOUSE_CARDS.shopFramed.points).toContain('Black, white or oak frames, in five sizes');
  });
});

describe('houseCardFor with `only`', () => {
  it('deals only the cards a box can show, skipping the kinds left with none', () => {
    for (const audience of HOUSE_AUDIENCES) {
      for (const cards of galleries(audience, { n: 6, count: 200, only: houseCardCanFill })) {
        for (const card of cards) expect(HOUSE_FILL_CARDS).toContain(card);
      }
    }
    // An owner's shop kind is the gift alone, their play kind the challenges, their try kind the
    // passport, the bucket list and the trips (the map of your own is for people viewing a shared map)
    const owner = galleries('owner', { n: 6, count: 200, only: houseCardCanFill }).flat();
    expect(new Set(owner)).toEqual(new Set(['gift', 'founding', 'firstClass', 'passport', 'challenges', 'bucketList', 'trips']));
  });
});

describe('houseCardWords and houseCardHref', () => {
  it('names each card as ours, from the plans’ own numbers', () => {
    expect(houseCardWords('business')).toEqual({
      stamp: 'Business',
      hook: 'More room for every trip',
      info: 'Business keeps up to 200 photos of every country on your map, with your full-size originals.',
      points: [
        '200 photos of each country, instead of 30',
        'Your full-size originals, untouched, for posters and canvases',
        'No ad cards for you, on any map',
        'Postcards of landmarks, and of your own photos',
      ],
      cta: 'Upgrade now',
      label:
        'From My Planet View: More room for every trip. Business keeps up to 200 photos of every country on your map, with your full-size originals. 200 photos of each country, instead of 30. Your full-size originals, untouched, for posters and canvases. No ad cards for you, on any map. Postcards of landmarks, and of your own photos. Upgrade now',
    });
    expect(houseCardWords('firstClass')).toMatchObject({ stamp: 'First Class', hook: 'Add the videos of your trips', info: '1,000 photos and 20 videos a country, and no ads on your maps for anyone.' });
    expect(houseCardWords('trial')).toMatchObject({ stamp: 'Deal', hook: '30 days free', cta: 'Sign up free' });
    expect(houseCardWords('shopMug').label).toMatch(/^From My Planet View: Your travels with every cup of tea\. .* Shop mugs$/);
    for (const audience of HOUSE_AUDIENCES) {
      for (const key of Object.keys(HOUSE_CARDS)) expect(houseCardWords(key, { audience }).label).toMatch(/^From My Planet View: /);
    }
  });

  it('ends each sentence of a name once: no full stop after a question', () => {
    expect(houseCardWords('dailyGame').label).toMatch(/^From My Planet View: Can you guess today’s landmark\? A new landmark every day\./);
    for (const key of Object.keys(HOUSE_CARDS)) expect(houseCardWords(key).label).not.toMatch(/[?!.]\./);
  });

  it('works out the months free from the prices in the currency shown', () => {
    for (const currency of ['GBP', 'USD', 'EUR', 'CAD', 'AUD']) {
      expect(houseCardWords('yearly', { currency })).toMatchObject({ stamp: 'Deal', hook: 'About four months free' });
    }
    expect(houseCardWords('yearly', { currency: 'USD' }).info).toBe('Pay yearly and Business is $59.99 a year, not $95.88. First Class saves the same way.');
  });

  it('asks someone signed out to make a free map for anything needing an account', () => {
    const passport = 'From My Planet View: A passport stamp for every country. Your map fills a passport with a stamp for each place you’ve been.';
    expect(houseCardWords('passport', { audience: 'visitor' }).label).toBe(`${passport} ${JOIN_ACTION}`);
    expect(houseCardWords('passport', { audience: 'member' }).label).toBe(`${passport} Open your passport`);
    expect(houseCardWords('dailyGame', { audience: 'visitor' }).label).toMatch(/Play now$/);
    expect(houseCardWords('ownMap', { audience: 'visitor' }).label).toBe(
      `From My Planet View: Make a map like this of your own. Mark the countries you’ve been to and keep your travel photos on them. Free, with nothing to install. ${JOIN_ACTION}`,
    );
  });

  it('opens the owner’s map’s own page for a part of it, a member’s own map’s page, or the sign-up page for a visitor', () => {
    const owner = (key) => houseCardHref(key, { mapId: 'm1', audience: 'owner' });
    expect(owner('founding')).toBe('/pricing');
    expect(owner('firstClass')).toBe('/pricing');
    expect(owner('shopPoster')).toBe('/shop/poster');
    expect(owner('shopFramed')).toBe('/shop/framed-poster');
    expect(owner('shopCanvas')).toBe('/shop/canvas');
    expect(owner('shopMug')).toBe('/shop/mug');
    expect(owner('shopPostcard')).toBe('/shop/postcard');
    expect(owner('gift')).toBe('/gifts');
    expect(owner('dailyGame')).toBe('/daily-landmark-game');
    expect(owner('challenges')).toBe('/challenges');
    expect(owner('passport')).toBe('/maps/m1/passport');
    expect(owner('bucketList')).toBe('/maps/m1/bucket-list');
    expect(owner('trips')).toBe('/maps/m1/trips');
    // Someone else's map: their own pages, never the map they're looking at
    expect(houseCardHref('passport', { mapId: 'm1', audience: 'member' })).toBe('/passport');
    expect(houseCardHref('trips', { mapId: 'm1', audience: 'member' })).toBe('/trips');
    expect(houseCardHref('yearly', { audience: 'member' })).toBe('/pricing');
    // Signed out
    const visitor = (key) => houseCardHref(key, { mapId: 'm1', audience: 'visitor' });
    for (const key of ['ownMap', 'challenges', ...TRIED_PARTS]) expect(visitor(key)).toBe('/sign-up');
    // No advert for the scrapbook, the Polarsteps import or Vs mode (31 Dec 2026, the user: "dont need a advert for" them)
    for (const key of ['scrapbook', 'import', 'compare']) expect(HOUSE_CARDS[key]).toBeUndefined();
    expect(visitor('dailyGame')).toBe('/daily-landmark-game');
    expect(visitor('trial')).toBe('/sign-up');
    expect(visitor('gift')).toBe('/gifts');
    // A plan: signing up with it chosen
    expect(visitor('founding')).toBe('/sign-up?plan=business');
    expect(visitor('firstClass')).toBe('/sign-up?plan=first-class');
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
      stamp: 'Founding',
      hook: 'Founding members’ price',
      info: 'Business for $5.99 a month, yours for as long as you keep paying. 112 of 250 places left.',
      cta: 'Upgrade now',
      label: 'From My Planet View: Founding members’ price. Business for $5.99 a month, yours for as long as you keep paying. 112 of 250 places left. Upgrade now',
    });
    // Another currency than the offer's: from the price table
    expect(foundingCardWords(FOUNDING, 'GBP').info).toMatch(/^Business for £4\.49 a month,/);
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
  it('are each card’s own, named after it (docs/design/SITE-PICTURES.md)', () => {
    expect(FOUNDING_CARD_PICTURE.webp).toMatch(/founding-480.webp/);
    expect(FOUNDING_CARD_PICTURE.avif).toMatch(/founding-480.avif/);
    for (const [key, card] of Object.entries(HOUSE_CARDS)) {
      expect(card.picture.temporary).toBeUndefined();
      expect(card.picture.webp).toMatch(new RegExp(`/${key}-480\\.webp`));
      expect(card.picture.avif).toMatch(new RegExp(`/${key}-480\\.avif`));
    }
  });
});

describe('the photo spread versions (31 Dec 2026, the user: "try some new versions")', () => {
  it("gives the map advert the home page's tickets but its free one, and the trip advert its stops", () => {
    expect(HOUSE_CARDS.ownMap.spread.scene).toBe('ownMap');
    expect(HOUSE_CARDS.ownMap.spread.tickets.length).toBeGreaterThan(0);
    for (const ticket of HOUSE_CARDS.ownMap.spread.tickets) {
      expect(Object.keys(ticket).sort()).toEqual(['line', 'small', 'stub']);
      expect(ticket.stub).not.toMatch(/free/i);
    }
    const { spread, tripPlan } = HOUSE_CARDS.trips;
    expect(spread.scene).toBe('trip');
    expect(spread.stops).toBe(tripPlan.stops);
    expect(spread.tickets).toEqual(tripPlan.stops.map(({ place, days }, i) => ({ stub: String(i + 1), line: place, small: days })));
    expect(Object.isFrozen(spread)).toBe(true);
    // Both live (the same day, the user: "ok these look great. use these")
    expect(HOUSE_FILL_CARDS).toContain('ownMap');
    expect(HOUSE_FILL_CARDS).toContain('trips');
  });
});
