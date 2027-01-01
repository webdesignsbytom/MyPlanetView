// Sending a trip to someone who was there: the pure rules (src/utils/tripOffers.js)
import { describe, expect, it } from 'vitest';
import { TRIP_OFFER_STATES, isOfferOpen, offerState, offerTaker, parseOfferName } from '../src/utils/tripOffers.js';

const NOW = new Date('2026-12-25T12:00:00Z');
const LATER = new Date('2026-12-30T12:00:00Z');
const EARLIER = new Date('2026-12-20T12:00:00Z');

describe('offerState', () => {
  it('is waiting while pending and in date', () => {
    expect(offerState({ status: 'PENDING', expiresAt: LATER }, NOW)).toBe(TRIP_OFFER_STATES.waiting);
    expect(isOfferOpen({ status: 'PENDING', expiresAt: LATER }, NOW)).toBe(true);
  });

  it('is accepted once taken, even after the link would have run out', () => {
    expect(offerState({ status: 'ACCEPTED', expiresAt: EARLIER }, NOW)).toBe(TRIP_OFFER_STATES.accepted);
    expect(isOfferOpen({ status: 'ACCEPTED', expiresAt: LATER }, NOW)).toBe(false);
  });

  it('never tells declining from running out: both are "not accepted"', () => {
    expect(offerState({ status: 'DECLINED', expiresAt: LATER }, NOW)).toBe(TRIP_OFFER_STATES.notAccepted);
    expect(offerState({ status: 'PENDING', expiresAt: EARLIER }, NOW)).toBe(TRIP_OFFER_STATES.notAccepted);
    expect(offerState({ status: 'PENDING', expiresAt: NOW }, NOW)).toBe(TRIP_OFFER_STATES.notAccepted);
    expect(isOfferOpen({ status: 'PENDING', expiresAt: EARLIER }, NOW)).toBe(false);
  });
});

describe('parseOfferName', () => {
  it('takes nothing or null as no name', () => {
    expect(parseOfferName(undefined)).toEqual({ ok: true, value: null });
    expect(parseOfferName(null)).toEqual({ ok: true, value: null });
    expect(parseOfferName('   ')).toEqual({ ok: true, value: null });
  });

  it('cleans a name to one short line', () => {
    expect(parseOfferName('  Jo \n Bloggs ')).toEqual({ ok: true, value: 'Jo Bloggs' });
    expect(parseOfferName('x'.repeat(100)).value).toHaveLength(60);
  });

  it('refuses anything but text', () => {
    expect(parseOfferName(42)).toEqual({ ok: false });
    expect(parseOfferName(['Jo'])).toEqual({ ok: false });
  });
});

describe('offerTaker', () => {
  const offer = { email: 'jo@example.com' };

  it('lets the address it went to take it, verified, whatever its capitals', () => {
    expect(offerTaker(offer, { email: 'Jo@Example.com', emailVerified: true })).toBe('ok');
  });

  it('refuses another address, an unverified one, or nobody', () => {
    expect(offerTaker(offer, { email: 'sam@example.com', emailVerified: true })).toBe('wrongEmail');
    expect(offerTaker(offer, { email: 'jo@example.com', emailVerified: false })).toBe('wrongEmail');
    expect(offerTaker(offer, null)).toBe('wrongEmail');
  });
});
