// Where sign-ups come from, on the admin page (docs/API.md "Where sign-ups come from"; 10 Dec
// 2026, job 3): each source's accounts at every step, the last 30 days or all time.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import AdminSignupSourcesSection from '@/components/admin/overview/AdminSignupSourcesSection';
import { getAdminSignupSources } from '@/api/adminApi';

vi.mock('@/api/adminApi', () => ({ getAdminSignupSources: vi.fn() }));

const steps = (signedUp, verified, markedCountry, addedPhoto, shared, trial, paying) => ({ signedUp, verified, markedCountry, addedPhoto, shared, trial, paying });
const VIEW = {
  sources: [
    { source: 'shared-map', recent: steps(4, 3, 2, 1, 1, 0, 0), allTime: steps(10, 8, 6, 4, 3, 2, 1) },
    { source: 'spring-post', recent: steps(0, 0, 0, 0, 0, 0, 0), allTime: steps(2, 2, 1, 0, 0, 0, 0) },
    { source: null, recent: steps(0, 0, 0, 0, 0, 0, 0), allTime: steps(30, 28, 20, 10, 5, 3, 2) },
  ],
  totals: { recent: steps(4, 3, 2, 1, 1, 0, 0), allTime: steps(42, 38, 27, 14, 8, 5, 3) },
};

beforeEach(() => {
  vi.clearAllMocks();
  getAdminSignupSources.mockResolvedValue({ signupSources: VIEW });
});

const rows = (container) => [...container.querySelectorAll('tr[data-source-row]')].map((tr) => tr.getAttribute('data-source-row'));
const cells = (container, source) => [...container.querySelector(`tr[data-source-row="${source}"]`).querySelectorAll('td')].map((td) => td.textContent);

describe('AdminSignupSourcesSection', () => {
  it('shows the last 30 days to start with, each step’s share of those who signed up', async () => {
    const { container } = render(<AdminSignupSourcesSection />);
    await waitFor(() => expect(container.querySelector('[data-signup-sources]')).toBeTruthy());
    expect(screen.getByText('Where sign-ups come from')).toBeTruthy();
    // Sources with no sign-ups in the time are left out
    expect(rows(container)).toEqual(['shared-map', 'total']);
    expect(screen.getByText('A shared map')).toBeTruthy();
    expect(cells(container, 'shared-map')).toEqual(['4', '375%', '250%', '125%', '125%', '00%', '00%']);
    expect(container.querySelector('[data-sources-period="recent"]').getAttribute('aria-pressed')).toBe('true');
  });

  it('shows all time, a campaign tag in its own words and the accounts made before sources were kept', async () => {
    const { container } = render(<AdminSignupSourcesSection />);
    await waitFor(() => expect(container.querySelector('[data-signup-sources]')).toBeTruthy());
    fireEvent.click(screen.getByText('All time'));
    expect(rows(container)).toEqual(['shared-map', 'spring-post', '', 'total']);
    expect(screen.getByText('Tag “spring-post”')).toBeTruthy();
    expect(screen.getByText('Not noted (before 10 Dec 2026)')).toBeTruthy();
    expect(cells(container, 'total')[0]).toBe('42');
    expect(cells(container, 'total')[6]).toBe('37%');
  });

  it('says when it can’t load, and loads again', async () => {
    getAdminSignupSources.mockRejectedValueOnce(Object.assign(new Error('x'), { friendlyMessage: 'No answer.' }));
    render(<AdminSignupSourcesSection />);
    expect(await screen.findByText('No answer.')).toBeTruthy();
    fireEvent.click(screen.getByLabelText('Reload the sign-ups by source'));
    await waitFor(() => expect(getAdminSignupSources).toHaveBeenCalledTimes(2));
    expect(await screen.findByText('A shared map')).toBeTruthy();
  });
});
