import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import GiftBuyCard from '@/components/gifts/GiftBuyCard';
import GiftListCard from '@/components/gifts/GiftListCard';
import { startGiftCheckout } from '@/api/giftsApi';
import { PLANS, formatPrice, planPrice } from '@/utils/constants/plans';

const yearIn = (plan) => planPrice(plan, 'YEAR', 'GBP');
const gbp = (pence) => formatPrice(pence, 'GBP');

vi.mock('@/api/giftsApi', () => ({ startGiftCheckout: vi.fn() }));

const OFFERS = [
  { plan: 'REGULAR', planName: PLANS.REGULAR.name, months: 12, pence: yearIn('REGULAR') },
  { plan: 'PREMIUM', planName: PLANS.PREMIUM.name, months: 12, pence: yearIn('PREMIUM') },
];

beforeEach(() => {
  vi.clearAllMocks();
});

afterEach(() => {
  window.location.hash = '';
});

describe('GiftBuyCard', () => {
  it('offers each plan’s year at its price, First Class chosen first', () => {
    const { container } = render(<GiftBuyCard offers={OFFERS} paymentsEnabled locked={false} />);
    const radios = [...container.querySelectorAll('input[type="radio"]')];
    expect(radios.map((r) => [r.value, r.checked])).toEqual([
      ['REGULAR', false],
      ['PREMIUM', true],
    ]);
    expect(container.textContent).toContain(`A year of ${PLANS.REGULAR.name}`);
    expect(container.textContent).toContain(`${gbp(yearIn('PREMIUM'))}, paid once`);
    expect(screen.getByText(`Pay ${gbp(yearIn('PREMIUM'))} for the gift`)).toBeTruthy();
    fireEvent.click(radios[0]);
    expect(screen.getByText(`Pay ${gbp(yearIn('REGULAR'))} for the gift`)).toBeTruthy();
  });

  it('goes to Checkout with the plan, a trimmed name and message, or nulls', async () => {
    startGiftCheckout.mockResolvedValue({ url: '#gift-checkout' });
    const { container } = render(<GiftBuyCard offers={OFFERS} paymentsEnabled locked={false} />);
    fireEvent.change(screen.getByLabelText(/Who it’s for/), { target: { value: '  Gigie ' } });
    fireEvent.submit(container.querySelector('form'));
    await waitFor(() => expect(window.location.hash).toBe('#gift-checkout'));
    expect(startGiftCheckout).toHaveBeenCalledWith({ plan: 'PREMIUM', toName: 'Gigie', message: null });
  });

  it('says why Checkout couldn’t open', async () => {
    startGiftCheckout.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Payments are paused.' }));
    const { container } = render(<GiftBuyCard offers={OFFERS} paymentsEnabled locked={false} />);
    fireEvent.change(screen.getByLabelText(/A few words on the gift/), { target: { value: 'Happy birthday!' } });
    fireEvent.submit(container.querySelector('form'));
    expect(await screen.findByText('Payments are paused.')).toBeTruthy();
    expect(startGiftCheckout).toHaveBeenCalledWith({ plan: 'PREMIUM', toName: null, message: 'Happy birthday!' });
  });

  it('unverified or with payments off: says so instead of a pay button', () => {
    const locked = render(<GiftBuyCard offers={OFFERS} paymentsEnabled locked />);
    expect(locked.container.textContent).toContain('Verify your email address to buy a gift.');
    expect(screen.queryByText(/for the gift$/)).toBeNull();
    locked.unmount();
    const off = render(<GiftBuyCard offers={OFFERS} paymentsEnabled={false} locked={false} />);
    expect(off.container.textContent).toContain('Payments aren’t switched on yet');
    expect(screen.queryByText(/for the gift$/)).toBeNull();
  });
});

