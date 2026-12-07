// The free trial's note in the map's notes (components/plans/TrialTag.jsx; docs/API.md "Free
// trials"; 7 Dec 2026, the user's wish): "First Class trial: 12 days left" and "Keep First
// Class", read again when a trial starts in this tab, closed for the day.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import TrialTag from '@/components/plans/TrialTag';
import { getTrial } from '@/api/plansApi';
import { announcePlanChanged } from '@/utils/plans/planEvents';
import { todayString } from '@/utils/offers/offerContext';

vi.mock('@/api/plansApi', () => ({ getTrial: vi.fn() }));

const TRIAL = { plan: 'PREMIUM', endsAt: '2027-01-06T08:00:00.000Z', daysLeft: 12 };
const show = () => render(<MemoryRouter><TrialTag /></MemoryRouter>);
const tag = () => document.querySelector('[data-trial-tag]');

beforeEach(() => {
  vi.clearAllMocks();
  sessionStorage.clear();
  getTrial.mockResolvedValue({ trial: TRIAL });
});

describe('TrialTag', () => {
  it('says how long the trial has, that nothing goes, and how to keep the plan', async () => {
    show();
    expect(await screen.findByText('First Class trial: 12 days left')).toBeTruthy();
    expect(tag().dataset.trialTag).toBe('PREMIUM');
    expect(tag().getAttribute('aria-label')).toBe('Your free trial');
    expect(tag().textContent).toContain('When it ends nothing you’ve added goes.');
    expect(screen.getByText('Keep First Class').getAttribute('href')).toBe('/account#account-plan-heading');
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
