import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen, within } from '@testing-library/react';
import SiteHeader from '@/components/site/SiteHeader';
import SitePage from '@/components/site/SitePage';
import TornCorners from '@/components/site/TornCorners';
import { useAtlasDocument, useAtlasLook } from '@/components/site/siteLook';
import { ABOUT_PAGE_URL, ADMIN_OFFERS_PAGE_URL, ADMIN_PAGE_URL, HOME_PAGE_URL, LOGIN_PAGE_URL } from '@/utils/constants/routes';
import { renderPage, signedIn } from '../../pages/renderPage';

// The atlas look's page pieces (3 Dec 2026): the site's top bar (the home page's, which
// pages/home/HomePage.test.jsx tests further), the page shell and the login page's torn photos
const nav = () => within(screen.getByRole('navigation', { name: 'Main' }));
// A way on in the menu by its words (each in its own span, nav-words, 20 Dec 2026)
const item = (words) => nav().getByText(words).closest('a, button, summary');
const currentLinks = () => [...document.querySelectorAll('#site-nav a.current')].map((link) => link.textContent);

describe('SiteHeader', () => {
  it('marks the page you’re on, by its address', () => {
    renderPage(<SiteHeader />, { path: LOGIN_PAGE_URL });
    expect(document.querySelector('header').hasAttribute('data-site-bar')).toBe(true);
    expect(currentLinks()).toEqual(['Login']);
    expect(item('Login').getAttribute('aria-current')).toBe('page');
    expect(item('Home').getAttribute('aria-current')).toBeNull();
  });

  it('marks the page it is told to whatever the address (the home page’s draft)', () => {
    renderPage(<SiteHeader current={HOME_PAGE_URL} />, { path: '/dev/home' });
    expect(currentLinks()).toEqual(['Home']);
  });

  it('marks Home on the home page only, not on every page under it', () => {
    renderPage(<SiteHeader />, { path: ABOUT_PAGE_URL });
    expect(currentLinks()).toEqual(['About']);
  });

  // 17 Dec 2026, the user's report: on Travel Offers the menu lit up Dashboard too, as every
  // admin page's address starts with /admin
  it('marks only the admin page you’re on, the Dashboard only at /admin itself', () => {
    const admin = signedIn({ role: 'ADMIN' });
    const { unmount } = renderPage(<SiteHeader />, { path: ADMIN_OFFERS_PAGE_URL, auth: admin });
    expect(currentLinks()).toEqual(['Travel Offers']);
    unmount();
    renderPage(<SiteHeader />, { path: ADMIN_PAGE_URL, auth: admin });
    expect(currentLinks()).toEqual(['Dashboard']);
  });
});

