import React from 'react';
import { describe, expect, it } from 'vitest';
import { waitFor } from '@testing-library/react';
import FaqPage from '@/pages/faq/FaqPage';
import { FAQ_PAGE_URL } from '@/utils/constants/routes';
import { faqsArray } from '@/utils/data/faqData';
import { headings, onlyMain, renderPage } from '../renderPage';

describe('FaqPage', () => {
  it('has one main, labelled by its h1', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('faq-title');
    expect(main.getAttribute('aria-describedby')).toBe('faq-subtitle');
    expect(headings()).toEqual(['My Planet View FAQ']);
  });

  // 17 Dec 2026, the user's design: as wide as the bucket list's page
  it('is as wide as the bucket list page', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    const main = document.querySelector('main');
    expect(main.className).toContain('max-w-[104rem]');
    // The hero as wide as the page, what's under it three quarters of that from lg, as the bucket list's
    expect(main.querySelector('[data-faq-hero]').className).not.toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
    expect(main.querySelector('[data-faq-topics]').parentElement.className).toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
    expect(main.querySelector('[data-faq-cta]').className).toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
  });

  it('shows every question', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    const text = document.querySelector('main').textContent;
    for (const { question } of faqsArray) expect(text).toContain(question);
  });

  it('has its top, then the topics, the questions and “Still have a question?”, then the call to action', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    const main = document.querySelector('main');
    const order = [...main.querySelectorAll('[data-faq-hero], [data-faq-topics], [data-faq-group], [data-faq-contact], [data-faq-cta]')].map(
      (el) => [...el.attributes].find((a) => a.name.startsWith('data-faq-')).name,
    );
    expect(order.slice(0, 2)).toEqual(['data-faq-hero', 'data-faq-topics']);
    expect(order.slice(-2)).toEqual(['data-faq-contact', 'data-faq-cta']);
    expect(order.filter((name) => name === 'data-faq-group')).toHaveLength(order.length - 4);
  });

  it('opens a question its address names', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL, at: `${FAQ_PAGE_URL}#faq-cost` });
    expect(document.querySelector('#faq-cost-question').getAttribute('aria-expanded')).toBe('true');
  });

  it('marks the questions up as an FAQPage, the same ones as on the page', async () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    // Its title says what the answers cover, not "FAQ" alone (the SEO review of 26 Dec 2026, 5)
    await waitFor(() => expect(document.title).toBe('FAQ: privacy, sharing, photos and plans | My Planet View'));
    const schemas = [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => JSON.parse(s.textContent));
    const faq = schemas.find((s) => s['@type'] === 'FAQPage');
    expect(faq.mainEntity).toHaveLength(faqsArray.length);
    expect(faq.mainEntity[0].name).toBe(faqsArray[0].question);
  });
});
