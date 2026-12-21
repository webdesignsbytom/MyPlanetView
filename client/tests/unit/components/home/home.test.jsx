import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import HomeCreditLinks from '@/components/home/HomeCreditLinks';
import HomeHeroPicture from '@/components/home/HomeHeroPicture';
import HomeView from '@/components/home/HomeView';
import { onlyMain, renderPage } from '../../pages/renderPage';

// The community count (docs/API.md "Community counts") is asked for after the first render:
// none here, so the page tries no network
vi.mock('@/api/communityApi', () => ({ getCommunityCounts: () => Promise.resolve({ countriesColouredIn: null }) }));
// The founding members' offer over the plans (components/home/HomePlans.jsx), asked after the first
// render: none here
vi.mock('@/api/plansApi', () => ({ getFoundingOffer: () => Promise.resolve({ founding: null }) }));

describe('HomeHeroPicture', () => {
  it('draws the home page’s picture, AVIF first, and preloads it', () => {
    const { container } = renderPage(<HomeHeroPicture />);
    const img = container.querySelector('img');
    expect(img.getAttribute('data-hero-picture')).toBe('home');
    expect(img.getAttribute('width')).toBe('1683');
    expect(img.getAttribute('height')).toBe('935');
    expect(container.querySelector('source').getAttribute('type')).toBe('image/avif');
    expect(document.head.querySelectorAll('link[rel="preload"][as="image"]')).toHaveLength(1);
  });

  it('shows another picture instead when given one, not preloaded (the dev page’s)', () => {
    const { container } = renderPage(<HomeHeroPicture picture={{ id: 'picture-03', src: '/picture-03.webp' }} />);
    const img = container.querySelector('img');
    expect(img.getAttribute('data-hero-picture')).toBe('picture-03');
    expect(img.getAttribute('src')).toBe('/picture-03.webp');
    expect(img.getAttribute('alt')).toBe('');
    expect(container.querySelector('picture')).toBeNull();
    expect(document.head.querySelector('link[rel="preload"][as="image"]')).toBeNull();
  });
});

describe('HomeView', () => {
  // Since 21 Dec 2026 everything is in the one main: the hero, then what it's given (the dev
  // page's picker), then the sections under the hero, then the footer outside it
  it('puts what it is given under the hero, before the sections', () => {
    const { container } = renderPage(
      <HomeView picture={{ id: 'picture-03', src: '/picture-03.webp' }}>
        <section data-under-hero=''>Pictures to try</section>
      </HomeView>,
    );
    const { main } = onlyMain(container);
    const under = container.querySelector('[data-under-hero]');
    const hero = main.querySelector('.hero');
    expect(main.contains(under)).toBe(true);
    expect(hero.nextElementSibling).toBe(under);
    expect(under.nextElementSibling).toBe(main.querySelector('[data-home-sections]'));
    expect(main.contains(container.querySelector('footer'))).toBe(false);
    expect(main.querySelector('[data-hero-picture]').getAttribute('data-hero-picture')).toBe('picture-03');
    expect(container.querySelector('[data-home-page]')).toBeTruthy();
  });
});

describe('HomeCreditLinks', () => {
  it('links the author to the picture’s page and the licence to its text', () => {
    const credit = { author: 'Ann', licence: 'CC BY 2.0', licenceUrl: 'https://creativecommons.org/licenses/by/2.0/', source: 'https://example.com/file' };
    const { container } = renderPage(<HomeCreditLinks credit={credit} />);
    expect(container.textContent).toBe('Ann, CC BY 2.0');
    expect([...container.querySelectorAll('a')].map((a) => [a.textContent, a.getAttribute('href')])).toEqual([
      ['Ann', 'https://example.com/file'],
      ['CC BY 2.0', 'https://creativecommons.org/licenses/by/2.0/'],
    ]);
  });
});
