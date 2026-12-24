import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import AccountPage from '@/pages/account/AccountPage';
import { ACCOUNT_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

// The account's cards load the profile, the plan and more: the page's own part is the frame
vi.mock('@/components/account/AccountPageMainContainer', () => ({ default: () => <div data-account-cards /> }));

describe('AccountPage', () => {
  it('has one main, labelled by its h1 and described by who is signed in', () => {
    renderPage(<AccountPage />, { path: ACCOUNT_PAGE_URL, auth: signedIn({ email: 'sam@example.com' }) });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('account-title');
    expect(main.getAttribute('aria-describedby')).toBe('account-subtitle');
    expect(headings()).toEqual(['Your account']);
    expect(document.getElementById('account-subtitle').textContent).toBe('Signed in as sam@example.com');
    expect(main.querySelector('[data-account-cards]')).toBeTruthy();
  });

  // 3 Dec 2026, the user's wish: every page but the map in the atlas look; 19 Dec 2026, its
  // redesign: an index down the side from lg, beside its top and the cards, a "Go to" below lg
  it('is an atlas page, its index beside its top and the cards from lg', () => {
    renderPage(<AccountPage />, { path: ACCOUNT_PAGE_URL, auth: signedIn() });
    const main = document.getElementById('main-content');
    expect(main.closest('[data-site-page]').className).toContain('atlas-page');
    // As wide as the bucket list's and the FAQ's (20 Dec 2026, the user's wish): the 104rem frame,
    // the index and cards three quarters of it from lg
    expect(main.className).toContain('max-w-[104rem]');
    expect(document.querySelector('pattern')).toBeNull();
    const layout = main.querySelector('[data-account-layout]');
    expect(layout.className).toContain('lg:grid-cols-[16rem_minmax(0,1fr)]');
    // ...from xl only (24 Dec 2026, the user's wish: beside the index from lg the cards were far too
    // thin on a 1024–1279px screen)
    expect(layout.className).toContain('xl:w-3/4');
    expect(layout.className).not.toContain('lg:w-3/4');
    // Its title a size smaller below 350px (24 Dec 2026, the user's wish: at 320 "Account" ran past the screen)
    const title = document.getElementById('account-title').className.split(' ');
    expect(title).toEqual(expect.arrayContaining(['text-4xl', 'min-[350px]:text-5xl', 'sm:text-6xl']));
    expect(title).not.toContain('text-5xl');
    // The top first, then the index, then the cards, as they're read
    const parts = [...layout.children];
    expect(parts[0].matches('header[data-account-header]')).toBe(true);
    expect(parts[1].querySelector('nav[data-account-nav]')).toBeTruthy();
    expect(parts[1].className).toContain('lg:row-span-2');
    expect(parts[2].querySelector('[data-account-cards]')).toBeTruthy();
    expect(main.querySelector('[data-account-go-to] select')).toBeTruthy();
  });

  it('is never indexed', async () => {
    renderPage(<AccountPage />, { path: ACCOUNT_PAGE_URL, auth: signedIn() });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('noindex,nofollow'));
    expect(document.title).toMatch(/Account/);
  });
});
