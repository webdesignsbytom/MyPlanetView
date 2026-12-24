import { describe, expect, it } from 'vitest';
import { downgradeLimitLines, downgradeWhenText, economyAtOnce, economyFareWords, isDowngrade } from '@/utils/plans/downgrade';

const PAYING = { plan: 'PREMIUM', source: 'STRIPE', status: 'active', interval: 'YEAR', renewsAt: '2027-01-12T10:00:00.000Z', extraMapsPaid: 0 };

describe('downgrade', () => {
  it('knows a lower plan', () => {
    expect(isDowngrade('PREMIUM', 'REGULAR')).toBe(true);
    expect(isDowngrade('PREMIUM', 'FREE')).toBe(true);
    expect(isDowngrade('REGULAR', 'PREMIUM')).toBe(false);
    expect(isDowngrade('REGULAR', 'REGULAR')).toBe(false);
  });

  it('reaches Economy at once only with extra maps paid for', () => {
    expect(economyAtOnce(PAYING)).toBe(false);
    expect(economyAtOnce({ ...PAYING, extraMapsPaid: 2 })).toBe(true);
    expect(economyAtOnce(null)).toBe(false);
  });

  it('says on the Economy ticket when it starts', () => {
    expect(economyFareWords(PAYING)).toBe(', from 12 Jan 2027, when the time you’ve paid for ends.');
    expect(economyFareWords({ ...PAYING, status: 'trialing' })).toBe(', from 12 Jan 2027, when your free trial ends.');
    expect(economyFareWords({ ...PAYING, renewsAt: null })).toBe(', when the time you’ve paid for ends.');
    expect(economyFareWords({ ...PAYING, extraMapsPaid: 1 })).toBe(', from now. Your extra maps carry on.');
  });

  it('says when a move to Economy happens', () => {
    expect(downgradeWhenText(PAYING, 'FREE')).toBe(
      'Stripe’s page opens to cancel First Class. You keep it until 12 Jan 2027, the end of the time you’ve paid for, and then you’re on Economy. Nothing is deleted.',
    );
    expect(downgradeWhenText({ ...PAYING, status: 'trialing' }, 'FREE')).toBe(
      'Stripe’s page opens to cancel your free trial. You keep First Class until 12 Jan 2027, nothing is charged, and then you’re on Economy. Nothing is deleted.',
    );
    expect(downgradeWhenText({ ...PAYING, extraMapsPaid: 2 }, 'FREE')).toBe(
      'You’re on Economy from now, and Stripe takes the time left on First Class off your next payment. Your extra maps carry on. Nothing is deleted.',
    );
    expect(downgradeWhenText({ ...PAYING, status: 'trialing', extraMapsPaid: 2 }, 'FREE')).toBe(
      'Your free trial of First Class ends now, and you’re on Economy from today. Your extra maps carry on. Nothing is deleted.',
    );
  });

  it('says when a move to Business happens', () => {
    expect(downgradeWhenText(PAYING, 'REGULAR')).toBe(
      'You’re on Business from now, and Stripe takes the time left on First Class off your next payment. Nothing is deleted.',
    );
    expect(downgradeWhenText({ ...PAYING, status: 'trialing' }, 'REGULAR')).toBe(
      'Your free trial of First Class ends now, and you pay for Business from today. Nothing is deleted.',
    );
  });

  // 24 Dec 2026, the user's wish: what happens to content over the lower plan's limits
  it('lists each limit the lower plan cuts, and what happens to what’s over it', () => {
    expect(downgradeLimitLines('PREMIUM', 'REGULAR')).toEqual([
      'A country with more than 200 photos on a map keeps them all, but takes no new ones until it has fewer than 200.',
      'Your videos stay, but you can’t add new ones.',
      'A map with more than 25 saved slideshows keeps them, but can’t save new ones until it has fewer than 25.',
      'A map with more than 50 GB of photos takes no new ones.',
    ]);
    expect(downgradeLimitLines('PREMIUM', 'FREE')).toEqual([
      'A country with more than 30 photos on a map keeps them all, but takes no new ones until it has fewer than 30.',
      'Your videos stay, but you can’t add new ones.',
      'A map with more than 2 saved slideshows keeps them, but can’t save new ones until it has fewer than 2.',
      'The full-size originals you’ve uploaded stay; new photos are kept as print copies, good up to A4.',
    ]);
    expect(downgradeLimitLines('REGULAR', 'FREE')).toEqual([
      'A country with more than 30 photos on a map keeps them all, but takes no new ones until it has fewer than 30.',
      'A map with more than 2 saved slideshows keeps them, but can’t save new ones until it has fewer than 2.',
      'The full-size originals you’ve uploaded stay; new photos are kept as print copies, good up to A4.',
    ]);
    expect(downgradeLimitLines('REGULAR', 'PREMIUM')).toEqual([]);
  });
});
