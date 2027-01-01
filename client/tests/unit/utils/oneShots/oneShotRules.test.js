// @vitest-environment node
// Life's One Shots' rules: the client's copy (the page's counting) answers as the server's.
import { describe, expect, it } from 'vitest';
import * as client from '@/utils/oneShots/oneShotRules';
import * as server from '../../../../../server/src/utils/oneShots.js';
import { airportByCode } from '../../../../../server/src/utils/flights.js';
import { AIRPORT_DATA } from '@/utils/flights/airportData';
import { airportFrom } from '@/utils/flights/airports';

describe('the limits', () => {
  it('keep the server’s photos per One Shot', () => {
    expect(client.ONE_SHOT_PHOTOS_MAX).toBe(server.ONE_SHOT_PHOTOS_MAX);
  });
});

describe('the lines a flight crossed', () => {
  const client2 = (code) => airportFrom(AIRPORT_DATA, code);
  it('are the server’s, flight for flight', () => {
    for (const [from, to] of [['LHR', 'JNB'], ['NRT', 'HNL'], ['LAX', 'SYD'], ['OSL', 'TOS'], ['LHR', 'CDG']]) {
      expect([...client.flightCrossings(client2(from), client2(to))].sort(), `${from}-${to}`).toEqual([...server.flightCrossings(airportByCode(from), airportByCode(to))].sort());
    }
  });
});
