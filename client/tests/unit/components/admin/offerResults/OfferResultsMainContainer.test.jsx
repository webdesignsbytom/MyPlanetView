// The admin's offer results (docs/API.md, "Travel offers"): views and clicks in all and per day,
// where the cards showed and each offer, for a span the admin chooses, with spreadsheets
import React from 'react';
import { MemoryRouter } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';

vi.mock('@/api/offerAdminApi', () => ({ getOfferResults: vi.fn() }));
vi.mock('@/utils/admin/creatorPayouts', async (importOriginal) => ({ ...(await importOriginal()), downloadCsv: vi.fn() }));

const { getOfferResults } = await import('@/api/offerAdminApi');
const { downloadCsv } = await import('@/utils/admin/creatorPayouts');
const { default: OfferResultsMainContainer } = await import('@/components/admin/offerResults/OfferResultsMainContainer');

const placements = (gallery, desk) => [
  { placement: 'GALLERY', ...gallery },
  { placement: 'SLIDESHOW', views: 0, clicks: 0 },
  { placement: 'COUNTRY_PAGE', views: 0, clicks: 0 },
  { placement: 'TRAVEL_DESK', ...desk },
  { placement: 'PRINT', views: 0, clicks: 0 },
];
const RESULTS = {
  from: '2026-12-17',
  to: '2026-12-19',
  totals: { views: 1250, clicks: 30 },
  byPlacement: placements({ views: 1200, clicks: 28 }, { views: 50, clicks: 2 }),
  byDay: [
    { day: '2026-12-17', views: 400, clicks: 10 },
    { day: '2026-12-18', views: 0, clicks: 0 },
    { day: '2026-12-19', views: 850, clicks: 20 },
  ],
  offers: [
    {
      id: 'a',
      key: 'stays-es',
      partner: 'Example Stays',
      kind: 'HOTEL',
      title: 'Stays in Spain',
      countryCode: 'ES',
      active: true,
      views: 1250,
      clicks: 30,
      byPlacement: { GALLERY: { views: 1200, clicks: 28 }, TRAVEL_DESK: { views: 50, clicks: 2 } },
      byDay: [],
    },
    { id: 'b', key: 'quiet', partner: 'Quiet Ltd', kind: 'OTHER', title: 'Quiet', countryCode: null, active: false, views: 0, clicks: 0, byPlacement: {}, byDay: [] },
  ],
};

const renderIt = (ui = <OfferResultsMainContainer />) => render(<MemoryRouter>{ui}</MemoryRouter>);
const text = (container, selector) => container.querySelector(selector).textContent;

beforeEach(() => {
  vi.clearAllMocks();
  getOfferResults.mockResolvedValue(RESULTS);
});

describe('OfferResultsMainContainer', () => {
  it('shows the last 30 days to start with: the totals, the days and the click rate', async () => {
    const { container } = renderIt();
    await waitFor(() => expect(container.querySelector('[data-offer-results]')).toBeTruthy());
    const { from, to } = getOfferResults.mock.calls[0][0];
    expect((Date.parse(to) - Date.parse(from)) / 86400000).toBe(29);
    expect(container.querySelector('[data-results-period="30"]').getAttribute('aria-pressed')).toBe('true');
    expect(text(container, '[data-results-total="views"] dd')).toBe('1,250');
    expect(text(container, '[data-results-total="clicks"] dd')).toBe('30');
    expect(text(container, '[data-results-total="rate"] dd')).toBe('2.4%');
    expect(container.textContent).toContain('17 Dec to 19 Dec 2026');
  });

  it('draws views and clicks per day as two charts, a bar for each day with any, each day named on hover', async () => {
    const { container } = renderIt();
    await waitFor(() => expect(container.querySelector('[data-results-chart="views"]')).toBeTruthy());
    const views = container.querySelector('[data-results-chart="views"] svg');
    expect(views.getAttribute('aria-label')).toBe('Views per day, 17 Dec to 19 Dec: 1,250 in all, most on 19 Dec, 850.');
    expect(views.querySelectorAll('rect.fill-colour7')).toHaveLength(2);
    expect([...views.querySelectorAll('title')].map((t) => t.textContent)).toEqual(['17 Dec: 400 views', '18 Dec: 0 views', '19 Dec: 850 views']);
    expect(container.querySelector('[data-results-chart="clicks"] svg').getAttribute('aria-label')).toContain('30 in all');
    // The days as a table too, newest first
    const days = [...container.querySelectorAll('[data-results-days] tbody tr')].map((tr) => tr.textContent);
    expect(days).toEqual(['2026-12-19850202.4%', '2026-12-1800–', '2026-12-17400102.5%']);
  });

  it('lists where the cards showed, and each offer seen or clicked, the quiet ones counted', async () => {
    const { container } = renderIt();
    await waitFor(() => expect(container.querySelector('[data-results-offers]')).toBeTruthy());
    const desk = container.querySelector('[data-results-placement="TRAVEL_DESK"]');
    expect([...desk.querySelectorAll('td')].map((td) => td.textContent)).toEqual(['50', '2', '4%']);
    expect(container.querySelectorAll('[data-results-offer]')).toHaveLength(1);
    const offer = container.querySelector('[data-results-offer="stays-es"]');
    expect(offer.textContent).toContain('Stays in Spain');
    expect(offer.textContent).toContain('Photo galleries: 1,200 / 28 · Travel Desk: 50 / 2');
    expect(container.textContent).toContain('1 ad had no views or clicks.');
  });

  it('asks again for another span, and saves the spreadsheets', async () => {
    const { container } = renderIt();
    await waitFor(() => expect(container.querySelector('[data-offer-results]')).toBeTruthy());
    fireEvent.click(container.querySelector('[data-results-period="7"]'));
    await waitFor(() => expect(getOfferResults).toHaveBeenCalledTimes(2));
    const { from, to } = getOfferResults.mock.calls[1][0];
    expect((Date.parse(to) - Date.parse(from)) / 86400000).toBe(6);
    await waitFor(() => expect(container.querySelector('[data-offer-results]')).toBeTruthy());
    fireEvent.click([...container.querySelectorAll('button')].find((b) => b.textContent === 'Download every ad (CSV)'));
    expect(downloadCsv).toHaveBeenCalledWith(expect.stringContaining('stays-es,Example Stays,Stays in Spain,ES,1250,30,2.4%'), 'offer-results-2026-12-17-to-2026-12-19.csv');
    fireEvent.click([...container.querySelectorAll('button')].find((b) => b.textContent === 'Download the days (CSV)'));
    expect(downloadCsv).toHaveBeenLastCalledWith(expect.stringContaining('2026-12-19,850,20,2.4%'), 'offer-days-2026-12-17-to-2026-12-19.csv');
  });

  it('says so when the results can’t be loaded', async () => {
    getOfferResults.mockRejectedValue({ friendlyMessage: 'No response from the server. Please try again.' });
    const { container } = renderIt();
    await waitFor(() => expect(container.querySelector('[role="alert"]')).toBeTruthy());
    expect(text(container, '[role="alert"]')).toBe('No response from the server. Please try again.');
  });
});

