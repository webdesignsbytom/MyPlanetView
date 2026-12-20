import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, waitFor } from '@testing-library/react';
import Error404 from '@/pages/error/Error404';
import { CONTACT_PAGE_URL, FAQ_PAGE_URL, HOME_PAGE_URL } from '@/utils/constants/routes';
import { elsewhere, headings, onlyMain, renderPage } from '../renderPage';

describe('Error404', () => {
  it('has one main, labelled by its h1 and described by its words', () => {
    renderPage(<Error404 />, { path: '/not-a-page' });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('error-404-heading');
    expect(main.getAttribute('aria-describedby')).toBe('error-404-subtitle');
    expect(headings()).toEqual(['Wrong gate']);
    expect(document.getElementById('error-404-subtitle').textContent).toBe('This page has gone missing in transit.');
  });

  // 19 Dec 2026, the user's wish: in the look of the map's "can't be opened" screens
  it('is one atlas card: "Error 404" over the heading and its gold swash', () => {
    renderPage(<Error404 />, { path: '/not-a-page' });
    const card = document.querySelector('main [data-not-found]');
    expect(card.classList.contains('atlas-card')).toBe(true);
    expect(card.textContent).toContain('My Planet View · Error 404');
    const heading = card.querySelector('h1');
    expect(heading.nextElementSibling.hasAttribute('data-gold-swash')).toBe(true);
  });

  // 20 Dec 2026: on a tall screen it sat at the top with the room below it
  it('puts its card in the middle of the room between the bar and the footer', () => {
    renderPage(<Error404 />, { path: '/not-a-page' });
    expect(document.querySelector('main').className.split(/\s+/)).toContain('place-items-center');
  });

  it('draws gate 404 stamped "No such gate", hidden from screen readers and navy in both modes', () => {
    renderPage(<Error404 />, { path: '/not-a-page' });
    const sign = document.querySelector('[data-gate-sign]');
    expect(sign.getAttribute('aria-hidden')).toBe('true');
    expect(sign.hasAttribute('data-keep-navy')).toBe(true);
    expect(sign.querySelector('[data-gate-number]').textContent).toBe('Gate404');
    expect(sign.querySelector('[data-gate-stamp]').textContent).toBe('No such gate');
  });

  it('offers the three ways back, the home page first', () => {
    renderPage(<Error404 />, { path: '/not-a-page' });
    const links = [...document.querySelector('nav[aria-label="Ways back"]').querySelectorAll('a')];
    expect(links.map((a) => a.getAttribute('href'))).toEqual([HOME_PAGE_URL, FAQ_PAGE_URL, CONTACT_PAGE_URL]);
    expect(links.map((a) => a.textContent.trim())).toEqual(['Back to the home page', 'Read the FAQ', 'Contact us']);
    expect(links[0].classList.contains('btn-atlas')).toBe(true);
    expect(links.slice(1).every((a) => a.classList.contains('btn-paper'))).toBe(true);
  });

  it('the FAQ link goes there', () => {
    renderPage(<Error404 />, { path: '/not-a-page' });
    const faq = [...document.querySelectorAll('nav[aria-label="Ways back"] a')].find((a) => a.textContent.includes('FAQ'));
    fireEvent.click(faq);
    expect(elsewhere().getAttribute('data-elsewhere')).toBe(FAQ_PAGE_URL);
  });

  it('has no picture any more, and is never indexed', async () => {
    renderPage(<Error404 />, { path: '/not-a-page' });
    expect(document.querySelector('main img')).toBeNull();
    await waitFor(() => {
      const robots = [...document.head.querySelectorAll('meta[name="robots"]')].map((m) => m.getAttribute('content'));
      expect(robots.every((content) => content.replace(/\s/g, '') === 'noindex,nofollow')).toBe(true);
    });
  });
});
