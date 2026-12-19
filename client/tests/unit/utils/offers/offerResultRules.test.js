// The results rules copied for mock mode and the admin's page (utils/offers/offerResultRules.js)
// give the server's answers (server/src/utils/offerResults.js): the same inputs, the same outputs
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/offers/offerResultRules';
import * as server from '../../../../../server/src/utils/offerResults.js';

const ID = '0ffe0000-0000-4000-8000-000000000001';
const OTHER = '0ffe0000-0000-4000-8000-000000000002';
const NOW = new Date('2026-12-19T15:00:00Z');

describe('the copied offer results rules', () => {
  it('have the server’s limits', () => {
    for (const name of ['OFFER_SEEN_MAX_ITEMS', 'OFFER_SEEN_MAX_COUNT', 'RESULTS_DEFAULT_DAYS', 'RESULTS_MAX_DAYS']) {
      expect(client[name]).toBe(server[name]);
    }
  });

  it('read a report of cards seen as the server does', () => {
    const bodies = [
      { seen: [{ offerId: ID, placement: 'GALLERY' }, { offerId: ID, placement: 'GALLERY', count: 25 }, { offerId: OTHER, placement: 'PRINT', count: 2 }] },
      { seen: [] },
      { seen: Array.from({ length: 51 }, () => ({ offerId: ID, placement: 'GALLERY' })) },
      { seen: [{ offerId: 'nope', placement: 'GALLERY' }] },
      { seen: [{ offerId: ID, placement: 'BANNER' }] },
      { seen: [{ offerId: ID, placement: 'GALLERY', count: 1.5 }] },
      { seen: [{ offerId: ID, placement: 'GALLERY', count: 0 }] },
      {},
      null,
    ];
    for (const body of bodies) expect(client.parseSeenOffers(body)).toEqual(server.parseSeenOffers(body));
  });

  it('read a span of days as the server does', () => {
    const queries = [
      {},
      { from: '2026-12-01', to: '2026-12-10' },
      { to: '2026-12-20' },
      { from: '2026-12-11', to: '2026-12-10' },
      { from: '2025-11-15' },
      { from: '2025-11-14' },
      { from: '2026-02-30', to: '2026-03-02' },
      { from: '2026-13-01' },
      { to: 'soon' },
    ];
    for (const query of queries) expect(client.parseResultsRange(query, NOW)).toEqual(server.parseResultsRange(query, NOW));
  });

  it('build the results as the server does', () => {
    const offers = [
      { id: ID, key: 'a', title: 'Alpha', placements: ['GALLERY'] },
      { id: OTHER, key: 'b', title: 'Beta', placements: ['PRINT'] },
    ];
    const views = [
      { offerId: ID, day: '2026-12-18', placement: 'GALLERY', count: 9 },
      { offerId: OTHER, day: '2026-12-19', placement: 'PRINT', count: 3 },
      { offerId: ID, day: '2026-11-01', placement: 'GALLERY', count: 100 },
    ];
    const clicks = [{ offerId: OTHER, day: '2026-12-19', placement: 'PRINT', count: 1 }];
    const input = { offers, views, clicks, from: '2026-12-13', to: '2026-12-19' };
    expect(client.buildOfferResults(input)).toEqual(server.buildOfferResults(input));
    expect(client.daysFrom('2026-12-30', '2027-01-02')).toEqual(server.daysFrom('2026-12-30', '2027-01-02'));
  });
});
