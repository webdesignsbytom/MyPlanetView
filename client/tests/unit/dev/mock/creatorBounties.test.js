// The mock keeps creator payouts as the server does (server/src/utils/creatorBounties.js):
// the same amounts, statuses, totals and "Mark paid" rules, over the seed's bounties.
import { beforeEach, describe, expect, it } from 'vitest';
import {
  BOUNTY_CENTS,
  BOUNTY_CURRENCY,
  BOUNTY_MESSAGES,
  BOUNTY_REFUND_DAYS,
  BOUNTY_STATUSES,
  MARK_PAID_MAX,
  MONTHLY_PAYMENTS_NEEDED,
  PAID_NOTE_MAX,
  YEARLY_PAYMENTS_NEEDED,
  bountyStatus,
  bountyTotals,
  creatorPayouts,
  decideHeldBounty,
  markBountiesPaid,
  parseMarkPaid,
} from '@/dev/mock/creatorBounties';
import * as server from '../../../../../server/src/utils/creatorBounties.js';
import { EVENT_MESSAGES } from '../../../../../server/src/utils/responses/responses.js';
import { db, freshStore } from './mockApi';

beforeEach(() => freshStore());

const NOW = new Date('2026-12-09T12:00:00Z');
const day = (offset) => new Date(NOW.getTime() + offset * 86400000);
const BOUNTIES = [
  { plan: 'REGULAR', amountCents: null },
  { plan: 'REGULAR', earnedAt: day(-3), payableAt: day(11), amountCents: 500 },
  { plan: 'PREMIUM', earnedAt: day(-20), payableAt: day(-6), amountCents: 1000 },
  { plan: 'REGULAR', earnedAt: day(-15), payableAt: day(0), amountCents: 500 },
  { plan: 'REGULAR', earnedAt: day(-8), payableAt: day(6), amountCents: 500, heldAt: day(-8) },
  { plan: 'REGULAR', earnedAt: day(-45), payableAt: day(-31), amountCents: 500, paidAt: day(-25) },
  { plan: 'PREMIUM', earnedAt: day(-10), payableAt: day(4), amountCents: 1000, cancelledAt: day(-7) },
];

describe('the rules', () => {
  it('are the server’s amounts and numbers', () => {
    expect(BOUNTY_CENTS).toEqual(server.BOUNTY_CENTS);
    expect([BOUNTY_CURRENCY, MONTHLY_PAYMENTS_NEEDED, YEARLY_PAYMENTS_NEEDED, BOUNTY_REFUND_DAYS, PAID_NOTE_MAX, MARK_PAID_MAX]).toEqual([
      server.BOUNTY_CURRENCY,
      server.MONTHLY_PAYMENTS_NEEDED,
      server.YEARLY_PAYMENTS_NEEDED,
      server.BOUNTY_REFUND_DAYS,
      server.PAID_NOTE_MAX,
      server.MARK_PAID_MAX,
    ]);
    expect(BOUNTY_STATUSES).toEqual([...server.BOUNTY_STATUSES]);
    for (const [key, message] of Object.entries(BOUNTY_MESSAGES)) expect(EVENT_MESSAGES[key]).toBe(message);
  });

  it('say where each bounty stands, and the totals, as the server does', () => {
    expect(BOUNTIES.map((b) => bountyStatus(b, NOW))).toEqual(BOUNTIES.map((b) => server.bountyStatus(b, NOW)));
    expect(BOUNTIES.map((b) => bountyStatus(b, NOW))).toEqual(['EARNING', 'WAITING', 'PAYABLE', 'PAYABLE', 'HELD', 'PAID', 'CANCELLED']);
    expect(bountyTotals(BOUNTIES, NOW)).toEqual(server.bountyTotals(BOUNTIES, NOW));
  });

  it('take "Mark paid" as the server does', () => {
    const isId = (id) => /^b\d$/.test(id);
    for (const body of [
      { bountyIds: ['b1', 'b2', 'b1'], note: ' PayPal <b>7XK2</b> ' },
      { bountyIds: [], note: 'x' },
      { bountyIds: ['nope'], note: 'x' },
      { bountyIds: ['b1'], note: '  ' },
      { bountyIds: ['b1'], note: 'n'.repeat(300) },
      null,
    ]) {
      expect(parseMarkPaid(body, isId)).toEqual(server.parseMarkPaid(body, isId));
    }
    expect(parseMarkPaid({ bountyIds: ['b1', 'b2', 'b1'], note: 'PayPal 7XK2' }, isId)).toEqual({ ok: true, data: { bountyIds: ['b1', 'b2'], note: 'PayPal 7XK2' } });
  });
});

describe('the seed’s payouts', () => {
  it('has SAMTRAVELS with Sam’s account, $15 payable, $5 paid and one of each other kind', () => {
    const { creators, rules } = creatorPayouts();
    expect(rules).toEqual({ cents: BOUNTY_CENTS, currency: 'usd', monthlyPayments: 2, yearlyPayments: 1, refundDays: 14 });
    expect(creators.map((c) => c.code)).toEqual(['SAMTRAVELS', 'TRAVELTALK']);
    const [sam, talk] = creators;
    expect(sam).toMatchObject({ creator: { name: 'Sam Rivers', email: 'sam@example.test' }, payableCents: 1500, paidCents: 500 });
    expect(sam.counts).toEqual({ EARNING: 1, WAITING: 1, PAYABLE: 2, HELD: 1, PAID: 1, CANCELLED: 1 });
    expect(sam.bounties.find((b) => b.follower === 'Ben Silva')).toMatchObject({ status: 'HELD', holdReason: 'SAME_CARD' });
    expect(JSON.stringify(sam)).not.toContain('fp_mock');
    expect(talk).toMatchObject({ creator: null, bounties: [], payableCents: 0 });
  });

  it('marks payable ones paid, all or none', () => {
    const payable = creatorPayouts().creators[0].bounties.filter((b) => b.status === 'PAYABLE').map((b) => b.id);
    const held = db().creatorBounties.find((b) => b.followerName === 'Ben Silva').id;
    expect(markBountiesPaid({ bountyIds: [...payable, held], note: 'Wise 1', paidById: 'mock-admin' })).toEqual({ ok: false });
    expect(markBountiesPaid({ bountyIds: payable, note: 'Wise 1', paidById: 'mock-admin' })).toEqual({ ok: true, count: 2, cents: 1500 });
    const sam = creatorPayouts().creators[0];
    expect(sam).toMatchObject({ payableCents: 0, paidCents: 2000 });
    expect(sam.bounties.filter((b) => b.paidNote === 'Wise 1')).toHaveLength(2);
  });

  it('pays or cancels a held one, once', () => {
    const held = db().creatorBounties.find((b) => b.followerName === 'Ben Silva');
    expect(decideHeldBounty(held.id, { pay: true })).toBe(held);
    expect(held).toMatchObject({ heldAt: null, holdReason: 'SAME_CARD' });
    expect(bountyStatus(held)).toBe('WAITING');
    expect(decideHeldBounty(held.id, { pay: false })).toEqual({ notHeld: true });
    expect(decideHeldBounty('bounty-nope', { pay: true })).toBeNull();
    held.heldAt = new Date().toISOString();
    decideHeldBounty(held.id, { pay: false });
    expect(held).toMatchObject({ cancelReason: 'ADMIN' });
    expect(bountyStatus(held)).toBe('CANCELLED');
  });
});
