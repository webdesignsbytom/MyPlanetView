import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import PricingPage from '@/pages/pricing/PricingPage';
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
import { PLANS } from '@/utils/constants/plans';
import { headings, onlyMain, renderPage } from '../renderPage';

// The community count (docs/API.md "Community counts") is asked for after the first render:
// none here, so the page tries no network
vi.mock('@/api/communityApi', () => ({ getCommunityCounts: () => Promise.resolve({ countriesColouredIn: null }) }));

// The founding members' price, asked for after the first render (none left here)
vi.mock('@/api/plansApi', () => ({
  getBilling: vi.fn(() => Promise.resolve({})),
  getFoundingOffer: vi.fn(() => Promise.resolve({ founding: { places: 500, left: 0, prices: {} } })),
  startTrial: vi.fn(),
}));

describe('PricingPage', () => {
  it('has one main, labelled by its h1', () => {
    renderPage(<PricingPage />, { path: PRICING_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('pricing-title');
    expect(main.getAttribute('aria-describedby')).toBe('pricing-subtitle');
    expect(headings()).toEqual(['Choose your travel plan']);
  });

  it('shows every plan by name, all in the first render', () => {
    renderPage(<PricingPage />, { path: PRICING_PAGE_URL });
    const text = document.querySelector('main').textContent;
    for (const plan of Object.values(PLANS)) expect(text).toContain(plan.name);
  });

  // 19 Dec 2026, the user's design and wish ("more explaining it so we have perfect seo"): its parts
  // in order, under the top, every one with its words in the first render
  it('lays its parts out in the design’s order, every word in the first render', () => {
    renderPage(<PricingPage />, { path: PRICING_PAGE_URL });
    const main = document.querySelector('main');
    expect(main.querySelector('[data-pricing-hero]')).not.toBeNull();
    const order = [...main.querySelectorAll('[data-pricing-content] h2')].map((h2) => h2.textContent);
    expect(order).toEqual([
      'The plans',
      'Compare the plans at a glance',
      'Which plan is right for you?',
      'Create extra maps',
      'A year of travel',
      'What every plan includes',
      'Questions about the plans',
      'Start mapping your world today',
    ]);
    // Three photos between the gifts and what every plan includes (20 Dec 2026, the user's wish)
    const content = [...main.querySelector('[data-pricing-content]').children];
    const band = content.findIndex((part) => part.hasAttribute('data-pricing-band-prints'));
    expect(content[band - 1].querySelector('[data-pricing-gifts]')).not.toBeNull();
    expect(content[band + 1].querySelector('h2').textContent).toBe('What every plan includes');
    // Enough words of its own for search engines and people deciding
    const words = main.textContent.split(/\s+/).filter(Boolean).length;
    expect(words).toBeGreaterThan(1500);
    // The site's words have no dashes
    expect(main.textContent).not.toMatch(/[—–]/);
  });

  it('is indexed, with the pricing structured data', async () => {
    renderPage(<PricingPage />, { path: PRICING_PAGE_URL });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('index,follow,max-image-preview:large'));
    expect(document.querySelectorAll('script[type="application/ld+json"]').length).toBeGreaterThan(0);
  });
});
