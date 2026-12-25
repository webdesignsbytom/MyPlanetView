import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor, within } from '@testing-library/react';
import HomePage from '@/pages/home/HomePage';
import { HOME_PAGE_URL, LOGIN_PAGE_URL, MAP_PAGE_URL, SIGN_UP_PAGE_URL } from '@/utils/constants/routes';
import { getNavLinkItemsArray } from '@/utils/data/navData';
import { authValue, headings, onlyMain, renderPage, signedIn } from '../renderPage';

// The community count (docs/API.md "Community counts") is asked for after the first render:
// none here, so the page tries no network
vi.mock('@/api/communityApi', () => ({ getCommunityCounts: () => Promise.resolve({ countriesColouredIn: null }) }));
// The founding members' offer over the plans (components/home/HomePlans.jsx), asked after the first
// render: none here
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: () => Promise.resolve({ founding: null }) }));

// The home page: the site's bar, its top (since 24 Dec 2026, the user's pick from the hero lab,
// design 32: components/home/HomeHero.jsx, tested in components/home/home.test.jsx), the sections
// and the footer
const open = (auth = authValue()) => renderPage(<HomePage />, { path: HOME_PAGE_URL, auth });
const nav = () => within(screen.getByRole('navigation', { name: 'Main' }));
const navLinks = () => [...document.querySelectorAll('#site-nav a')].map((link) => [link.textContent, link.getAttribute('href')]);

describe('HomePage', () => {
  it('has one main, labelled by its h1, with the title, the tagline and what the site is', () => {
    open();
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('tabindex')).toBe('-1');
    expect(main.getAttribute('aria-labelledby')).toBe('home-heading');
    // Since 21 Dec 2026 (the user's message): what the site is, for search, in three lines
    expect(headings()).toEqual(['Your travel Photo Album on your own world map']);
    expect(main.textContent).toContain('Picture your travel.');
    expect(main.textContent).toContain('Every photo on its country and trip');
  });

  it('uses the full home title and its structured data, indexed', async () => {
    open();
    await waitFor(() => expect(document.title).toMatch(/Your Travel Photo Album on a World Map/));
    expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('index,follow,max-image-preview:large');
    // Two schemas: the home page and the website
    expect(document.querySelectorAll('script[type="application/ld+json"]').length).toBeGreaterThanOrEqual(2);
  });

  // 24 Dec 2026: your world map on a print the page's first paint, fetched first; the travel
  // collage behind the words (picture 19), preloaded, before. Since 26 Dec 2026 (the SEO review,
  // section 6) the navy leather the top is drawn on is preloaded first instead: the largest thing
  // a phone draws, which the styles alone found late
  it('fetches the world map on its print first, decorative, and preloads only the leather, first', () => {
    open();
    const main = onlyMain().main;
    const map = main.querySelector('[data-home-photo="world"] img');
    expect(map.getAttribute('alt')).toBe('');
    expect(map.getAttribute('fetchpriority')).toBe('high');
    expect(main.querySelector('[data-hero-picture]')).toBeNull();
    const preloads = [...document.head.querySelectorAll('link[rel="preload"][as="image"]')];
    expect(preloads).toHaveLength(1);
    expect(preloads[0].getAttribute('href')).toMatch(/dark-leather[^/]*\.png$/);
    expect(preloads[0].getAttribute('fetchpriority')).toBe('high');
  });

  it('has the site’s real links in its own bar, signed out, Home the page you’re on', () => {
    open();
    expect(navLinks()).toEqual(getNavLinkItemsArray(null).map(({ label, path }) => [label, path]));
    expect(nav().getByText('Login').closest('a').getAttribute('href')).toBe(LOGIN_PAGE_URL);
    expect(nav().queryByText('Logout')).toBeNull();
    expect(nav().getByText('Home').closest('a').className).toBe('current');
    expect(nav().getByText('Home').closest('a').getAttribute('href')).toBe(HOME_PAGE_URL);
    expect(screen.getByLabelText('My Planet View homepage').getAttribute('href')).toBe(HOME_PAGE_URL);
    expect(screen.getByText('Skip to main content').getAttribute('href')).toBe('#main-content');
  });

  it('has the account’s links signed in, and logs out', async () => {
    const auth = signedIn();
    open(auth);
    const user = { id: 'user-1', name: 'Charlie Reid', email: 'test@myplanetview.local', emailVerified: true, role: 'USER' };
    expect(navLinks()).toEqual(getNavLinkItemsArray(user).map(({ label, path }) => [label, path]));
    expect(nav().getByText('My Map').closest('a').getAttribute('href')).toBe(MAP_PAGE_URL);
    fireEvent.click(nav().getByText('Logout'));
    await waitFor(() => expect(auth.logout).toHaveBeenCalled());
  });

  it('says so when logging out fails', async () => {
    const auth = signedIn();
    auth.logout.mockResolvedValue({ ok: false, error: 'Could not log out. Try again.' });
    open(auth);
    fireEvent.click(nav().getByText('Logout'));
    expect((await screen.findByRole('alert')).textContent).toBe('Could not log out. Try again.');
  });

  it('opens and closes the menu (shown below 1200px), Escape too', () => {
    open();
    const toggle = screen.getByRole('button', { name: 'Menu' });
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
    expect(toggle.getAttribute('aria-controls')).toBe('site-nav');
    fireEvent.click(toggle);
    expect(toggle.getAttribute('aria-expanded')).toBe('true');
    // A cross, no words (20 Dec 2026, the user's wish)
    expect(toggle.getAttribute('data-menu-icon')).toBe('cross');
    expect(toggle.textContent).toBe('');
    expect(document.querySelector('#site-nav').hasAttribute('data-open')).toBe(true);
    fireEvent.keyDown(nav().getByText('About'), { key: 'Escape' });
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
    expect(document.activeElement).toBe(toggle);
    // Choosing a link closes it too
    fireEvent.click(toggle);
    fireEvent.click(nav().getByText('About'));
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
  });

  it('lists the admin’s pages for an admin', () => {
    open(signedIn({ role: 'ADMIN' }));
    const admin = nav().getByText('Admin').closest('details');
    expect(within(admin).getByText('Users')).toBeTruthy();
  });

  it('starts a map: sign up signed out, your map signed in', () => {
    const { unmount } = open();
    expect(screen.getByText('Start Your Free Map').closest('a').getAttribute('href')).toBe(SIGN_UP_PAGE_URL);
    unmount();
    open(signedIn());
    expect(screen.getByText('Open Your Travel Map').closest('a').getAttribute('href')).toBe(MAP_PAGE_URL);
  });

  // 24 Dec 2026: the turning globe, its destination cards and their photo dialog gone with the old top
  it('has no globe, destination cards or photo dialog', () => {
    open();
    expect(document.querySelector('canvas')).toBeNull();
    expect(document.querySelector('[data-destination]')).toBeNull();
    expect(document.querySelector('dialog')).toBeNull();
    expect(screen.queryByLabelText('Travel map features')).toBeNull();
  });

  // 29 Nov 2026, the user's wish: "get rid of the credits" (the list under the hero). The footer,
  // gone with it, came back on 21 Dec 2026 with the sections under the hero
  it('has no list of credits under the hero, and the site’s footer after the page', () => {
    open();
    expect(screen.queryByText('Photo credits')).toBeNull();
    const footer = document.querySelector('footer');
    expect(footer).not.toBeNull();
    expect(onlyMain().main.contains(footer)).toBe(false);
  });
});