describe('GiftListCard', () => {
  const GIFTS = [
    { id: 'g1', code: 'AAAA-BBBB-CCCC', status: 'READY', planName: PLANS.PREMIUM.name, months: 12, toName: 'Gigie', paidAt: '2026-11-20T10:00:00Z' },
    { id: 'g2', code: 'DDDD-EEEE-FFFF', status: 'REDEEMED', planName: PLANS.REGULAR.name, months: 6, paidAt: '2026-10-01T10:00:00Z', redeemedAt: '2026-10-05T10:00:00Z' },
  ];
  const inRouter = (element) => render(<MemoryRouter>{element}</MemoryRouter>);

  // Each gift a ticket (1 Jan 2027): its title, where it stands stamped, its code and dates as fields
  const fieldsOf = (ticket) => [...ticket.querySelectorAll('[data-gift-field]')].map((field) => [field.getAttribute('data-gift-field'), field.querySelector('dt').textContent]);

  it('lists each gift as a numbered ticket with its title, stamp, code and dates', () => {
    const { container } = inRouter(<GiftListCard gifts={GIFTS} />);
    expect(container.querySelector('h2#your-gifts-heading').textContent).toBe('Your gifts');
    const ready = container.querySelector('li.stub-ticket[data-gift-code="AAAA-BBBB-CCCC"]');
    expect(ready.querySelector('[data-tear-off]').textContent).toContain('No. 01');
    expect(ready.querySelector('h3').textContent).toBe(`A year of ${PLANS.PREMIUM.name} for Gigie`);
    expect(ready.querySelector('[data-gift-stamp]').textContent).toBe('Ready to give');
    expect(fieldsOf(ready)).toEqual([
      ['code', 'Code'],
      ['bought', 'Bought'],
    ]);
    expect(ready.querySelector('[data-gift-field="code"] dd').textContent).toBe('AAAA-BBBB-CCCC');
    expect(within(ready).getByText('Open the gift').closest('a').getAttribute('href')).toBe('/gift/AAAA-BBBB-CCCC');
    const redeemed = container.querySelector('li.stub-ticket[data-gift-code="DDDD-EEEE-FFFF"]');
    expect(redeemed.querySelector('[data-tear-off]').textContent).toContain('No. 02');
    expect(redeemed.querySelector('h3').textContent).toBe(`6 months of ${PLANS.REGULAR.name}`);
    expect(redeemed.querySelector('[data-gift-stamp]').textContent).toBe('Redeemed');
    expect(fieldsOf(redeemed)).toEqual([
      ['code', 'Code'],
      ['bought', 'Bought'],
      ['redeemed', 'Redeemed'],
    ]);
    // Only a gift still to give has its links
    expect(redeemed.querySelector('[data-gift-actions]')).toBeNull();
    expect(within(redeemed).queryByText('Open the gift')).toBeNull();
  });

  it('copies a gift’s link', async () => {
    Object.defineProperty(navigator, 'clipboard', { value: { writeText: vi.fn().mockResolvedValue() }, configurable: true });
    const { container } = inRouter(<GiftListCard gifts={GIFTS} />);
    fireEvent.click(container.querySelector('button[aria-label="Copy the link to the gift AAAA-BBBB-CCCC"]'));
    expect(await screen.findByText('Copied')).toBeTruthy();
    expect(navigator.clipboard.writeText).toHaveBeenCalledWith(`${window.location.origin}/gift/AAAA-BBBB-CCCC`);
  });

  // A bank debit's money on its way (docs/API.md "Late payments", 31 Dec 2026): no code until it clears
  it('shows a gift paid by bank debit as on its way, with no code or links yet', () => {
    const pending = { id: 'g3', code: null, status: 'PENDING', planName: PLANS.REGULAR.name, months: 12, toName: 'Sam', paidAt: null };
    const { container } = inRouter(<GiftListCard gifts={[pending]} />);
    const item = container.querySelector('[data-gift-status="PENDING"]');
    expect(item.querySelector('h3').textContent).toBe(`A year of ${PLANS.REGULAR.name} for Sam`);
    expect(item.querySelector('[data-gift-stamp]').textContent).toBe('Payment on its way');
    expect(item.textContent).toContain('Bank payments take a few days to clear, then its code comes by email.');
    expect(item.hasAttribute('data-gift-code')).toBe(false);
    expect(item.querySelector('dl')).toBeNull();
    expect(item.querySelector('.font-mono')).toBeNull();
    expect(within(item).queryByText('Open the gift')).toBeNull();
  });

  it('says when there are none, on a blank ticket', () => {
    const { container } = inRouter(<GiftListCard gifts={[]} />);
    const none = container.querySelector('div.stub-ticket[data-gift-none]');
    expect(none.textContent).toContain('None yet. Gifts you buy show here, with their codes.');
    expect(container.querySelector('ul')).toBeNull();
  });
});
