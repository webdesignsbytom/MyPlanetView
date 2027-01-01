import React from 'react';
import { describe, expect, it } from 'vitest';
import { render } from '@testing-library/react';
import PlanSummary from '@/components/account/PlanSummary';

const FREE = { plan: 'FREE', source: 'NONE', status: null, interval: null, grant: null, renewsAt: null, cancelAtPeriodEnd: false };

const textOf = (billing) => {
  const { container } = render(<PlanSummary billing={{ ...FREE, ...billing }} />);
  // The class and membership are a boarding pass's fields (20 Dec 2026), the rest lines under them
  return [...container.querySelectorAll('dd, p')].map((p) => p.textContent);
};

describe('PlanSummary', () => {
  // 20 Dec 2026, the account page in the site's style: the plan's gold postmark beside its fields
  it('shows the plan as its stamp, its class and membership as a boarding pass’s fields', () => {
    const { container } = render(<PlanSummary billing={{ ...FREE, plan: 'PREMIUM', source: 'STRIPE', status: 'active', interval: 'YEAR' }} />);
    expect(container.querySelector('[data-plan-stamp]').getAttribute('data-plan-stamp')).toBe('PREMIUM');
    expect(container.querySelector('[data-account-fact="class"] dt').textContent).toBe('Travel class');
    expect(container.querySelector('[data-account-fact="class"] dd').textContent).toBe('First Class');
    expect(container.querySelector('[data-account-fact="membership"] dt').textContent).toBe('Membership');
  });

  it('shows Economy as free, with what it keeps', () => {
    expect(textOf({})).toEqual([
      'Economy',
      'Free',
      'Your plan keeps 30 photos of each country on each map and a print-quality copy of each photo (good up to A4).',
    ]);
  });

  it('shows a paid plan’s price, renewal and limits', () => {
    const lines = textOf({ plan: 'REGULAR', source: 'STRIPE', status: 'active', interval: 'MONTH', renewsAt: '2026-12-05' });
    expect(lines).toEqual([
      'Business',
      'Paid monthly, £5.99 a month',
      'Renews on 5 Dec 2026.',
      'Your plan keeps 200 photos of each country on each map, your full-size originals and up to 50 GB of photos on each map.',
    ]);
  });

  it('prices a yearly plan from the server’s prices when it sends them', () => {
    const lines = textOf({
      plan: 'PREMIUM',
      source: 'STRIPE',
      status: 'active',
      interval: 'YEAR',
      prices: { plans: { PREMIUM: { MONTH: 999, YEAR: 9500 } } },
    });
    expect(lines[1]).toBe('Paid yearly, £95.00 a year');
    expect(lines.at(-1)).toContain('1,000 photos of each country');
  });

  it('says a promo code’s free month ends with the first payment', () => {
    const lines = textOf({ plan: 'REGULAR', source: 'STRIPE', status: 'trialing', interval: 'MONTH', renewsAt: '2026-12-20' });
    expect(lines).toContain('Free until 20 Dec 2026. Your first payment, £5.99 a month, is then, unless you cancel before.');
  });

  it('says when a cancelled plan stops, in the free month too', () => {
    expect(textOf({ plan: 'REGULAR', source: 'STRIPE', status: 'active', interval: 'MONTH', renewsAt: '2026-12-05', cancelAtPeriodEnd: true })).toContain(
      'Cancelled: it stops on 5 Dec 2026, and nothing is deleted.',
    );
    expect(textOf({ plan: 'REGULAR', source: 'STRIPE', status: 'trialing', interval: 'MONTH', renewsAt: '2026-12-05', cancelAtPeriodEnd: true })).toContain(
      'Cancelled in your free trial: it stops on 5 Dec 2026, nothing is charged and nothing is deleted.',
    );
  });

  it('warns about a failed payment, with no renewal day', () => {
    const lines = textOf({ plan: 'REGULAR', source: 'STRIPE', status: 'past_due', interval: 'MONTH', renewsAt: '2026-12-05' });
    expect(lines).toContain('Your last payment didn’t go through. Stripe will try again; check your card under Manage billing.');
    expect(lines.some((line) => line.includes('Renews'))).toBe(false);
  });

  // 28 Dec 2026, the user's decision: a paused plan charges nothing, so it isn't in force
  it('says a paused plan is on Economy until it’s resumed, with no renewal line', () => {
    const lines = textOf({ plan: 'FREE', source: 'FREE', status: 'paused', interval: 'YEAR', renewsAt: '2027-12-05' });
    expect(lines).toEqual([
      'Economy',
      'Free',
      'Your plan is paused, so nothing is charged and you’re on Economy. Resume it under Manage billing to have it back.',
      'Your plan keeps 30 photos of each country on each map and a print-quality copy of each photo (good up to A4).',
    ]);
  });

  it('has no renewal line for an ended subscription', () => {
    const lines = textOf({ status: 'canceled', renewsAt: '2026-12-05' });
    expect(lines.some((line) => line.includes('Renews'))).toBe(false);
  });

  it('shows a complimentary membership with its end date', () => {
    const lines = textOf({ plan: 'REGULAR', source: 'COMPLIMENTARY', grant: { plan: 'REGULAR', endsAt: '2027-03-01T00:00:00.000Z' } });
    expect(lines[0]).toBe('Business');
    expect(lines[1]).toBe('Complimentary Business until 1 Mar 2027');
  });

  it('shows a membership for life as "for life"', () => {
    const lines = textOf({ plan: 'PREMIUM', source: 'COMPLIMENTARY', grant: { plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' } });
    expect(lines[1]).toBe('Complimentary First Class for life');
  });

  it('mentions a membership running beside a subscription that wins', () => {
    const lines = textOf({
      plan: 'PREMIUM',
      source: 'STRIPE',
      status: 'active',
      interval: 'MONTH',
      grant: { plan: 'REGULAR', endsAt: '2027-01-01T00:00:00.000Z' },
    });
    expect(lines).toContain('You also have complimentary Business until 1 Jan 2027.');
  });

  it('mentions a subscription carrying on beside a membership that wins', () => {
    const lines = textOf({
      plan: 'PREMIUM',
      source: 'COMPLIMENTARY',
      status: 'active',
      interval: 'MONTH',
      renewsAt: '2026-12-05',
      grant: { plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' },
    });
    expect(lines).toContain('Your subscription carries on beside it, and renews on 5 Dec 2026.');
  });
});

// A free trial (docs/API.md "Free trials"; 7 Dec 2026, a trial takes a card): the
// subscription in its trial, its first payment when the 30 days end
describe('PlanSummary: a free trial', () => {
  const TRIAL = { plan: 'PREMIUM', source: 'STRIPE', status: 'trialing', interval: 'MONTH', renewsAt: '2027-01-06T08:00:00.000Z' };

  it('says how long is left, and the first payment’s day and price', () => {
    const lines = textOf({ ...TRIAL, trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 12, interval: 'MONTH', cancelling: false } });
    expect(lines.slice(0, 3)).toEqual([
      'First Class',
      'Free trial: 12 days left, until 6 Jan 2027',
      'Free until 6 Jan 2027. Your first payment, £7.99 a month, is then, unless you cancel before.',
    ]);
    expect(lines.join(' ')).not.toContain('back on');
  });

  it('a yearly one names the year’s price', () => {
    const lines = textOf({ ...TRIAL, interval: 'YEAR', trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 3, interval: 'YEAR' } });
    expect(lines).toContain('Free until 6 Jan 2027. Your first payment, £63.99 a year, is then, unless you cancel before.');
  });

  it('cancelled, nothing is charged', () => {
    const lines = textOf({ ...TRIAL, cancelAtPeriodEnd: true, trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 1, cancelling: true } });
    expect(lines).toContain('Free trial: 1 day left, until 6 Jan 2027');
    expect(lines).toContain('Cancelled in your free trial: it stops on 6 Jan 2027, nothing is charged and nothing is deleted.');
  });

  it('a membership beside a trial isn’t mentioned', () => {
    const lines = textOf({ ...TRIAL, grant: { plan: 'REGULAR', endsAt: '2027-03-01T00:00:00.000Z' }, trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 12 } });
    expect(lines.join(' ')).not.toContain('complimentary');
  });

  // The founding members' price (docs/API.md "Founding members' price")
  const OFFER = { places: 250, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };

  it('a founding member pays the founding price, and says so', () => {
    const lines = textOf({
      plan: 'REGULAR',
      source: 'STRIPE',
      status: 'active',
      interval: 'YEAR',
      renewsAt: '2027-12-05',
      founding: { ...OFFER, left: 0, standing: 'MEMBER', since: '2026-12-09T10:00:00.000Z', applies: true },
    });
    expect(lines[1]).toBe('Paid yearly, £35.99 a year');
    expect(lines[2]).toBe('Founding member since 9 Dec 2026. You keep your price for as long as you keep paying.');
  });

  it('a trial on the founding price says its first payment is at it', () => {
    const lines = textOf({
      plan: 'PREMIUM',
      source: 'STRIPE',
      status: 'trialing',
      interval: 'MONTH',
      renewsAt: '2027-01-06T08:00:00.000Z',
      trial: { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 28, founding: true },
      founding: { ...OFFER, left: 0, standing: 'HELD', since: null, applies: true },
    });
    expect(lines).toContain('Founding member: your first payment is at the founding members’ price, and you keep it for as long as you keep paying.');
    expect(lines).toContain('Free until 6 Jan 2027. Your first payment, £5.99 a month, is then, unless you cancel before.');
  });

  it('the usual price and no line once the price is lost, or for anyone else', () => {
    for (const standing of ['LOST', null]) {
      const lines = textOf({
        plan: 'REGULAR',
        source: 'STRIPE',
        status: 'active',
        interval: 'MONTH',
        founding: { ...OFFER, left: 40, standing, since: standing ? '2026-12-09T10:00:00.000Z' : null, applies: !standing },
      });
      expect(lines[1]).toBe('Paid monthly, £5.99 a month');
      expect(lines.join(' ')).not.toContain('Founding member');
    }
  });

  // A special offer the subscription took (HISTORY.md job 22)
  it('a special offer taken is the price paid, and says so', () => {
    const lines = textOf({ plan: 'PREMIUM', source: 'STRIPE', status: 'active', interval: 'YEAR', renewsAt: '2027-12-05', dealKept: { percentOff: 25, since: '2027-03-12T09:00:00.000Z' } });
    expect(lines[1]).toBe('Paid yearly, £47.99 a year');
    expect(lines[2]).toBe('Special offer: 25% off your plan, for as long as you keep paying.');
  });
});
