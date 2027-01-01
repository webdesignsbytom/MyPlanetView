import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import PlanChoices from '@/components/account/PlanChoices';

const FREE = { plan: 'FREE', source: 'NONE', status: null, interval: null, paymentsEnabled: true, promoTrial: null, inviteOffer: null };
const PAYING = { ...FREE, plan: 'REGULAR', source: 'STRIPE', status: 'active', interval: 'MONTH' };

const open = (billing, props = {}) => {
  const onChoose = vi.fn();
  const onEconomy = vi.fn();
  const view = render(
    <MemoryRouter>
      <PlanChoices billing={billing} interval='MONTH' onChoose={onChoose} onEconomy={onEconomy} {...props} />
    </MemoryRouter>,
  );
  const cards = () => [...view.container.querySelectorAll('li')].map((li) => li.textContent);
  return { onChoose, onEconomy, cards, ...view };
};

describe('PlanChoices', () => {
  it('offers Economy both paid plans as Checkouts', () => {
    const { cards, onChoose } = open(FREE);
    expect(cards()).toEqual([
      // Each the site's ticket (21 Dec 2026): its fare class printed along the top, its stamp, what
      // it keeps as rows, and a stub with its button, "Admit one" and a barcode
      'Boarding passFare class JBusiness£5.99 a month.ClassJPhotos per country200Photos kept asOriginalsVideos per countryNoneUpgrade to BusinessAdmit one',
      'Boarding passFare class FFirst Class£7.99 a month.ClassFPhotos per country1,000Photos kept asOriginalsVideos per country20Upgrade to First ClassAdmit one',
    ]);
    expect(screen.getByText(/You pay on Stripe’s secure checkout, then come back here./)).toBeTruthy();
    expect(screen.getByText('Compare the plans').getAttribute('href')).toBe('/pricing');
    fireEvent.click(screen.getByText('Upgrade to First Class'));
    expect(onChoose).toHaveBeenCalledWith('PREMIUM');
  });

  // The plan page straight after sign-up (25 Dec 2026, the user's wish): Economy as a choice of its own
  it('with onStayFree, puts Economy first as a ticket of its own, laid out and noted as asked', () => {
    const onStayFree = vi.fn();
    const { cards, container } = open(FREE, { onStayFree, listClassName: 'sm:grid-cols-2 xl:grid-cols-3', checkoutNote: 'Then set up your map.' });
    expect(cards()[0]).toBe(
      'Boarding passFare class YEconomyFree, for as long as you like.ClassYPhotos per country30Photos kept asPrint copiesVideos per countryNoneCarry on with EconomyAdmit one',
    );
    expect(cards()).toHaveLength(3);
    expect(container.querySelector('ul').className).toContain('xl:grid-cols-3');
    expect(screen.getByText(/Then set up your map\./)).toBeTruthy();
    fireEvent.click(screen.getByText('Carry on with Economy'));
    expect(onStayFree).toHaveBeenCalledTimes(1);
  });

  it('never offers to carry on with Economy to a paying member', () => {
    open(PAYING, { onStayFree: vi.fn() });
    expect(screen.queryByText('Carry on with Economy')).toBeNull();
  });

  // 21 Dec 2026, the user's wish: "give this section for upgrading our ticket style"
  it('draws each plan as the site’s ticket: a slim ticket, its rows, and a stub punched at both ends', () => {
    const { container } = open(FREE);
    const ticket = container.querySelector('li[data-plan-choice="REGULAR"]');
    expect(ticket.className).toContain('stub-ticket stub-ticket-slim');
    // Printed along its top for the eye, the plan's name and fare read as they are
    expect(ticket.querySelector('[data-plan-ticket-label]').getAttribute('aria-hidden')).toBe('true');
    expect(ticket.querySelector('[data-plan-fare] strong').textContent).toBe('£5.99 a month');
    // What it keeps as a boarding pass's rows, the Pricing page's tickets' own
    const rows = (el) => [...el.querySelectorAll('dl[data-plan-fields] > div')].map((row) => [row.querySelector('dt').textContent, row.querySelector('dd').textContent]);
    expect(rows(ticket)).toEqual([
      ['Photos per country', '200'],
      ['Photos kept as', 'Originals'],
      ['Videos per country', 'None'],
    ]);
    expect(rows(container.querySelector('li[data-plan-choice="PREMIUM"]'))[2]).toEqual(['Videos per country', '20']);
    // A size smaller below 350px, their own sizes from there (24 Dec 2026, the user's wish: at 320
    // "Photos per country" ran into its value; 25 Dec 2026: "Photos kept as" beside "Print copies"
    // fits at its own from 345), the labels spaced a little less and the gap smaller below it too
    const row = ticket.querySelector('dl[data-plan-fields] > div');
    expect(row.className.split(' ')).toEqual(expect.arrayContaining(['gap-2', 'min-[350px]:gap-3']));
    expect(row.querySelector('dt').className.split(' ')).toEqual(
      expect.arrayContaining(['text-[0.625rem]', 'tracking-wide', 'min-[350px]:text-2xs', 'min-[350px]:tracking-wider']),
    );
    expect(row.querySelector('dd').className.split(' ')).toEqual(expect.arrayContaining(['text-xs', 'min-[350px]:text-sm']));
    // The stub: behind a dashed perforation, a notch at each end, its button across it, then
    // "Admit one" and a barcode for the eye
    const stub = ticket.querySelector('[data-plan-stub]');
    expect(stub.className).toContain('border-dashed');
    expect(stub.querySelectorAll('.stub-ticket-notch')).toHaveLength(2);
    expect(stub.querySelector('button').textContent).toBe('Upgrade to Business');
    expect(stub.querySelector('[data-barcode]').closest('[aria-hidden="true"]').textContent).toBe('Admit one');
  });

  it('prices the choices on the chosen interval, a yearly price as its month with the year’s total', () => {
    const { cards } = open(FREE, { interval: 'YEAR' });
    expect(cards()[0]).toContain('£4.00 a month, paid yearly (£47.99 a year).');
    // Rounded up to the penny: £63.99 a year is £5.3325 a month
    expect(cards()[1]).toContain('£5.34 a month, paid yearly (£63.99 a year).');
  });

  it('says there’s nothing to upgrade to on the top plan without a subscription', () => {
    open({ ...FREE, plan: 'PREMIUM', source: 'COMPLIMENTARY' });
    expect(screen.getByText('You’re on our top plan, so there’s nothing to upgrade to.')).toBeTruthy();
  });

  it('turns a creator’s promo code into two free months on either plan', () => {
    const { cards, container } = open({ ...FREE, promoTrial: { code: 'SAMTRAVELS', days: 60 } });
    const note = container.querySelector('[data-testid="promo-trial"]');
    expect(note.textContent).toBe(
      'Your code SAMTRAVELS makes your first two months free on Business or First Class. Checkout asks for a card; nothing is charged for 60 days, and if you cancel before then you pay nothing.',
    );
    expect(screen.getByText('Start two free months of Business')).toBeTruthy();
    expect(screen.getByText('Start two free months of First Class')).toBeTruthy();
    expect(cards()[0]).toContain('Free for 60 days, then £5.99 a month.');
  });

  it('turns a member’s invite code into a free month', () => {
    open({ ...FREE, promoTrial: { code: 'SAMX7KQ2', days: 30 } });
    expect(screen.getByText('Start a free month of Business')).toBeTruthy();
  });

  it('shows the invite offer’s half price on the plans it covers', () => {
    const { cards, container } = open({ ...FREE, inviteOffer: { plan: 'REGULAR', endsAt: '2026-11-29' } });
    expect(container.querySelector('[data-testid="invite-offer"]').textContent).toBe(
      'A welcome offer from your invite: Business at half price for your first 3 months, or £8.99 off a year of Business. Choose it by 29 Nov 2026.',
    );
    expect(cards()[0]).toContain('£2.99 a month for 3 months, then £5.99 a month.');
    // Business's offer doesn't cover First Class
    expect(cards()[1]).not.toContain('for 3 months');
    expect(screen.getByText('Upgrade to Business')).toBeTruthy();
  });

  it('gives a First Class invite offer on both plans, and a year’s saving yearly', () => {
    const { cards, container } = open({ ...FREE, inviteOffer: { plan: 'PREMIUM', endsAt: '2026-11-29' } }, { interval: 'YEAR' });
    expect(container.querySelector('[data-testid="invite-offer"]').textContent).toContain('First Class or Business at half price');
    expect(cards()[0]).toContain('£39.00 for your first year, then £4.00 a month, paid yearly (£47.99 a year).');
    expect(cards()[1]).toContain('£52.00 for your first year, then £5.34 a month, paid yearly (£63.99 a year).');
  });

  it('prefers the promo code’s free month to the invite offer', () => {
    const { container } = open({ ...FREE, promoTrial: { code: 'SAMTRAVELS', days: 60 }, inviteOffer: { plan: 'PREMIUM', endsAt: '2026-11-29' } });
    expect(container.querySelector('[data-testid="promo-trial"]')).toBeTruthy();
    expect(container.querySelector('[data-testid="invite-offer"]')).toBeNull();
  });

  it('gives a subscription neither offer', () => {
    const { container } = open({ ...PAYING, promoTrial: { code: 'SAMTRAVELS', days: 30 }, inviteOffer: { plan: 'PREMIUM', endsAt: '2026-11-29' } });
    expect(container.querySelector('[data-testid="promo-trial"]')).toBeNull();
    expect(container.querySelector('[data-testid="invite-offer"]')).toBeNull();
  });

  it('changes a subscription in place: the other plans, and its own on the other interval', () => {
    const { container, onChoose } = open(PAYING, { interval: 'YEAR' });
    // Its own plan yearly, First Class, and Economy last
    expect([...container.querySelectorAll('li[data-plan-choice]')].map((li) => li.dataset.planChoice)).toEqual(['REGULAR', 'PREMIUM', 'FREE']);
    fireEvent.click(screen.getByText('Pay yearly instead'));
    fireEvent.click(within(document.querySelector('[role="dialog"]')).getByText('Pay yearly'));
    expect(onChoose).toHaveBeenCalledWith('REGULAR');
    expect(screen.getByText('Upgrade to First Class')).toBeTruthy();
    expect(screen.getByText(/A move up is charged today for the time left; a move down comes off your next payment\./)).toBeTruthy();
  });

  it('doesn’t offer a subscription its own plan on its own interval', () => {
    const { cards } = open(PAYING);
    expect(cards().length).toBe(2);
    expect(cards()[1]).toContain('Fare class Y');
    expect(screen.queryByText('Pay monthly instead')).toBeNull();
  });

  it('calls a lower plan a change, not an upgrade', () => {
    open({ ...PAYING, plan: 'PREMIUM' });
    expect(screen.getByText('Change to Business')).toBeTruthy();
  });

  // 24 Dec 2026, the user's wish: "a card for both options of other tiers", and "an are you sure
  // modal" before a downgrade with what happens to content over the lower plan's limits
  const FIRST = { ...PAYING, plan: 'PREMIUM', interval: 'YEAR', renewsAt: '2027-01-12T10:00:00.000Z', extraMapsPaid: 0 };
  const dialog = () => document.querySelector('[role="dialog"]');

  it('gives a paying member an Economy ticket, last, on either interval, saying when it starts', () => {
    for (const interval of ['YEAR', 'MONTH']) {
      const { container } = open(FIRST, { interval });
      const economy = container.querySelector('li[data-plan-choice="FREE"]');
      expect(container.querySelector('li[data-plan-choice]:last-child')).toBe(economy);
      expect(economy.querySelector('[data-plan-ticket-label]').textContent).toBe('Boarding passFare class Y');
      expect(economy.querySelector('[data-plan-fare]').textContent).toBe('Free, from 12 Jan 2027, when the time you’ve paid for ends.');
      expect([...economy.querySelectorAll('dl[data-plan-fields] dd')].map((dd) => dd.textContent)).toEqual(['30', 'Print copies', 'None']);
      expect(economy.querySelector('[data-plan-stub] button').textContent).toBe('Change to Economy');
      cleanup();
    }
    const { container } = open({ ...FIRST, extraMapsPaid: 2 });
    expect(container.querySelector('li[data-plan-choice="FREE"] [data-plan-fare]').textContent).toBe('Free, from now. Your extra maps carry on.');
  });

  it('has no Economy ticket without a paid subscription, or once it already stops', () => {
    for (const billing of [FREE, { ...FREE, plan: 'REGULAR', source: 'COMPLIMENTARY' }, { ...FIRST, cancelAtPeriodEnd: true }]) {
      const { container } = open(billing);
      expect(container.querySelector('li[data-plan-choice="FREE"]')).toBeNull();
      cleanup();
    }
  });

  it('asks before Business, with what happens to content over its limits', () => {
    const { onChoose } = open(FIRST);
    fireEvent.click(screen.getByText('Change to Business'));
    expect(onChoose).not.toHaveBeenCalled();
    const asked = within(dialog());
    expect(asked.getByText('Change to Business?')).toBeTruthy();
    expect(asked.getByText('You’re on Business from now, and Stripe takes the time left on First Class off your next payment. Nothing is deleted.')).toBeTruthy();
    expect(asked.getByText('If you have more than Business allows:')).toBeTruthy();
    expect([...dialog().querySelectorAll('[data-downgrade-limits] li')].map((li) => li.textContent)).toEqual([
      'A country with more than 200 photos on a map keeps them all, but takes no new ones until it has fewer than 200.',
      'Your videos stay, but you can’t add new ones.',
      'A map with more than 25 saved slideshows keeps them, but can’t save new ones until it has fewer than 25.',
      'A map with more than 50 GB of photos takes no new ones.',
    ]);
    // Keeping First Class changes nothing
    fireEvent.click(asked.getByText('Keep First Class'));
    expect(dialog()).toBeNull();
    expect(onChoose).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Change to Business'));
    fireEvent.click(within(dialog()).getByText('Change to Business'));
    expect(onChoose).toHaveBeenCalledWith('REGULAR');
    expect(dialog()).toBeNull();
  });

  it('asks before Economy, then takes them there', () => {
    const { onEconomy, onChoose } = open(FIRST);
    fireEvent.click(screen.getByText('Change to Economy'));
    expect(onEconomy).not.toHaveBeenCalled();
    const asked = within(dialog());
    expect(asked.getByText('Change to Economy?')).toBeTruthy();
    expect(asked.getByText(/^Stripe’s page opens to cancel First Class\. You keep it until 12 Jan 2027/)).toBeTruthy();
    expect(dialog().querySelectorAll('[data-downgrade-limits] li')).toHaveLength(4);
    fireEvent.click(asked.getByText('Change to Economy'));
    expect(onEconomy).toHaveBeenCalledTimes(1);
    expect(onChoose).not.toHaveBeenCalled();
  });

  // 28 Dec 2026, the user's wish: "add a confirm box for upgrades and downgrads"
  it('asks before a paying member’s upgrade, saying what it costs and when', () => {
    const { onChoose } = open({ ...PAYING, renewsAt: '2027-01-12T10:00:00.000Z' });
    fireEvent.click(screen.getByText('Upgrade to First Class'));
    expect(onChoose).not.toHaveBeenCalled();
    const asked = within(dialog());
    expect(asked.getByText('Upgrade to First Class?')).toBeTruthy();
    expect(asked.getByText('You’re on First Class from now, £7.99 a month. Stripe charges the difference today, for the time left until 12 Jan 2027.')).toBeTruthy();
    // No limits to warn of going up
    expect(dialog().querySelector('[data-downgrade-limits]')).toBeNull();
    fireEvent.click(asked.getByText('Keep Business'));
    expect(dialog()).toBeNull();
    expect(onChoose).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Upgrade to First Class'));
    fireEvent.click(within(dialog()).getByText('Upgrade to First Class'));
    expect(onChoose).toHaveBeenCalledWith('PREMIUM');
    expect(dialog()).toBeNull();
  });

  it('asks before paying on the other interval, saying it’s charged today less what’s left', () => {
    const { onChoose } = open(PAYING, { interval: 'YEAR' });
    fireEvent.click(screen.getByText('Pay yearly instead'));
    const asked = within(dialog());
    expect(asked.getByText('Pay yearly instead?')).toBeTruthy();
    expect(asked.getByText('You pay yearly from today, £47.99 a year. Stripe charges it today, less what’s left of your monthly payment.')).toBeTruthy();
    fireEvent.click(asked.getByText('Keep paying monthly'));
    expect(onChoose).not.toHaveBeenCalled();
    // A move up on the other interval says both
    fireEvent.click(screen.getByText('Upgrade to First Class'));
    expect(within(dialog()).getByText(/^You’re on First Class from now, paid yearly, £.+ a year\. Stripe charges it today, less what’s left of your monthly payment\.$/)).toBeTruthy();
  });

  it('in a free trial, says an upgrade ends it and the other interval keeps it', () => {
    open({ ...PAYING, status: 'trialing' }, { interval: 'YEAR' });
    fireEvent.click(screen.getByText('Upgrade to First Class'));
    expect(within(dialog()).getByText(/^Your free trial of Business ends now, and you pay for First Class from today, £.+ a year\.$/)).toBeTruthy();
    fireEvent.click(within(dialog()).getByText('Keep Business'));
    fireEvent.click(screen.getByText('Pay yearly instead'));
    expect(within(dialog()).getByText('Your free trial of Business carries on, and then you pay yearly, £47.99 a year.')).toBeTruthy();
  });

  // 28 Dec 2026: it went straight through, charged on the card kept for the extra maps
  it('asks before Economy’s upgrade on a subscription for extra maps alone', () => {
    const { onChoose } = open({ ...FREE, status: 'active', interval: 'YEAR', renewsAt: '2027-12-27T10:00:00.000Z' }, { interval: 'MONTH' });
    fireEvent.click(screen.getByText('Upgrade to Business'));
    expect(onChoose).not.toHaveBeenCalled();
    const asked = within(dialog());
    expect(asked.getByText('Upgrade to Business?')).toBeTruthy();
    expect(asked.getByText(/^You’re on Business from now, paid monthly, £.+ a month\. Stripe charges it today, less what’s left of your yearly payment\.$/)).toBeTruthy();
    fireEvent.click(asked.getByText('Upgrade to Business'));
    expect(onChoose).toHaveBeenCalledWith('REGULAR');
  });

  it('without a subscription, an upgrade goes straight on to Stripe’s Checkout, which asks there', () => {
    const { onChoose } = open(FREE);
    fireEvent.click(screen.getByText('Upgrade to Business'));
    expect(onChoose).toHaveBeenCalledWith('REGULAR');
    expect(dialog()).toBeNull();
  });

  it('locks the buttons while payments aren’t set up, or busy', () => {
    const { rerender } = open({ ...FREE, paymentsEnabled: false });
    expect(screen.getByText('Upgrade to Business').disabled).toBe(true);
    rerender(
      <MemoryRouter>
        <PlanChoices billing={FREE} interval='MONTH' busy onChoose={vi.fn()} />
      </MemoryRouter>,
    );
    expect(screen.getByText('Upgrade to Business').getAttribute('aria-busy')).toBe('true');
  });
});