// 19 Dec 2026, the user's wishes: the name "a rectangular stamp. A fancy ish one. Like a
// rectangular version of the one on the contact page", and the menu "like the selectors on the
// account page. And the box should be like our standard containers"
describe('SiteHeader’s stamp and menu', () => {
  // 21 Dec 2026, the user's pick from the design lab's "The bar's name": "Round seal and the name",
  // in place of the rectangular stamp
  it('draws the name as a round seal beside the name and “Travel map”, the link named for screen readers', () => {
    renderPage(<SiteHeader />, { path: ABOUT_PAGE_URL });
    const link = document.querySelector('[data-site-bar] a.wordmark');
    expect(link.getAttribute('aria-label')).toBe('My Planet View homepage');
    expect(link.querySelector('[data-site-stamp]')).toBeNull();
    const name = link.querySelector('[data-site-name]');
    expect(name.getAttribute('aria-hidden')).toBe('true');
    // The seal: two rings and a compass star
    const seal = name.querySelector('svg[data-site-seal]');
    expect(seal.querySelectorAll('circle')).toHaveLength(2);
    expect(seal.querySelectorAll('path')).toHaveLength(1);
    // Then the name over "Travel map"
    expect(name.querySelector('.site-name-title').textContent).toBe('My Planet View');
    expect(name.querySelector('.site-name-kicker').textContent).toBe('Travel map');
  });

  // 21 Dec 2026, the user's wish: the bar more in the site's theme, drawn as a ticket with a
  // flight path between the name's stub and the links (styles/siteBar.css)
  it('puts a flight path with a plane between the name and the links, hidden from screen readers', () => {
    renderPage(<SiteHeader />, { path: ABOUT_PAGE_URL });
    const bar = document.querySelector('[data-site-bar]');
    const route = bar.querySelector('[data-bar-route]');
    expect(route.getAttribute('aria-hidden')).toBe('true');
    expect(route.textContent).toBe('');
    expect(route.querySelector('svg')).toBeTruthy();
    // Two diamonds on it, the stops made on the way (21 Dec 2026, the user's wish)
    expect(route.querySelectorAll('[data-bar-stop]')).toHaveLength(2);
    // After the name, before the menu button and the links
    expect(route.previousElementSibling.classList.contains('wordmark')).toBe(true);
    expect(route.nextElementSibling.classList.contains('menu-toggle')).toBe(true);
  });

  it('gives each way on in the menu its icon in a ring and an arrow, its words its own', () => {
    renderPage(<SiteHeader />, { path: ABOUT_PAGE_URL, auth: signedIn({ role: 'ADMIN' }) });
    const links = [...document.querySelectorAll('#site-nav > ul > li > a')];
    expect(links.length).toBeGreaterThan(5);
    for (const link of links) {
      expect(link.querySelector('.nav-icon svg')).toBeTruthy();
      expect(link.querySelector('.nav-icon').getAttribute('aria-hidden')).toBe('true');
      expect(link.lastElementChild.getAttribute('class')).toBe('nav-arrow');
      // Named by its words alone, which are in a span of their own between the icon and the arrow
      // (20 Dec 2026: so the menu centres their capitals as it does the icons)
      expect(link.textContent.trim()).toBe(link.textContent);
      expect(link.querySelector('.nav-words').textContent).toBe(link.textContent);
    }
    expect(item('About').getAttribute('aria-current')).toBe('page');
    // Admin's pill has its icon; its pages under it have none
    const summary = document.querySelector('#site-nav summary');
    expect(summary.querySelector('.nav-icon svg')).toBeTruthy();
    for (const page of document.querySelectorAll('#site-nav details ul a')) expect(page.querySelector('.nav-icon')).toBeNull();
    const logout = item('Logout');
    expect(logout.querySelector('.nav-icon svg')).toBeTruthy();
    // Logout goes nowhere, so no arrow (20 Dec 2026, the user's wish)
    expect(logout.querySelector('.nav-arrow')).toBeNull();
  });

  // 20 Dec 2026, the user's wish: "i want the menu button like the selected button in the menu.
  // and i dont want it to say menu or close. i want a burger icon and a cross icon"
  it('opens the menu with a burger and shuts it with a cross, no words, named Menu', () => {
    renderPage(<SiteHeader />, { path: ABOUT_PAGE_URL });
    const toggle = document.querySelector('[data-site-bar] .menu-toggle');
    expect(screen.getByRole('button', { name: 'Menu' })).toBe(toggle);
    expect(toggle.textContent).toBe('');
    expect(toggle.getAttribute('aria-expanded')).toBe('false');
    expect(toggle.getAttribute('data-menu-icon')).toBe('burger');
    expect(toggle.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
    fireEvent.click(toggle);
    expect(toggle.getAttribute('aria-expanded')).toBe('true');
    expect(toggle.getAttribute('data-menu-icon')).toBe('cross');
    expect(toggle.textContent).toBe('');
    expect(document.getElementById('site-nav').hasAttribute('data-open')).toBe(true);
    fireEvent.click(toggle);
    expect(toggle.getAttribute('data-menu-icon')).toBe('burger');
    expect(document.getElementById('site-nav').hasAttribute('data-open')).toBe(false);
  });
});

describe('SitePage', () => {
  it('has the bar, then the page’s one main with its props, over its backdrop', () => {
    renderPage(
      <SitePage mainProps={{ 'aria-labelledby': 'h' }} backdrop={<TornCorners />}>
        <h1 id='h'>Welcome back</h1>
      </SitePage>,
      { path: LOGIN_PAGE_URL },
    );
    const mains = document.querySelectorAll('main');
    expect(mains.length).toBe(1);
    expect(mains[0].id).toBe('main-content');
    expect(mains[0].getAttribute('tabindex')).toBe('-1');
    expect(mains[0].getAttribute('aria-labelledby')).toBe('h');
    const page = mains[0].closest('[data-site-page]');
    expect(page.className).toContain('atlas-page');
    // the bar first, then the main
    expect(page.firstElementChild.hasAttribute('data-site-bar')).toBe(true);
    expect(mains[0].firstElementChild.hasAttribute('data-torn-corners')).toBe(true);
  });

  // 17 Dec 2026, the user's wish: one look for light mode (the cream paper, navy cards) and one
  // for dark (the navy leather, cream cards), by the device's setting in the stylesheet, so a
  // page has no ground of its own to choose; <html> is marked while one shows, for its dialogs
  it('has no ground of its own, and marks <html> as a site page while it’s open', () => {
    const { unmount } = renderPage(
      <SitePage>
        <p>Body</p>
      </SitePage>,
    );
    const page = document.querySelector('[data-site-page]');
    expect(page.hasAttribute('data-ground')).toBe(false);
    expect(page.className).toContain('atlas-page');
    expect(document.documentElement.dataset.sitePages).toBe('');
    unmount();
    expect(document.documentElement.dataset.sitePages).toBeUndefined();
  });

  it('has no backdrop unless given one', () => {
    renderPage(
      <SitePage>
        <p>Body</p>
      </SitePage>,
    );
    expect(document.querySelector('main').firstElementChild.tagName).toBe('P');
  });

  it('centres one card, with no footer, by default', () => {
    renderPage(
      <SitePage>
        <p>Body</p>
      </SitePage>,
    );
    expect(document.querySelector('main').className).toContain('justify-items-center');
    expect(document.querySelector('footer')).toBeNull();
  });

  // 20 Dec 2026, the user's report: the error screens' card sat at the top on a phone
  it('puts one card in the middle of its room on every screen with the middle layout', () => {
    renderPage(
      <SitePage layout='middle'>
        <p>Body</p>
      </SitePage>,
    );
    const classes = document.querySelector('main').className.split(/\s+/);
    expect(classes).toContain('place-items-center');
    expect(classes.some((name) => name === 'items-start' || name.endsWith(':items-center'))).toBe(false);
  });

  it('lays out a column of cards, and adds the atlas look’s footer when asked', { timeout: 20000 }, () => {
    renderPage(
      <SitePage layout='column' footer>
        <p>Body</p>
      </SitePage>,
    );
    expect(document.querySelector('main').className).toContain('max-w-6xl');
    expect(document.querySelector('footer[data-atlas-footer]')).toBeTruthy();
  });

  it('tells what it holds that it’s in the atlas look, and marks <html> while it’s open', () => {
    const Look = () => <p data-look={useAtlasLook() ? 'atlas' : 'poster'} />;
    const { unmount } = renderPage(
      <SitePage>
        <Look />
      </SitePage>,
    );
    expect(document.querySelector('[data-look]').getAttribute('data-look')).toBe('atlas');
    expect(document.documentElement.dataset.siteLook).toBe('atlas');
    unmount();
    expect(document.documentElement.dataset.siteLook).toBeUndefined();
  });
});

describe('useAtlasDocument', () => {
  // The map page's loading screen goes while the map page under it stays (4 Dec 2026)
  it('keeps <html> marked until the last one using it goes', () => {
    const Marker = () => {
      useAtlasDocument();
      return null;
    };
    const first = render(<Marker />);
    const second = render(<Marker />);
    first.unmount();
    expect(document.documentElement.dataset.siteLook).toBe('atlas');
    second.unmount();
    expect(document.documentElement.dataset.siteLook).toBeUndefined();
  });
});

describe('useAtlasLook', () => {
  it('is false outside an atlas page', () => {
    const Look = () => <p data-look={useAtlasLook() ? 'atlas' : 'poster'} />;
    render(<Look />);
    expect(document.querySelector('[data-look]').getAttribute('data-look')).toBe('poster');
    expect(document.documentElement.dataset.siteLook).toBeUndefined();
  });
});

describe('TornCorners', () => {
  it('is two decorative photos, bottom left and top right, behind the page and out of the pointer’s way', () => {
    const { container } = render(<TornCorners />);
    const corners = container.querySelector('[data-torn-corners]');
    expect(corners.getAttribute('aria-hidden')).toBe('true');
    expect(corners.className).toContain('pointer-events-none');
    expect(corners.className).toContain('-z-10');
    const images = [...corners.querySelectorAll('img')];
    expect(images.map((img) => img.dataset.tornCorner)).toEqual(['left', 'right']);
    expect(images[0].className).toContain('bottom-0 left-0');
    expect(images[1].className).toContain('right-0 top-0');
    for (const img of images) {
      expect(img.getAttribute('alt')).toBe('');
      expect(img.getAttribute('loading')).toBe('lazy');
      // an AVIF first, the WebP for the rest
      expect(img.parentElement.querySelector('source').getAttribute('type')).toBe('image/avif');
    }
  });

  it('shows only from lg, as on a narrower screen the card covers the corners', () => {
    const { container } = render(<TornCorners />);
    const corners = container.querySelector('[data-torn-corners]');
    expect(corners.className).toContain('hidden');
    expect(corners.className).toContain('lg:block');
  });
});
