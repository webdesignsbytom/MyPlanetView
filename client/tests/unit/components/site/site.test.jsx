import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import SiteHeader from '@/components/site/SiteHeader';
import SitePage from '@/components/site/SitePage';
import GlobeBackdrop from '@/components/site/GlobeBackdrop';
import { ABOUT_PAGE_URL, HOME_PAGE_URL, LOGIN_PAGE_URL } from '@/utils/constants/routes';
import { renderPage } from '../../pages/renderPage';

// The atlas look's page pieces (3 Dec 2026): the site's top bar (the home page's, which
// pages/home/HomePage.test.jsx tests further), the page shell and its globe backdrop
const nav = () => within(screen.getByRole('navigation', { name: 'Main' }));
const currentLinks = () => [...document.querySelectorAll('#site-nav a.current')].map((link) => link.textContent);

describe('SiteHeader', () => {
  it('marks the page you’re on, by its address', () => {
    renderPage(<SiteHeader />, { path: LOGIN_PAGE_URL });
    expect(document.querySelector('header').hasAttribute('data-site-bar')).toBe(true);
    expect(currentLinks()).toEqual(['Login']);
    expect(nav().getByText('Login').getAttribute('aria-current')).toBe('page');
    expect(nav().getByText('Home').getAttribute('aria-current')).toBeNull();
  });

  it('marks the page it is told to whatever the address (the home page’s draft)', () => {
    renderPage(<SiteHeader current={HOME_PAGE_URL} />, { path: '/dev/home' });
    expect(currentLinks()).toEqual(['Home']);
  });

  it('marks Home on the home page only, not on every page under it', () => {
    renderPage(<SiteHeader />, { path: ABOUT_PAGE_URL });
    expect(currentLinks()).toEqual(['About']);
  });
});

describe('SitePage', () => {
  it('has the bar, then the page’s one main with its props, over the globe', () => {
    renderPage(
      <SitePage mainProps={{ 'aria-labelledby': 'h' }}>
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
    expect(mains[0].querySelector('[data-globe-backdrop]').getAttribute('aria-hidden')).toBe('true');
  });

  it('leaves the globe out when told to', () => {
    renderPage(
      <SitePage backdrop={null}>
        <p>Body</p>
      </SitePage>,
    );
    expect(document.querySelector('[data-globe-backdrop]')).toBeNull();
  });
});

describe('GlobeBackdrop', () => {
  it('is a decorative globe, tilted as the Earth is, out of the pointer’s way', () => {
    const { container } = render(<GlobeBackdrop />);
    const backdrop = container.querySelector('[data-globe-backdrop]');
    expect(backdrop.getAttribute('aria-hidden')).toBe('true');
    expect(backdrop.className).toContain('pointer-events-none');
    expect(backdrop.querySelector('g').getAttribute('transform')).toBe('rotate(-23.4)');
    // the outline, six meridians and eleven parallels
    expect(backdrop.querySelectorAll('path').length).toBe(18);
  });
});
