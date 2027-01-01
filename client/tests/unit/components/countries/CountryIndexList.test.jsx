import React from 'react';
import { describe, expect, it } from 'vitest';
import { render, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CountryIndexList from '@/components/countries/CountryIndexList';

// Jan–Mar good, Apr–Jun best, Jul–Aug avoid, Sep–Oct best, Nov–Dec good
const MONTHS = ['good', 'good', 'good', 'best', 'best', 'best', 'avoid', 'avoid', 'best', 'best', 'good', 'good'];

const page = (overrides) => ({ status: 'checked', summary: 'A summary.', months: MONTHS, ...overrides });

const PAGES = [
  page({ slug: 'peru', name: 'Peru', continent: 'South America', summary: 'Mountains and ruins.' }),
  page({ code: 'IT', slug: 'italy', name: 'Italy', continent: 'Europe', status: 'draft', ownName: { lang: 'it', name: 'Italia' } }),
  page({ slug: 'mexico', name: 'Mexico', continent: 'North America' }),
  page({ slug: 'france', name: 'France', continent: 'Europe' }),
];

const show = (pages = PAGES) =>
  render(
    <MemoryRouter>
      <CountryIndexList pages={pages} />
    </MemoryRouter>,
  );

describe('CountryIndexList', () => {
  it('gives each continent its own section, A to Z, with an id made from its name', () => {
    const { container } = show();
    const headings = [...container.querySelectorAll('h2')];
    expect(headings.map((h) => h.textContent)).toEqual(['Europe', 'North America', 'South America']);
    expect(headings.map((h) => h.id)).toEqual(['countries-europe', 'countries-north-america', 'countries-south-america']);
  });

  it('lists each continent’s countries as links to their guides, in the order given', () => {
    const { container } = show();
    const europe = container.querySelector('section[aria-labelledby="countries-europe"]');
    const links = [...europe.querySelectorAll('a')];
    expect(links.map((a) => a.textContent)).toEqual(['Italy', 'France']);
    expect(links.map((a) => a.getAttribute('href'))).toEqual(['/travel/europe/italy', '/travel/europe/france']);
  });

  // 19 Dec 2026, the user's wish: "get rid of the cards saying draft, i dont need to know that"
  it('never tags a guide as a draft', () => {
    const { container } = show();
    const items = container.querySelectorAll('section[aria-labelledby="countries-europe"] > ul > li');
    for (const item of items) expect(within(item).queryByText('Draft')).toBeNull();
  });

  // The same day, the user's wish: "a second line under the name with the name in the countries
  // language and character set"
  it('puts a country’s own name under its English one, in its language, only where it’s spelt otherwise', () => {
    const { container } = show();
    const [italy, france] = container.querySelectorAll('section[aria-labelledby="countries-europe"] > ul > li');
    const own = italy.querySelector('[data-own-name] bdi');
    expect(own.textContent).toBe('Italia');
    expect(own.getAttribute('lang')).toBe('it');
    // Under the name, outside its link
    expect(italy.querySelector('a').textContent).toBe('Italy');
    expect(france.querySelector('[data-own-name]')).toBeNull();
  });

  // The same day, the user's wishes: "a tiny bit" more style, then no white frame and no round
  // corners
  it('draws each poster tilted, with square corners, and its months under a dashed line', () => {
    const { container } = show();
    const item = container.querySelector('section[aria-labelledby="countries-europe"] > ul > li');
    expect(item.querySelector('[data-guide-poster]').className).toContain('-rotate-2');
    const poster = item.querySelector('[data-guide-poster] img');
    expect(poster.className).not.toMatch(/\brounded/);
    expect(poster.className).not.toContain('photo-white');
    const months = item.querySelector('[data-guide-card-months]');
    expect(months.className).toContain('border-dashed');
    expect(months.querySelector('ol')).toBeTruthy();
  });

  it('shows each country’s summary, a compact strip hidden from screen readers and its months in words', () => {
    const { container } = show();
    const peru = container.querySelector('section[aria-labelledby="countries-south-america"] li');
    expect(within(peru).getByText('Mountains and ruins.')).toBeTruthy();
    const strip = peru.querySelector('ol');
    expect(strip.getAttribute('aria-hidden')).toBe('true');
    expect(strip.querySelectorAll('li').length).toBe(12);
    expect(peru.textContent).toContain('Best: Apr–Jun, Sep–Oct');
    expect(peru.textContent).toContain('Avoid: Jul–Aug');
  });

  // 19 Dec 2026, the user's wish: "match the cool new style": headed on the page's ground, its
  // count over its name, a navy card per guide
  it('heads each continent on the page with its count of guides, and gives each guide a card', () => {
    const { container } = show();
    const europe = container.querySelector('section[aria-labelledby="countries-europe"]');
    expect(europe.querySelector('header').textContent).toBe('2 guidesEurope');
    expect(europe.querySelector('h2').className).toContain('text-ground-title');
    expect([...europe.querySelectorAll('[data-country-guide]')].map((card) => card.dataset.countryGuide)).toEqual(['italy', 'france']);
    expect(container.querySelector('section[aria-labelledby="countries-south-america"] header').textContent).toBe('1 guideSouth America');
  });

  it('draws nothing without pages', () => {
    const { container } = show([]);
    expect(container.innerHTML).toBe('');
  });
});
