// The travel offers' results for the admins (src/pages/admin/AdminOfferResultsPage.jsx): one
// page, linked to and from Travel Offers
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import AdminOfferResultsPage from '@/pages/admin/AdminOfferResultsPage';
import { getOfferResults } from '@/api/offerAdminApi';
import { ADMIN_OFFER_RESULTS_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/offerAdminApi', () => ({ getOfferResults: vi.fn() }));

const none = (placement) => ({ placement, views: 0, clicks: 0 });
beforeEach(() => {
  vi.clearAllMocks();
  getOfferResults.mockResolvedValue({
    from: '2026-11-20',
    to: '2026-12-19',
    totals: { views: 0, clicks: 0 },
    byPlacement: ['GALLERY', 'SLIDESHOW', 'COUNTRY_PAGE', 'TRAVEL_DESK', 'PRINT'].map(none),
    byDay: [{ day: '2026-12-19', views: 0, clicks: 0 }],
    offers: [],
  });
});

describe('AdminOfferResultsPage', () => {
  it('is one main headed “Ad Analytics”, linking back to Travel Offers', async () => {
    renderPage(<AdminOfferResultsPage />, { path: ADMIN_OFFER_RESULTS_PAGE_URL, auth: signedIn({ role: 'ADMIN' }) });
    await waitFor(() => expect(document.querySelector('[data-offer-results]')).toBeTruthy());
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['Ad Analytics']);
    expect(document.querySelector('a[href="/admin/offers"]').textContent).toBe('Travel Offers');
    expect(document.body.textContent).toContain('No ad was seen or clicked in this time.');
  });
});
