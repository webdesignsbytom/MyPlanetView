// The free trial's note in the map's notes (components/plans/TrialTag.jsx; docs/API.md "Free
// trials"; 7 Dec 2026, the user's wishes, and a trial takes a card): "First Class trial: 12 days
// left", the first payment, "Your plan", read again when a trial starts in this tab, closed for
// the day.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import TrialTag from '@/components/plans/TrialTag';
import { getTrial } from '@/api/plansApi';
import { announcePlanChanged } from '@/utils/plans/planEvents';
import { todayString } from '@/utils/offers/offerContext';

vi.mock('@/api/plansApi', () => ({ getTrial: vi.fn() }));

// GET /billing/trial's trial names the currency it's billed in
const TRIAL = { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 12, interval: 'MONTH', cancelling: false, currency: 'GBP' };
const show = () => render(<MemoryRouter><TrialTag /></MemoryRouter>);
const tag = () => document.querySelector('[data-trial-tag]');

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.clear();
  getTrial.mockResolvedValue({ trial: TRIAL });
});

describe('TrialTag', () => {
  it('says how long the trial has, the first payment, and where the plan is', async () => {
    show();
    expect(await screen.findByText('First Class trial: 12 days left')).toBeTruthy();
    expect(tag().dataset.trialTag).toBe('PREMIUM');
    expect(tag().getAttribute('aria-label')).toBe('Your free trial');
    expect(screen.getByText('Then £7.99 a month from 6 Jan 2027.')).toBeTruthy();
    expect(screen.getByText('Your plan').getAttribute('href')).toBe('/account#account-plan-heading');
  });

  it('a cancelled trial says nothing will be charged', async () => {
    getTrial.mockResolvedValue({ trial: { ...TRIAL, cancelling: true } });
    show();
    expect(await screen.findByText('It ends on 6 Jan 2027, and nothing will be charged.')).toBeTruthy();
  });

  it('shows nothing with no trial, or when the read fails', async () => {
    getTrial.mockResolvedValue({ trial: null });
    const none = show();
    await waitFor(() => expect(getTrial).toHaveBeenCalled());
    expect(tag()).toBe(null);
    none.unmount();
    getTrial.mockRejectedValue(new Error('offline'));
    show();
    await waitFor(() => expect(getTrial).toHaveBeenCalledTimes(2));
    expect(tag()).toBe(null);
  });

  it('reads the trial again once one starts in this tab', async () => {
    getTrial.mockResolvedValueOnce({ trial: null });
    show();
    await waitFor(() => expect(getTrial).toHaveBeenCalledTimes(1));
    expect(tag()).toBe(null);
    act(() => announcePlanChanged());
    expect(await screen.findByText('First Class trial: 12 days left')).toBeTruthy();
    expect(getTrial).toHaveBeenCalledTimes(2);
  });

  it('closed, it stays away for the day, but not for another trial', async () => {
    const first = show();
    fireEvent.click(await screen.findByLabelText('Close: your free trial'));
    expect(tag()).toBe(null);
    expect(sessionStorage.getItem('mpv:trialTagClosed')).toBe(`PREMIUM:${todayString()}`);
    first.unmount();
    const again = show();
    await waitFor(() => expect(getTrial).toHaveBeenCalledTimes(2));
    expect(tag()).toBe(null);
    again.unmount();
    getTrial.mockResolvedValue({ trial: { ...TRIAL, plan: 'REGULAR', daysLeft: 1 } });
    show();
    expect(await screen.findByText('Business trial: 1 day left')).toBeTruthy();
  });

  it('a note closed yesterday shows again', async () => {
    sessionStorage.setItem('mpv:trialTagClosed', 'PREMIUM:2000-01-01');
    show();
    expect(await screen.findByText('First Class trial: 12 days left')).toBeTruthy();
  });
});
