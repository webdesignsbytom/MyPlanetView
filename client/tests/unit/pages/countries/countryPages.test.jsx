import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { guideStampFoot } from '@/utils/countries/guideStamp';
import { waitFor } from '@testing-library/react';
import CountriesIndexPage from '@/pages/countries/CountriesIndexPage';
import CountryPage from '@/pages/countries/CountryPage';
import { loadCountryIndex, loadCountryPage } from '@/utils/countries/countryPages';
import { guideQuestions } from '@/utils/countries/countriesIndexWords';
import { headings, onlyMain, renderPage } from '../renderPage';

// The guides' partner cards and Travel Desk ask for the offers: none here
vi.mock('@/hooks/useOffers', () => ({ default: () => ({ offers: [], loading: false, error: null }) }));

// The real content, as the build loads it with the page (drafts too, as on the dev server)
describe('CountriesIndexPage', { timeout: 20000 }, () => {
  it('has one main, labelled by its h1 and described by its subtitle, and lists the guides', async () => {
    const pages = await loadCountryIndex();
    renderPage(<CountriesIndexPage pages={pages} />, { path: '/countries' });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('countries-title');
    expect(main.getAttribute('aria-describedby')).toBe('countries-subtitle');
    expect(headings()).toHaveLength(1);
    expect(document.getElementById('countries-title').tagName).toBe('H1');
    const france = [...main.querySelectorAll('a')].find((a) => a.getAttribute('href') === '/countries/france');
    expect(france).toBeTruthy();
  });

  // 19 Dec 2026, the user's wish: "match the cool new style and probably needs some more text
  // info to help with seo" (the SEO playbook's C10: a list page earns its place with words of its
  // own, in the first render, which is what's pre-rendered)
  it('in the new look: About’s top, what a guide tells you, the finder, the months’ key, the guides, the questions, the closing card', async () => {
    const pages = await loadCountryIndex();
    renderPage(<CountriesIndexPage pages={pages} />, { path: '/countries' });
    const { main } = onlyMain();
    const order = ['data-countries-hero', 'data-countries-contents', 'data-country-finder', 'data-countries-month-key', 'data-countries-continent', 'data-countries-questions', 'data-call-to-action'];
    const firsts = order.map((name) => main.querySelector(`[${name}]`));
    firsts.forEach((element, index) => expect(element, order[index]).toBeTruthy());
    firsts.slice(1).forEach((element, index) => expect(firsts[index].compareDocumentPosition(element) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy());
    expect(main.querySelector('[data-countries-content]').className).toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
    expect(main.querySelectorAll('[data-countries-print] img')).toHaveLength(3);
    // The banner back to the map, a compass on an old map (Nahanni until 20 Dec 2026)
    expect(main.querySelector('[data-call-to-action-photo="world-map"]')).toBeTruthy();

    // Its own words, whatever guides there are
    const own = ['[data-countries-hero]', '[data-countries-contents]', '[data-countries-month-key]', '[data-countries-questions]']
      .map((selector) => main.querySelector(selector).textContent)
      .join(' ');
    expect(own.split(/\s+/).filter(Boolean).length).toBeGreaterThan(450);
    // How many are published: the checked guides, never the drafts the dev server adds
    const checked = pages.filter((page) => page.status === 'checked').length;
    const which = guideQuestions({ published: checked }).items.find((item) => item.id === 'which').answer;
    expect(main.querySelector('[data-countries-question="which"]').textContent).toContain(which);
  });

  it('gives the index its title, canonical link and structured data', async () => {
    const pages = await loadCountryIndex();
    renderPage(<CountriesIndexPage pages={pages} />, { path: '/countries' });
    await waitFor(() => expect(document.head.querySelector('link[rel="canonical"]')?.getAttribute('href')).toMatch(/\/countries$/));
    expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('index,follow,max-image-preview:large');
    expect(document.querySelector('script[type="application/ld+json"]')).toBeTruthy();
  });
});

describe('CountryPage', { timeout: 20000 }, () => {
  it('has one main, labelled by the country’s h1 and described by its summary, with every section', async () => {
    const page = await loadCountryPage('france');
    renderPage(<CountryPage page={page} />, { path: '/countries/france' });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('country-title');
    expect(main.getAttribute('aria-describedby')).toBe('country-summary');
    expect(headings()).toHaveLength(1);
    expect(document.getElementById('country-title').textContent).toContain('France');
    expect(document.getElementById('country-overview-heading').textContent).toBe('Overview');
    page.overview.forEach((paragraph) => expect(main.textContent).toContain(paragraph));
    // The month strip, in words
    expect(main.querySelector('ol[aria-label*="month by month"]').querySelectorAll('li').length).toBe(12);
  });

  // 13 Dec 2026, the user's wish: "Germany - Deutschland". The build gives each guide its own
  // name (scripts/country-pages.mjs), only where it's spelt otherwise
  it('titles the guide in English and the country’s own name, from the page data', async () => {
    const germany = await loadCountryPage('germany');
    expect(germany.ownName).toEqual({ lang: 'de', name: 'Deutschland' });
    renderPage(<CountryPage page={germany} />, { path: '/countries/germany' });
    expect(document.getElementById('country-title').textContent).toBe('Germany – Deutschland');
    const japan = await loadCountryPage('japan');
    expect(japan.ownName).toEqual({ lang: 'ja', name: '日本' });
    const france = await loadCountryPage('france');
    expect(france.ownName).toBeNull();
  });

  // 19 Dec 2026, the guides' new look (the user's wish: "a cross between the about page and bucket
  // list page ... lots of text just laid out on the page")
  it('in the new look: the bucket list’s top, then the parts on the page, three quarters of its width, in order', async () => {
    const page = await loadCountryPage('france');
    renderPage(<CountryPage page={page} />, { path: '/countries/france' });
    const main = document.querySelector('main');
    expect(main.className).toContain('max-w-[104rem]');
    expect(main.querySelector('header[data-guide-hero] #country-title')).toBeTruthy();
    const content = main.querySelector('[data-guide-content]');
    expect(content.className).toContain('lg:w-[calc(100%-4rem)] xl:w-3/4');
    // Each part after the overview, to the facts, after a compass star (the user's report: the
    // parts ran together), but none under the phrases' table, before the landmarks (the user's wish)
    const parts = [...content.children].map((part) => part.getAttribute('aria-labelledby') ?? (part.hasAttribute('data-guide-divider') ? 'divider' : null));
    expect(parts).toEqual([
      'country-overview-heading',
      'divider',
      'country-when-heading',
      'divider',
      'country-culture-heading',
      'country-landmarks-heading',
      'divider',
      'country-facts-heading',
      'country-offers-heading',
      'country-start-heading',
    ]);
    // The overview's first paragraph opens with a large first letter, and the country's stamp
    // fills the room under its heading
    expect(content.querySelector('[data-guide-overview] p.text-lg').className).toContain('guide-dropcap');
    // the passport's own entry stamp, its greeting in the day's place, in red ink
    const stamp = content.querySelector('[data-guide-overview] [data-guide-aside] [data-guide-stamp] svg');
    expect(stamp.getAttribute('aria-hidden')).toBe('true');
    expect(stamp.getAttribute('class')).toContain('guide-stamp-ink');
    expect(stamp.querySelector('text').textContent).toBe('MY PLANET VIEW · ENTRY');
    expect(stamp.querySelector('[data-stamp-keep="place"]').textContent).toBe('FRANCE');
    expect(stamp.querySelector('[data-stamp-foot]').textContent).toBe(guideStampFoot('FR', page.stamp));
    expect(content.querySelector('[data-guide-divider]').getAttribute('aria-hidden')).toBe('true');
    // The closing banner is every banner back to the map's ticket (20 Dec 2026, the user's wish)
    expect(content.querySelector('[data-call-to-action-photo="world-map"]')).toBeTruthy();
  });

  it('in its top, the first landmark with a photo, credited', async () => {
    const page = await loadCountryPage('france');
    const featured = page.landmarks.find((landmark) => landmark.photo);
    renderPage(<CountryPage page={page} />, { path: '/countries/france' });
    expect(featured).toBeTruthy();
    expect(document.querySelector(`img[alt="${featured.name}, France"]`)).toBeTruthy();
  });

  it('a draft is never indexed; a checked guide is', async () => {
    const page = await loadCountryPage('france');
    const draft = renderPage(<CountryPage page={{ ...page, status: 'draft' }} />, { path: '/countries/france' });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]')?.getAttribute('content')).toBe('noindex,nofollow'));
    draft.unmount();
    renderPage(<CountryPage page={{ ...page, status: 'checked' }} />, { path: '/countries/france' });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]')?.getAttribute('content')).toBe('index,follow,max-image-preview:large'));
    expect(document.head.querySelector('link[rel="canonical"]').getAttribute('href')).toMatch(/\/countries\/france$/);
  });

  // Audit 2 (22 Dec 2026), E2: a published guide shares its own picture, a draft the site's
  it('shares its own poster picture once checked', async () => {
    const page = await loadCountryPage('france');
    const draft = renderPage(<CountryPage page={{ ...page, status: 'draft' }} />, { path: '/countries/france' });
    await waitFor(() => expect(document.head.querySelector('meta[property="og:image"]')?.getAttribute('content')).toMatch(/og-default\.jpg$/));
    draft.unmount();
    renderPage(<CountryPage page={{ ...page, status: 'checked' }} />, { path: '/countries/france' });
    await waitFor(() => expect(document.head.querySelector('meta[property="og:image"]')?.getAttribute('content')).toBe('https://myplanetview.me/brand/countries/france.jpg'));
    expect(document.head.querySelector('meta[name="twitter:image"]').getAttribute('content')).toBe('https://myplanetview.me/brand/countries/france.jpg');
    expect(document.head.querySelector('meta[property="og:image:alt"]').getAttribute('content')).toBe('Travel poster of France');
  });

  // The SEO review of 26 Dec 2026, section 2.3: a published guide is an article, dated the day it
  // was last checked, its headline the h1 as the build's checker (scripts/check-seo.mjs) reads it
  it('is shared and described as an article once checked, a draft claiming no dates', async () => {
    const page = await loadCountryPage('japan');
    const headMeta = (key) => document.head.querySelector(`meta[property="${key}"]`)?.getAttribute('content');
    const blocks = () => [...document.querySelectorAll('script[type="application/ld+json"]')].map((script) => JSON.parse(script.textContent));

    const draft = renderPage(<CountryPage page={{ ...page, status: 'draft' }} />, { path: '/countries/japan' });
    await waitFor(() => expect(headMeta('og:type')).toBe('website'));
    expect(headMeta('article:published_time')).toBeUndefined();
    expect(blocks().some((block) => block['@graph'] || block['@type'] === 'Article')).toBe(false);
    draft.unmount();

    renderPage(<CountryPage page={{ ...page, status: 'checked' }} />, { path: '/countries/japan' });
    await waitFor(() => expect(headMeta('og:type')).toBe('article'));
    const checked = new Date(page.lastChecked).toISOString();
    expect(headMeta('article:published_time')).toBe(checked);
    expect(headMeta('article:modified_time')).toBe(checked);
    const article = blocks().flatMap((block) => block['@graph'] ?? [block]).find((node) => node['@type'] === 'Article');
    const h1 = document.querySelector('h1').textContent.replace(/\s+/g, ' ').trim();
    expect(article.headline).toBe(h1);
    expect(h1).toBe('Japan – 日本');
    expect(article.datePublished).toBe(checked);
    expect(article.image).toBe('https://myplanetview.me/brand/countries/japan.jpg');
    expect(article.author.url).toBe('https://myplanetview.me/about#guide-writer');
  });
});
