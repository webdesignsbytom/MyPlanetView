// @vitest-environment node
// The founding members' price (src/utils/plans/foundingPlaces.js; docs/API.md "Founding members'
// price"): the rules are the server's (server/src/utils/foundingPlaces.js), compared here; the
// words are the site's.
import { describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/foundingPlaces.js';
import * as client from '@/utils/plans/foundingPlaces';
import {
  FOUNDING_NAME,
  FOUNDING_PROMISE,
  foundingMemberText,
  foundingOffered,
  foundingPrice,
  foundingPriceWords,
  hasFoundingPrice,
  placesLeftText,
} from '@/utils/plans/foundingPlaces';
import { choicePrice, currentPrice } from '@/utils/plans/billing';

const NOW = new Date('2027-03-01T12:00:00Z');
const DAY = 24 * 60 * 60 * 1000;
const at = (days) => new Date(NOW.getTime() + days * DAY);

describe('the rules, as the server’s', () => {
  it('has the same exports, every rule but the words', () => {
    const words = ['FOUNDING_NAME', 'FOUNDING_PROMISE', 'foundingMemberText', 'foundingOffered', 'foundingPrice', 'foundingPriceWords', 'hasFoundingPrice', 'placesLeftText'];
    expect(Object.keys(client).filter((name) => !words.includes(name)).sort()).toEqual(Object.keys(server).sort());
    for (const name of ['FOUNDING_CHECKOUT_MINUTES', 'FOUNDING_HOLD_SLACK_MINUTES', 'FOUNDING_COUNT_KEPT_SECONDS', 'FOUNDING_RETRY_DAYS']) expect(client[name]).toBe(server[name]);
  });

  const places = [
    null,
    { paidAt: at(-3), holdUntil: null, subscriptionRef: 'sub_1', endedAt: null },
    { paidAt: at(-3), holdUntil: null, subscriptionRef: 'sub_1', endedAt: at(-1) },
    { paidAt: null, holdUntil: at(2), subscriptionRef: 'sub_1', endedAt: null },
    { paidAt: null, holdUntil: at(-1), subscriptionRef: null, endedAt: null },
  ];

  it('counts, ranks and gives the price as the server does', () => {
    for (const place of places) {
      expect(client.placeCounts(place, NOW)).toBe(server.placeCounts(place, NOW));
      expect(client.foundingStanding(place, NOW)).toBe(server.foundingStanding(place, NOW));
      expect(client.placeIsLive(place, NOW)).toBe(server.placeIsLive(place, NOW));
      for (const left of [0, 1, 400]) expect(client.foundingApplies(place, left, NOW)).toBe(server.foundingApplies(place, left, NOW));
    }
    for (const taken of [0, 137, 249, 250, 260]) expect(client.placesLeft(taken)).toBe(server.placesLeft(taken));
    expect(client.checkoutHoldUntil(NOW)).toEqual(server.checkoutHoldUntil(NOW));
    expect(client.checkoutExpiresAt(NOW)).toEqual(server.checkoutExpiresAt(NOW));
  });

  it('decides what a subscription’s news does to a place as the server does', () => {
    const news = [
      { founding: true, paid: false, periodEnd: at(30), ref: 'sub_1' },
      { founding: true, paid: true, ref: 'sub_1' },
      { founding: false, paid: true, ref: 'sub_1' },
      { ended: true, ref: 'sub_1' },
      { ended: true, ref: 'sub_2' },
    ];
    for (const place of places) {
      for (const facts of news) expect(client.placeChangeFor(place, facts, NOW)).toEqual(server.placeChangeFor(place, facts, NOW));
    }
  });
});

describe('the words', () => {
  const offer = { places: 250, left: 113, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };

  it('shows the offer while places are left, and not once they’re gone or it’s off', () => {
    expect(foundingOffered(offer)).toBe(true);
    expect(foundingOffered({ ...offer, left: 1 })).toBe(true);
    expect(foundingOffered({ ...offer, left: 0 })).toBe(false);
    expect(foundingOffered(null)).toBe(false);
    expect(placesLeftText(offer)).toBe('113 of 250 places left');
    expect(placesLeftText({ ...offer, left: 1 })).toBe('1 of 250 places left');
    expect(FOUNDING_NAME).toBe('Founding members’ price');
    expect(FOUNDING_PROMISE).toBe('For the first 250 members. Keep it for as long as you keep paying.');
  });

  it('gives a plan’s founding price, from the offer or the constants', () => {
    expect(foundingPrice(offer, 'REGULAR', 'MONTH')).toBe(449);
    expect(foundingPrice(null, 'PREMIUM', 'YEAR', 'GBP')).toBe(4799);
    expect(foundingPrice(null, 'PREMIUM', 'YEAR')).toBe(5999);
    // The offer’s prices only in their own currency (the public count comes in US dollars)
    expect(foundingPrice({ ...offer, currency: 'USD' }, 'REGULAR', 'MONTH', 'CAD')).toBe(749);
    expect(foundingPrice(offer, 'FREE', 'MONTH')).toBeNull();
    expect(foundingPriceWords(offer, 'REGULAR', 'MONTH', 'GBP')).toBe('£4.49 a month, usually £5.99');
    expect(foundingPriceWords(offer, 'PREMIUM', 'YEAR', 'GBP')).toBe('£47.99 a year, usually £63.99');
  });

  it('says a founding member since when, and whose price is the founding one', () => {
    expect(foundingMemberText({ standing: 'MEMBER', since: '2027-01-06T08:00:00.000Z' })).toBe('Founding member since 6 Jan 2027');
    expect(foundingMemberText({ standing: 'HELD', since: null })).toBe('Founding member');
    expect(hasFoundingPrice({ standing: 'MEMBER' })).toBe(true);
    expect(hasFoundingPrice({ standing: 'HELD' })).toBe(true);
    expect(hasFoundingPrice({ standing: 'LOST' })).toBe(false);
    expect(hasFoundingPrice(null)).toBe(false);
  });
});

describe('the prices an account sees (utils/plans/billing.js)', () => {
  const prices = { plans: { FREE: { MONTH: 0, YEAR: 0 }, REGULAR: { MONTH: 599, YEAR: 4799 }, PREMIUM: { MONTH: 799, YEAR: 6399 } } };
  const founding = (more) => ({ places: 250, left: 12, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } }, ...more });

  it('a choice is at the founding price while it applies, then the usual one', () => {
    expect(choicePrice({ prices, founding: founding({ applies: true, standing: null }) }, 'REGULAR', 'MONTH')).toBe(449);
    expect(choicePrice({ prices, founding: founding({ applies: true, standing: null }) }, 'PREMIUM', 'YEAR')).toBe(4799);
    expect(choicePrice({ prices, founding: founding({ applies: false, left: 0, standing: null }) }, 'REGULAR', 'MONTH')).toBe(599);
    expect(choicePrice({ prices, founding: null }, 'PREMIUM', 'MONTH')).toBe(799);
    expect(choicePrice({ prices, founding: founding({ applies: true }) }, 'FREE', 'MONTH')).toBe(0);
  });

  it('a member pays the founding price for their plan; anyone else, or one who lost it, the usual one', () => {
    expect(currentPrice({ prices, plan: 'REGULAR', interval: 'YEAR', founding: founding({ standing: 'MEMBER', applies: true }) })).toBe(3599);
    expect(currentPrice({ prices, plan: 'PREMIUM', interval: 'MONTH', founding: founding({ standing: 'HELD', applies: true }) })).toBe(599);
    expect(currentPrice({ prices, plan: 'REGULAR', interval: 'MONTH', founding: founding({ standing: 'LOST', applies: false }) })).toBe(599);
    expect(currentPrice({ prices, plan: 'REGULAR', interval: 'MONTH', founding: founding({ standing: null, applies: true }) })).toBe(599);
    expect(currentPrice({ prices, plan: 'FREE', interval: null, founding: founding({ standing: 'MEMBER' }) })).toBe(0);
  });
});
