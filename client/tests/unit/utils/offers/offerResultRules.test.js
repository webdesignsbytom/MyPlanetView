// The results rules copied for the admin's page (utils/offers/offerResultRules.js)
// give the server's answers (server/src/utils/offerResults.js): the same inputs, the same outputs
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/offers/offerResultRules';
import * as server from '../../../../../server/src/utils/offerResults.js';

describe('the copied offer results rules', () => {
  it('have the server’s limits', () => {
    for (const name of ['OFFER_SEEN_MAX_ITEMS', 'OFFER_SEEN_MAX_COUNT', 'RESULTS_DEFAULT_DAYS', 'RESULTS_MAX_DAYS']) {
      expect(client[name]).toBe(server[name]);
    }
  });

  it('count the days of a span as the server does', () => {
    expect(client.daysFrom('2026-12-30', '2027-01-02')).toEqual(server.daysFrom('2026-12-30', '2027-01-02'));
  });
});
