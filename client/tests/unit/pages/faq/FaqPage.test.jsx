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
    expect(headings()).toEqual(['Frequently asked questions']);
  });

  it('shows every question', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    const text = document.querySelector('main').textContent;
    for (const { question } of faqsArray) expect(text).toContain(question);
  });

  it('has the pictures under the title, then the questions, then the call to action', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    const main = document.querySelector('main');
    const order = [...main.querySelectorAll('[data-faq-pictures], [data-faq-topics], [data-faq-group], [data-faq-cta]')].map(
      (el) => [...el.attributes].find((a) => a.name.startsWith('data-faq-')).name,
    );
    expect(order[0]).toBe('data-faq-pictures');
    expect(order[1]).toBe('data-faq-topics');
    expect(order.at(-1)).toBe('data-faq-cta');
    expect(order.filter((name) => name === 'data-faq-group')).toHaveLength(order.length - 3);
  });

  it('opens a question its address names', () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL, at: `${FAQ_PAGE_URL}#faq-cost` });
    expect(document.querySelector('#faq-cost-question').getAttribute('aria-expanded')).toBe('true');
  });

  it('marks the questions up as an FAQPage, the same ones as on the page', async () => {
    renderPage(<FaqPage />, { path: FAQ_PAGE_URL });
    await waitFor(() => expect(document.title).toMatch(/FAQ/));
    const schemas = [...document.querySelectorAll('script[type="application/ld+json"]')].map((s) => JSON.parse(s.textContent));
    const faq = schemas.find((s) => s['@type'] === 'FAQPage');
    expect(faq.mainEntity).toHaveLength(faqsArray.length);
    expect(faq.mainEntity[0].name).toBe(faqsArray[0].question);
  });
});
