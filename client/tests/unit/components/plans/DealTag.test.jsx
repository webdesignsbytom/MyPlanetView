// A special offer's note in the map's notes (components/plans/DealTag.jsx; HISTORY.md job 22): what
// it is, its last day, "See my offer", read again when the plan changes in this tab, closed for
// the day.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import DealTag from '@/components/plans/DealTag';
import { getDeal } from '@/api/plansApi';
import { announcePlanChanged } from '@/utils/plans/planEvents';
import { todayString } from '@/utils/offers/offerContext';

vi.mock('@/api/plansApi', () => ({ getDeal: vi.fn() }));

const DEAL = { id: 'deal-1', percentOff: 25, endsAt: '2027-03-17T00:00:00.000Z', prices: { REGULAR: { MONTH: 449, YEAR: 3599 }, PREMIUM: { MONTH: 599, YEAR: 4799 } } };
const show = () => render(<MemoryRouter><DealTag /></MemoryRouter>);
const tag = () => document.querySelector('[data-deal-tag]');

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.clear();
  getDeal.mockResolvedValue({ deal: DEAL });
});

describe('DealTag', () => {
  it('says what the offer is, its last day, and where to take it', async () => {
    show();
    expect(await screen.findByText('25% off, just for you')).toBeTruthy();
    expect(tag().dataset.dealTag).toBe('25');
    expect(tag().getAttribute('aria-label')).toBe('Your special offer');
    expect(screen.getByText('Business or First Class, for as long as you keep it. Until Tuesday 16 March.')).toBeTruthy();
    expect(screen.getByText('See my offer').getAttribute('href')).toBe('/account#account-plan-heading');
  });

  it('shows nothing with no offer, or when the read fails', async () => {
    getDeal.mockResolvedValue({ deal: null });
    const none = show();
    await waitFor(() => expect(getDeal).toHaveBeenCalled());
    expect(tag()).toBe(null);
    none.unmount();
    getDeal.mockRejectedValue(new Error('offline'));
    show();
    await waitFor(() => expect(getDeal).toHaveBeenCalledTimes(2));
    expect(tag()).toBe(null);
  });

  it('goes once the plan changes in this tab and the offer is taken', async () => {
    show();
    expect(await screen.findByText('25% off, just for you')).toBeTruthy();
    getDeal.mockResolvedValue({ deal: null });
    act(() => announcePlanChanged());
    await waitFor(() => expect(tag()).toBe(null));
  });

  it('closed, it stays away for the day, but not for another offer', async () => {
    const first = show();
    fireEvent.click(await screen.findByLabelText('Close: your special offer'));
    expect(tag()).toBe(null);
    expect(sessionStorage.getItem('mpv:dealTagClosed')).toBe(`deal-1:${todayString()}`);
    first.unmount();
    const again = show();
    await waitFor(() => expect(getDeal).toHaveBeenCalledTimes(2));
    expect(tag()).toBe(null);
    again.unmount();
    getDeal.mockResolvedValue({ deal: { ...DEAL, id: 'deal-2' } });
    show();
    expect(await screen.findByText('25% off, just for you')).toBeTruthy();
  });
});
