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

// The home page (29 Nov 2026, the user's wish: the draft at /dev/home with its picture 19 made the
// real one). jsdom loads no pictures, so the globe is never drawn here: the page's bar, cards and
// dialog still work (the e2e test, home.spec.js, sees the globe)
const open = (auth = authValue()) => renderPage(<HomePage />, { path: HOME_PAGE_URL, auth });
const cardIds = () => [...document.querySelectorAll('[data-destination]')].map((card) => card.getAttribute('data-destination'));
const dialog = () => document.querySelector('dialog');
const isOpen = () => dialog().hasAttribute('open');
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
    expect(headings()).toEqual(['Picture Your Travel']);
    expect(main.textContent).toContain('Map · Collect · Plan · Share');
    expect(main.textContent).toContain('One map for a lifetime of travel: every country, photo and trip, kept private.');
  });

  it('uses the full home title and its structured data, indexed', async () => {
    open();
    await waitFor(() => expect(document.title).toMatch(/Your Private Travel Map and Photos/));
    expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('index,follow');
    // Two schemas: the home page and the website
    expect(document.querySelectorAll('script[type="application/ld+json"]').length).toBeGreaterThanOrEqual(2);
  });

  it('draws the travel collage (picture 19) behind the hero, decorative, preloaded and fetched first', () => {
    open();
    const main = onlyMain().main;
    const img = main.querySelector('[data-hero-picture]');
    expect(img.getAttribute('data-hero-picture')).toBe('home');
    expect(img.getAttribute('alt')).toBe('');
    expect(img.getAttribute('src')).toMatch(/hero-1683\.webp/);
    expect(img.getAttribute('fetchpriority')).toBe('high');
    expect(img.closest('picture').querySelector('source').getAttribute('type')).toBe('image/avif');
    expect(img.closest('picture').querySelector('source').getAttribute('srcset')).toMatch(/hero-1683\.avif/);
    const preload = document.head.querySelector('link[rel="preload"][as="image"]');
    expect(preload.getAttribute('href')).toMatch(/hero-1683\.avif/);
    expect(preload.getAttribute('type')).toBe('image/avif');
    // The dev page's picker of other pictures isn't on the real page
    expect(document.querySelector('[data-background-picker]')).toBeNull();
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
    expect(screen.getByText('Start Your Travel Map').closest('a').getAttribute('href')).toBe(SIGN_UP_PAGE_URL);
    unmount();
    open(signedIn());
    expect(screen.getByText('Open Your Travel Map').closest('a').getAttribute('href')).toBe(MAP_PAGE_URL);
  });

  it('shows the features, three destination cards and no pause button', () => {
    open();
    const lede = screen.getByText('One map for a lifetime of travel: every country, photo and trip, kept private.');
    expect(lede.previousElementSibling.textContent).toBe('Map · Collect · Plan · Share');
    const features = screen.getByLabelText('Travel map features');
    expect([...features.querySelectorAll('li')].map((item) => item.textContent)).toEqual([
      'BuildYour Map',
      'AddYour Photos',
      'PlanYour Trips',
      'Take OnChallenges',
    ]);
    expect(cardIds()).toEqual(['392', '764', '036']);
    expect(screen.queryByLabelText(/rotation/)).toBeNull();
  });

  it('opens a destination from its card, its photo credited, and closes it', () => {
    open();
    expect(isOpen()).toBe(false);
    fireEvent.click(document.querySelector('[data-destination="392"]'));
    expect(isOpen()).toBe(true);
    const box = within(dialog());
    expect(box.getByRole('heading', { level: 2 }).textContent).toBe('Japan');
    expect(box.getByRole('heading', { level: 3 }).textContent).toBe('Mount Fuji');
    expect(box.getByText('A solitary volcanic peak above Honshu.')).toBeTruthy();
    expect(box.getByAltText('Mount Fuji')).toBeTruthy();
    const credit = dialog().querySelector('[data-photo-credit]');
    expect(credit.textContent).toBe('Photo: Suicasmo, CC BY-SA 4.0');
    expect([...credit.querySelectorAll('a')].map((a) => a.getAttribute('href'))).toEqual([
      'https://commons.wikimedia.org/wiki/File:View_of_Mount_Fuji_from_%C5%8Cwakudani_20211202.jpg',
      'https://creativecommons.org/licenses/by-sa/4.0/',
    ]);
    fireEvent.click(box.getByLabelText('Close'));
    expect(isOpen()).toBe(false);
  });


  // 29 Nov 2026, the user's wish: "get rid of the credits" (the list under the hero)
  it('has no list of credits under the hero', () => {
    open();
    expect(screen.queryByText('Photo credits')).toBeNull();
    expect(screen.queryByRole('contentinfo')).toBeNull();
  });
});
