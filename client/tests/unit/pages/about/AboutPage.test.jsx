import React from 'react';
import { describe, expect, it } from 'vitest';
import { waitFor } from '@testing-library/react';
import AboutPage from '@/pages/about/AboutPage';
import { ABOUT_PAGE_URL } from '@/utils/constants/routes';
import { UNDER_HERO_GAPS } from '@/components/common/PrintsHero';
import { headings, onlyMain, renderPage } from '../renderPage';

describe('AboutPage', () => {
  it('has one main, labelled by its h1 and described by its subtitle', () => {
    renderPage(<AboutPage />, { path: ABOUT_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('about-title');
    expect(main.getAttribute('aria-describedby')).toBe('about-subtitle');
    expect(document.getElementById('about-title').tagName).toBe('H1');
    expect(document.getElementById('about-subtitle')).toBeTruthy();
    expect(headings()).toHaveLength(1);
  });

  // 17 Dec 2026, the user's design: the bucket list's and FAQ's width, the top across the page
  // and the rest three quarters of it from lg, every part in order
  it('is as wide as the FAQ, its parts in order under the top', () => {
    renderPage(<AboutPage />, { path: ABOUT_PAGE_URL });
    const { main } = onlyMain();
    expect(main.className).toContain('max-w-[104rem]');
    expect(main.querySelector('[data-about-hero]').className).not.toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
    const content = main.querySelector('[data-about-content]');
    expect(content.className).toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
    // Its parts' spacing, which the daily landmark's shares (21 Dec 2026, the user's wish)
    expect(content.className).toContain(UNDER_HERO_GAPS);
    const order = [...content.children].map((part) => [...part.attributes].find((a) => a.name.startsWith('data-about-') || a.name === 'data-call-to-action')?.name);
    expect(order).toEqual([
      'data-about-story',
      'data-about-features',
      'data-about-groups',
      'data-about-plans',
      'data-about-steps',
      // The three prints under "How it works" (20 Dec 2026, the user's wish)
      'data-about-band-prints',
      'data-about-privacy',
      'data-about-who',
      'data-call-to-action',
    ]);
  });

  // The SEO playbook's R1: every word in the first render, so the pre-rendered page has it all
  it('has a good amount of words in its first render', () => {
    renderPage(<AboutPage />, { path: ABOUT_PAGE_URL });
    const words = onlyMain().main.textContent.trim().split(/\s+/).length;
    expect(words).toBeGreaterThan(900);
  });

  it('gives the page its title and canonical link, indexed', async () => {
    renderPage(<AboutPage />, { path: ABOUT_PAGE_URL });
    await waitFor(() => expect(document.title).toMatch(/About/i));
    expect(document.head.querySelector('link[rel="canonical"]').getAttribute('href')).toMatch(/\/about$/);
    expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toMatch(/^index/);
  });
});