// Free trials (docs/API.md "Free trials"; 7 Dec 2026, the user's wishes, and a trial takes a card)
describe('PlanChoices: free trials', () => {
  it('Economy may try both: "Try … free" beside each, on the interval chosen above', () => {
    const onTry = vi.fn();
    open({ ...FREE, trials: ['REGULAR', 'PREMIUM'] }, { onTry, interval: 'YEAR' });
    expect(screen.getByText('Try Business free').closest('button').disabled).toBe(false);
    expect(screen.getByText(/charged to your card when they end unless you cancel first/)).toBeTruthy();
    expect(screen.queryByText(/no card/i)).toBeNull();
    fireEvent.click(screen.getByText('Try First Class free'));
    expect(onTry).toHaveBeenCalledWith('PREMIUM', 'YEAR');
  });

  it('no trial button works without payments set up', () => {
    open({ ...FREE, trials: ['REGULAR', 'PREMIUM'], paymentsEnabled: false }, { onTry: vi.fn() });
    expect(screen.getByText('Try Business free').closest('button').disabled).toBe(true);
    expect(screen.getByText('Upgrade to Business').closest('button').disabled).toBe(true);
  });

  // 28 Dec 2026, the user: "dont offer them first class free just tell them about upgrades" (the
  // server sends a paying member no trials)
  it('a paying Business member is offered the upgrade alone', () => {
    open({ ...PAYING, trials: [] }, { onTry: vi.fn() });
    expect(screen.queryByText(/^Try /)).toBeNull();
    expect(screen.queryByText(/charged to your card when they end/)).toBeNull();
    expect(screen.getByText('Upgrade to First Class').closest('button').className).not.toMatch(/btn-paper/);
  });

  it('none once tried, and none without onTry', () => {
    open({ ...FREE, trials: [] }, { onTry: vi.fn() });
    expect(screen.queryByText(/^Try /)).toBeNull();
    expect(screen.queryByText(/charged to your card/)).toBeNull();
    cleanup();
    open({ ...FREE, trials: ['REGULAR'] });
    expect(screen.queryByText(/^Try /)).toBeNull();
  });

  // 9 Dec 2026: a creator's code gives longer than a trial, and its Checkout uses the trial up
  it('a promo code’s free days take the place of the trials', () => {
    const { container } = open({ ...FREE, trials: ['REGULAR', 'PREMIUM'], promoTrial: { code: 'SAMTRAVELS', days: 60 } }, { onTry: vi.fn() });
    expect(container.querySelector('[data-testid="promo-trial"]')).toBeTruthy();
    expect(screen.queryByText(/^Try /)).toBeNull();
    expect(screen.getByText('Start two free months of Business')).toBeTruthy();
  });

  it('in a trial the subscription is the plan’s: the choices are a paying member’s', () => {
    const { cards } = open(
      { ...PAYING, plan: 'PREMIUM', status: 'trialing', trials: [], trial: { plan: 'PREMIUM', daysLeft: 12, interval: 'MONTH' } },
      { onTry: vi.fn() },
    );
    expect(cards()).toHaveLength(2);
    expect(screen.getByText('Change to Business')).toBeTruthy();
    expect(screen.getByText(/A move up is charged today/)).toBeTruthy();
  });

  // The founding members' price (docs/API.md "Founding members' price")
  const OFFER = { places: 250, prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };

  it('offers the founding price while places are left, the usual one struck through', () => {
    const { cards, container } = open({ ...FREE, founding: { ...OFFER, left: 12, standing: null, since: null, applies: true } });
    expect(container.querySelector('[data-founding-offer]').textContent).toBe(
      'Founding members’ price: 12 of 250 places left. For the first 250 members. Keep it for as long as you keep paying.',
    );
    expect(cards()[0]).toContain('£5.99 £4.49 a month (usually £5.99), the founding members’ price.');
    expect(cards()[1]).toContain('£7.99 £5.99 a month (usually £7.99), the founding members’ price.');
    expect(container.querySelector('[data-founding-price="REGULAR"] s').getAttribute('aria-hidden')).toBe('true');
  });

  it('keeps a founding member’s price on any plan, with none left', () => {
    const { cards, container } = open(
      { ...PAYING, founding: { ...OFFER, left: 0, standing: 'MEMBER', since: '2026-12-09T10:00:00.000Z', applies: true } },
      { interval: 'YEAR' },
    );
    expect(container.querySelector('[data-founding-offer="member"]').textContent).toBe(
      'As a founding member, you keep the founding members’ price on any plan for as long as you keep paying.',
    );
    expect(cards().find((c) => c.includes('Fare class F'))).toContain('£47.99 a year');
  });

  it('shows the usual prices once the places are gone, or the price was lost', () => {
    for (const founding of [{ ...OFFER, left: 0, standing: null, applies: false }, { ...OFFER, left: 30, standing: 'LOST', applies: false }]) {
      const { cards, container } = open({ ...FREE, founding });
      expect(container.querySelector('[data-founding-offer]')).toBeNull();
      expect(container.querySelector('[data-founding-price]')).toBeNull();
      expect(cards()[0]).toContain('£5.99 a month.');
      cleanup();
    }
  });

  // A special offer (HISTORY.md job 22): sent by email to a free member who said yes
  const DEAL = { id: 'deal-1', percentOff: 25, endsAt: '2027-03-17T00:00:00.000Z', prices: OFFER.prices };

  it('prices every plan at a running special offer, the usual one struck through', () => {
    const { cards, container } = open({ ...FREE, deal: DEAL }, { interval: 'YEAR' });
    expect(container.querySelector('[data-deal-offer="25"]').textContent).toBe(
      'Your special offer: 25% off Business or First Class, for as long as you keep it. Until Tuesday 16 March.',
    );
    expect(cards()[0]).toContain('£4.00 £3.00 a month, paid yearly (£35.99 a year, usually £47.99), for as long as you keep it.');
    expect(cards()[1]).toContain('£5.34 £4.00 a month, paid yearly (£47.99 a year, usually £63.99), for as long as you keep it.');
    expect(container.querySelector('[data-deal-price="PREMIUM"] s').getAttribute('aria-hidden')).toBe('true');
    expect(container.querySelector('[data-founding-price]')).toBeNull();
  });

  it('never shows a special offer beside the founding price', () => {
    const { container } = open({ ...FREE, deal: DEAL, founding: { ...OFFER, left: 12, standing: null, since: null, applies: true } });
    expect(container.querySelector('[data-deal-offer]')).toBeNull();
    expect(container.querySelector('[data-deal-price]')).toBeNull();
    expect(container.querySelector('[data-founding-offer]')).not.toBeNull();
  });
});
