import { describe, expect, it } from 'vitest';
import { OFFER_STATE_WORDS, TRIP_OFFER_STATES, offerKeyBody, offerState } from '@/utils/trips/tripOffers';

const NOW = new Date('2026-12-25T12:00:00Z');

describe('offerState (the server’s copy)', () => {
  it('is waiting, accepted, or not accepted (declined and run out alike)', () => {
    expect(offerState({ status: 'PENDING', expiresAt: '2026-12-30T00:00:00Z' }, NOW)).toBe(TRIP_OFFER_STATES.waiting);
    expect(offerState({ status: 'ACCEPTED', expiresAt: '2026-12-01T00:00:00Z' }, NOW)).toBe(TRIP_OFFER_STATES.accepted);
    expect(offerState({ status: 'DECLINED', expiresAt: '2026-12-30T00:00:00Z' }, NOW)).toBe(TRIP_OFFER_STATES.notAccepted);
    expect(offerState({ status: 'PENDING', expiresAt: '2026-12-01T00:00:00Z' }, NOW)).toBe(TRIP_OFFER_STATES.notAccepted);
  });

  it('has words for each', () => {
    expect(Object.values(TRIP_OFFER_STATES).map((s) => OFFER_STATE_WORDS[s])).toEqual(['Waiting', 'Saved to their map', 'Not accepted']);
  });
});

describe('offerKeyBody', () => {
  it('names an offer by its id when the address holds one, else by its token', () => {
    expect(offerKeyBody('0b6c1d6e-1f7a-4a53-9a5e-2f8d6f1c9a10')).toEqual({ id: '0b6c1d6e-1f7a-4a53-9a5e-2f8d6f1c9a10' });
    expect(offerKeyBody('abcDEF123_-xyzabcDEF123')).toEqual({ token: 'abcDEF123_-xyzabcDEF123' });
  });
});
