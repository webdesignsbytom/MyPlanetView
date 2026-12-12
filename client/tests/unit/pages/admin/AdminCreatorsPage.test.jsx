import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import AdminCreatorsPage from '@/pages/admin/AdminCreatorsPage';
import { ADMIN_CREATORS_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

// The cards load their own data from the admin API: the page's own part is the frame
vi.mock('@/components/admin/creators/AdminCreatorsMainContainer', () => ({ default: () => <div data-section='creators' /> }));

describe('AdminCreatorsPage', () => {
  it('has one main, labelled by its h1, holding the creators’ payouts', () => {
    renderPage(<AdminCreatorsPage />, { path: ADMIN_CREATORS_PAGE_URL, auth: signedIn({ role: 'ADMIN' }) });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('admin-creators-page-heading');
    expect(headings()).toEqual(['Creator Payouts']);
    expect(main.querySelector('[data-section="creators"]')).toBeTruthy();
    expect(main.textContent).toContain('What each creator’s followers have earned them');
  });

  it('is never indexed', async () => {
    renderPage(<AdminCreatorsPage />, { path: ADMIN_CREATORS_PAGE_URL, auth: signedIn({ role: 'ADMIN' }) });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toMatch(/^noindex/));
  });
});
