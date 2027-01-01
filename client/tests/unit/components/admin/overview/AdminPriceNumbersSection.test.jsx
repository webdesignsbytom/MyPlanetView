// The paying members and free trials, on the admin page (docs/history/HISTORY.md job 21; 19 Dec 2026, the
// user's wish: "members by plan, how free trials end, and cancellations by month").
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import AdminPriceNumbersSection from '@/components/admin/overview/AdminPriceNumbersSection';
import { getAdminPriceNumbers } from '@/api/adminApi';
import { priceNumbersView } from '../../../../../../server/src/utils/priceNumbers.js';

vi.mock('@/api/adminApi', () => ({ getAdminPriceNumbers: vi.fn() }));

const NOW = new Date('2026-12-19T12:00:00Z');
const VIEW = priceNumbersView(
  {
    subscriptions: [
      { plan: 'REGULAR', interval: 'MONTH', status: 'active', cancelAtPeriodEnd: false, count: 6 },
      { plan: 'REGULAR', interval: 'YEAR', status: 'active', cancelAtPeriodEnd: true, count: 2 },
      { plan: 'PREMIUM', interval: 'YEAR', status: 'active', cancelAtPeriodEnd: false, count: 3 },
      { plan: 'PREMIUM', interval: 'MONTH', status: 'trialing', cancelAtPeriodEnd: false, count: 1 },
    ],
    trials: {
      recent: [
        { plan: 'REGULAR', outcome: 'PAID', count: 1 },
        { plan: 'REGULAR', outcome: null, count: 2 },
      ],
      allTime: [
        { plan: 'REGULAR', outcome: 'PAID', count: 3 },
        { plan: 'REGULAR', outcome: 'CANCELLED', count: 2 },
        { plan: 'PREMIUM', outcome: 'CANCELLED', count: 1 },
      ],
    },
    runs: [
      ...Array.from({ length: 10 }, (_, i) => ({ plan: 'REGULAR', interval: 'MONTH', paidAt: new Date(`2026-10-0${(i % 9) + 1}T00:00:00Z`), endedAt: null })),
      { plan: 'PREMIUM', interval: 'YEAR', paidAt: new Date('2026-10-20T00:00:00Z'), endedAt: new Date('2026-12-05T00:00:00Z') },
      { plan: 'REGULAR', interval: 'MONTH', paidAt: new Date('2026-12-02T00:00:00Z'), endedAt: null },
    ],
  },
  NOW,
);

beforeEach(() => {
  vi.clearAllMocks();
  getAdminPriceNumbers.mockResolvedValue({ priceNumbers: VIEW });
});

const cells = (container, selector) => [...container.querySelector(selector).querySelectorAll('td')].map((td) => td.textContent);

describe('AdminPriceNumbersSection', () => {
  it('shows the paying members by plan and by monthly or yearly, those set to end and those in a trial', async () => {
    const { container } = render(<AdminPriceNumbersSection />);
    await waitFor(() => expect(container.querySelector('[data-price-numbers]')).toBeTruthy());
    expect(screen.getByText('Paying members and free trials')).toBeTruthy();
    expect(cells(container, '[data-members-row="REGULAR"]')).toEqual(['6', '2', '8', '2']);
    expect(cells(container, '[data-members-row="PREMIUM"]')).toEqual(['0', '3', '3', '0']);
    expect(cells(container, '[data-members-row="total"]')).toEqual(['6', '5', '11', '2']);
    expect(container.querySelector('[data-price-trialing]').textContent).toBe('In a free trial now: 1 (First Class 1)');
  });

  it('shows how trials ended, the last 30 days to start with, then all time', async () => {
    const { container } = render(<AdminPriceNumbersSection />);
    await waitFor(() => expect(container.querySelector('[data-price-trials="recent"]')).toBeTruthy());
    expect(cells(container, '[data-trials-row="REGULAR"]')).toEqual(['3', '2', '1', '0', '100%']);
    expect(cells(container, '[data-trials-row="PREMIUM"]')).toEqual(['0', '0', '0', '0', '–']);
    fireEvent.click(container.querySelector('[data-trials-period="allTime"]'));
    expect(container.querySelector('[data-trials-period="allTime"]').getAttribute('aria-pressed')).toBe('true');
    expect(cells(container, '[data-trials-row="REGULAR"]')).toEqual(['5', '0', '3', '2', '60%']);
    expect(cells(container, '[data-trials-row="total"]')).toEqual(['6', '0', '3', '3', '50%']);
  });

  it('shows the last 12 months, newest first, who joined and left, and a month over the aim', async () => {
    const { container } = render(<AdminPriceNumbersSection />);
    await waitFor(() => expect(container.querySelector('[data-price-months]')).toBeTruthy());
    const months = [...container.querySelectorAll('[data-month-row]')].map((row) => row.getAttribute('data-month-row'));
    expect(months).toHaveLength(12);
    expect(months.slice(0, 3)).toEqual(['2026-12', '2026-11', '2026-10']);
    const december = container.querySelector('[data-month-row="2026-12"]');
    expect(december.querySelector('th').textContent).toBe('Dec 2026December 2026');
    expect(cells(container, '[data-month-row="2026-12"]')).toEqual([
      '11',
      '1Business 1 · 1 monthly',
      '1First Class 1 · 1 yearly',
      '9%Over the aim',
    ]);
    expect(december.querySelector('[data-over-aim]')).toBeTruthy();
    expect(cells(container, '[data-month-row="2026-10"]')).toEqual(['0', '11Business 10, First Class 1 · 10 monthly, 1 yearly', '0', '–']);
    expect(container.querySelector('[data-month-row="2026-10"] [data-over-aim]')).toBeNull();
    expect(screen.getByText(/the aim is under 5% a month/)).toBeTruthy();
  });

  it('says when it can’t load, and loads again', async () => {
    getAdminPriceNumbers.mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'No answer.' }));
    render(<AdminPriceNumbersSection />);
    expect(await screen.findByText('No answer.')).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Reload the paying members and free trials'));
    await waitFor(() => expect(getAdminPriceNumbers).toHaveBeenCalledTimes(2));
    await waitFor(() => expect(document.querySelector('[data-price-numbers]')).toBeTruthy());
  });
});
