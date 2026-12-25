// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  bountyPlanWords,
  bountyStatusWords,
  creatorAccountWords,
  dueCsv,
  dueCsvName,
  money,
  payableBounties,
  payoutRuleWords,
} from '@/utils/admin/creatorPayouts';

const RULES = { cents: { REGULAR: 500, PREMIUM: 1000 }, currency: 'usd', monthlyPayments: 2, yearlyPayments: 1, refundDays: 14 };
const bounty = (status, fields = {}) => ({ id: `b-${status}`, status, plan: 'REGULAR', amountCents: 500, currency: 'usd', monthlyPayments: 2, yearlyPayments: 0, ...fields });

describe('creator payouts’ words', () => {
  it('says amounts in dollars, cents only when there are some', () => {
    expect(money(500)).toBe('$5.00');
    expect(money(1250)).toBe('$12.50');
    expect(money(123400)).toBe('$1,234.00');
    expect(money(0)).toBe('$0.00');
  });

  it('states the rule from the server’s numbers', () => {
    expect(payoutRuleWords(RULES)).toBe(
      'A creator earns $5.00 for each follower who pays for Business and $10.00 for First Class, once the follower has made 2 monthly payments or 1 yearly one. It’s payable 14 days after that payment, unless the payment is refunded first. One per follower, ever.',
    );
  });

  it('says where each bounty stands', () => {
    expect(bountyStatusWords(bounty('EARNING', { monthlyPayments: 1 }), RULES)).toBe('1 of 2 monthly payments so far');
    expect(bountyStatusWords(bounty('WAITING', { earnedAt: '2026-12-01T10:00:00Z', payableAt: '2026-12-15T10:00:00Z' }), RULES)).toBe(
      'Earned 1 Dec 2026, payable from 15 Dec 2026',
    );
    expect(bountyStatusWords(bounty('PAYABLE', { payableAt: '2026-12-02T10:00:00Z' }), RULES)).toBe('Payable since 2 Dec 2026');
    expect(bountyStatusWords(bounty('HELD'), RULES)).toBe('Held: paid with the same card as another follower');
    expect(bountyStatusWords(bounty('PAID', { paidAt: '2026-12-03T10:00:00Z', paidNote: 'PayPal 7XK2' }), RULES)).toBe('Paid 3 Dec 2026: PayPal 7XK2');
    expect(bountyStatusWords(bounty('CANCELLED', { cancelledAt: '2026-12-04T10:00:00Z', cancelReason: 'REFUNDED' }), RULES)).toBe(
      'Cancelled 4 Dec 2026: a payment was refunded',
    );
    expect(bountyStatusWords(bounty('CANCELLED', { cancelledAt: '2026-12-04T10:00:00Z', cancelReason: 'ADMIN' }), RULES)).toBe('Cancelled 4 Dec 2026 by an admin');
    expect(bountyPlanWords(bounty('PAID', { plan: 'PREMIUM', amountCents: 1000 }))).toBe('First Class, $10.00');
  });

  it('names the creator’s account, or says none is linked', () => {
    expect(creatorAccountWords({ creator: { name: 'Sam Rivers', email: 'sam@example.test' } })).toBe('Sam Rivers (sam@example.test)');
    expect(creatorAccountWords({ creator: null })).toBe('No account linked');
  });
});

describe('the file of what’s due', () => {
  const creators = [
    {
      code: 'SAMTRAVELS',
      label: 'Sam’s Travels, "spring"',
      creator: { name: '=HYPERLINK("x")', email: 'sam@example.test' },
      bounties: [bounty('PAYABLE'), bounty('PAYABLE', { id: 'b2', amountCents: 1000 }), bounty('WAITING'), bounty('PAID')],
    },
    { code: 'TRAVELTALK', label: 'Podcast', creator: null, bounties: [bounty('WAITING')] },
  ];

  it('has one row per creator with something payable, the amount in dollars', () => {
    expect(payableBounties(creators[0]).map((b) => b.id)).toEqual(['b-PAYABLE', 'b2']);
    expect(dueCsv(creators)).toBe(
      'Code,Label,Creator,Email,Followers,Amount,Currency\r\nSAMTRAVELS,"Sam’s Travels, ""spring""","\'=HYPERLINK(""x"")",sam@example.test,2,15.00,USD\r\n',
    );
    expect(dueCsv([creators[1]])).toBe('Code,Label,Creator,Email,Followers,Amount,Currency\r\n');
  });

  it('is named for the day', () => {
    expect(dueCsvName(new Date('2026-12-09T22:00:00Z'))).toBe('creator-payouts-due-2026-12-09.csv');
  });
});
