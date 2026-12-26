import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, waitFor } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import { MemoryRouter } from 'react-router-dom';
import CountryFinder from '@/components/countries/CountryFinder';

const GOOD = Array(12).fill('good');
// At their best in January, good the rest of the year
const BEST_IN_JANUARY = ['best', ...Array(11).fill('good')];
// To be avoided in January
const AVOID_JANUARY = ['avoid', ...Array(11).fill('best')];

const page = (slug, name, continent, months) => ({ slug, name, continent, months, status: 'checked', summary: `${name} in brief.` });

const PAGES = [
  page('france', 'France', 'Europe', BEST_IN_JANUARY),
  page('finland', 'Finland', 'Europe', AVOID_JANUARY),
  page('japan', 'Japan', 'Asia', GOOD),
  page('peru', 'Peru', 'South America', BEST_IN_JANUARY),
];

const finder = (pages = PAGES) => (
  <MemoryRouter>
    <CountryFinder pages={pages} />
  </MemoryRouter>
);

const show = (pages) => render(finder(pages));
const links = (container) => [...container.querySelectorAll('section[aria-labelledby^="countries-"] li a')].map((a) => a.textContent);
const continents = (container) => [...container.querySelectorAll('h2')].map((h) => h.textContent).filter((text) => text !== 'Find a country');
const count = (container) => container.querySelector('[data-country-finder-count]').textContent;
const letter = (container, value) => container.querySelector(`[data-letter="${value}"]`);

describe('CountryFinder', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] });
    vi.setSystemTime(new Date('2027-01-15T12:00:00'));
  });
  afterEach(() => {
    vi.useRealTimers();
  });

  it('lists every guide to start with, under a search that names this month', () => {
    const { container, getByLabelText, getByRole } = show();
    expect(getByRole('search', { name: 'Find a country guide' })).toBeTruthy();
    expect(links(container)).toEqual(['Japan', 'France', 'Finland', 'Peru']);
    expect(count(container)).toBe('Showing all 4 countries');
    expect(getByLabelText('Any month').checked).toBe(true);
    expect(getByLabelText('Good to visit in January').disabled).toBe(false);
    expect(getByLabelText('At their best in January').disabled).toBe(false);
    expect(letter(container, 'all').getAttribute('aria-pressed')).toBe('true');
  });

  it('is drawn at build with every guide and the month’s choices waiting for the browser', () => {
    const html = renderToString(finder());
    for (const name of ['France', 'Finland', 'Japan', 'Peru']) expect(html).toContain(`>${name}</a>`);
    expect(html).toContain('Good to visit this month');
    expect(html).toContain('At their best this month');
    expect(html).not.toContain('January');
    const drawn = document.createElement('div');
    drawn.innerHTML = html;
    const radios = [...drawn.querySelectorAll('input[name="country-finder-when"]')];
    expect(radios.map((radio) => [radio.value, radio.disabled])).toEqual([
      ['any', false],
      ['good', true],
      ['best', true],
    ]);
  });

  it('finds guides by name, dropping the continents left with none', async () => {
    const { container, getByLabelText } = show();
    fireEvent.change(getByLabelText('Search by name'), { target: { value: 'fin' } });
    await waitFor(() => expect(links(container)).toEqual(['Finland']));
    expect(continents(container)).toEqual(['Europe']);
    expect(count(container)).toBe('Showing 1 of 4 countries');
  });

  it('picks guides by their first letter, with the letters no guide starts with turned off', async () => {
    const { container } = show();
    // From lg two rows, All and A to M over N to Z (24 Dec 2026, the user's wish: in one row the
    // wide letters ran out of their buttons)
    expect(letter(container, 'A').parentElement.className).toContain('lg:grid-cols-[repeat(14,minmax(0,1fr))]');
    expect(letter(container, 'B').disabled).toBe(true);
    expect(letter(container, 'J').disabled).toBe(false);
    fireEvent.click(letter(container, 'F'));
    expect(letter(container, 'F').getAttribute('aria-pressed')).toBe('true');
    expect(letter(container, 'all').getAttribute('aria-pressed')).toBe('false');
    expect(links(container)).toEqual(['France', 'Finland']);
    // Pressed again, it lets go
    fireEvent.click(letter(container, 'F'));
    expect(links(container)).toEqual(['Japan', 'France', 'Finland', 'Peru']);
  });

  // 21 Dec 2026, the user's wish: on a phone the list was far below the letters
  describe('a letter pressed', () => {
    // jsdom has no scrolling: a stand-in notes each call
    let scrolled;
    const original = Element.prototype.scrollIntoView;
    beforeEach(() => {
      scrolled = [];
      Element.prototype.scrollIntoView = function scrollIntoView(options) {
        scrolled.push({ element: this, options });
      };
    });
    afterEach(() => {
      Element.prototype.scrollIntoView = original;
    });

    it('takes the page down to the guides it leaves, the focus on their first heading', async () => {
      const { container } = show();
      // Nothing moves on the way in
      expect(scrolled).toEqual([]);
      fireEvent.click(letter(container, 'F'));
      await waitFor(() => expect(scrolled).toHaveLength(1));
      const results = container.querySelector('[data-country-results]');
      expect(scrolled[0].element).toBe(results);
      expect(scrolled[0].options.block).toBe('start');
      expect(results.className).toContain('scroll-mt-6');
      expect(document.activeElement.tagName).toBe('H2');
      expect(document.activeElement.textContent).toBe('Europe');
      expect(document.activeElement.getAttribute('tabindex')).toBe('-1');
    });

    it('goes down again for the same letter, for All, and for a letter let go', async () => {
      const { container } = show();
      fireEvent.click(letter(container, 'J'));
      await waitFor(() => expect(scrolled).toHaveLength(1));
      expect(document.activeElement.textContent).toBe('Asia');
      fireEvent.click(letter(container, 'J'));
      await waitFor(() => expect(scrolled).toHaveLength(2));
      fireEvent.click(letter(container, 'all'));
      await waitFor(() => expect(scrolled).toHaveLength(3));
      fireEvent.click(letter(container, 'all'));
      await waitFor(() => expect(scrolled).toHaveLength(4));
      expect(document.activeElement.textContent).toBe('Asia');
    });

    // A letter with nothing under it is off, but All never is
    it('focuses the note when no guide is left', async () => {
      const { container, getByLabelText } = show();
      fireEvent.change(getByLabelText('Search by name'), { target: { value: 'zzz' } });
      await waitFor(() => expect(links(container)).toEqual([]));
      fireEvent.click(letter(container, 'all'));
      await waitFor(() => expect(scrolled).toHaveLength(1));
      expect(document.activeElement.textContent).toContain('No guide matches');
    });

    it('never moves the page for the search, the month or clearing', async () => {
      const { container, getByLabelText, getByRole } = show();
      fireEvent.change(getByLabelText('Search by name'), { target: { value: 'fra' } });
      fireEvent.click(getByLabelText('Good to visit in January'));
      await waitFor(() => expect(links(container)).toEqual(['France']));
      fireEvent.click(getByRole('button', { name: 'Clear the filters' }));
      expect(links(container)).toEqual(['Japan', 'France', 'Finland', 'Peru']);
      expect(scrolled).toEqual([]);
    });
  });

  it('keeps the guides good to visit this month, or only those at their best', () => {
    const { container, getByLabelText } = show();
    fireEvent.click(getByLabelText('Good to visit in January'));
    expect(links(container)).toEqual(['Japan', 'France', 'Peru']);
    fireEvent.click(getByLabelText('At their best in January'));
    expect(links(container)).toEqual(['France', 'Peru']);
    expect(continents(container)).toEqual(['Europe', 'South America']);
    // The letters follow: J has no guide at its best in January
    expect(letter(container, 'J').disabled).toBe(true);
  });

  it('says when nothing matches, and clears the filters back to every guide', async () => {
    const { container, getByLabelText, getByRole, queryByRole } = show();
    expect(queryByRole('button', { name: 'Clear the filters' })).toBeNull();
    fireEvent.click(letter(container, 'J'));
    fireEvent.click(getByLabelText('At their best in January'));
    expect(links(container)).toEqual([]);
    expect(count(container)).toBe('No country matches');
    expect(container.querySelector('[data-country-finder-empty]').textContent).toContain('No guide matches');
    // The letter chosen stays on, so it can be let go
    expect(letter(container, 'J').disabled).toBe(false);

    fireEvent.click(getByRole('button', { name: 'Clear the filters' }));
    expect(links(container)).toEqual(['Japan', 'France', 'Finland', 'Peru']);
    expect(getByLabelText('Any month').checked).toBe(true);
    expect(letter(container, 'all').getAttribute('aria-pressed')).toBe('true');
    await waitFor(() => expect(getByLabelText('Search by name').value).toBe(''));
  });

  it('puts what it’s given between the finder and the guides', () => {
    const { container } = render(
      <MemoryRouter>
        <CountryFinder pages={PAGES}>
          <aside data-between=''>Month by month</aside>
        </CountryFinder>
      </MemoryRouter>,
    );
    const order = [...container.querySelectorAll('[data-country-finder], [data-between], section[aria-labelledby="countries-asia"]')];
    expect(order.map((el) => (el.matches('[data-country-finder]') ? 'finder' : el.matches('[data-between]') ? 'between' : 'guides'))).toEqual([
      'finder',
      'between',
      'guides',
    ]);
  });

  // 19 Dec 2026, the user's wish: "combine these two into one container and jazz up the style"
  it('is one ticket: "Find a country" over its filters, then the months behind a punched perforation', () => {
    const { container } = render(
      <MemoryRouter>
        <CountryFinder pages={PAGES} months={<nav data-months=''>The months</nav>} />
      </MemoryRouter>,
    );
    const card = container.querySelector('[data-country-finder]');
    expect(card.tagName).toBe('SECTION');
    expect(card.className).toContain('stub-ticket');
    expect(card.querySelector('h2#countries-find-heading').textContent).toBe('Find a country');
    expect(card.querySelector('[role="search"]')).toBeTruthy();
    const months = card.querySelector('[data-country-finder-months]');
    expect(months.className).toContain('border-dashed');
    expect(months.querySelector('h3#countries-months-heading').textContent).toBe('Month by month');
    expect(months.querySelector('[data-months]')).toBeTruthy();
    const notches = [...months.querySelectorAll('.atlas-navy')];
    expect(notches).toHaveLength(2);
    for (const notch of notches) expect(notch.getAttribute('aria-hidden')).toBe('true');
  });

  it('has no months part while no month page is published', () => {
    const { container } = show();
    expect(container.querySelector('[data-country-finder-months]')).toBeNull();
  });

  it('draws nothing without guides', () => {
    const { container } = show([]);
    expect(container.innerHTML).toBe('');
  });
});

// /travel (26 Dec 2026, the user's wish): no guide listed until a filter finds some, so no poster
// loads; a continent's page lists all of its own, under its own heading
describe('CountryFinder: listing', () => {
  const travel = (props) =>
    render(
      <MemoryRouter>
        <CountryFinder pages={PAGES} listAll={false} {...props}>
          <p data-months-key=''>Key</p>
        </CountryFinder>
      </MemoryRouter>,
    );

  it('lists nothing, not even the months’ key, until a filter is set, then only its finds', async () => {
    const { container } = travel();
    expect(container.querySelector('[data-country-results]')).toBeNull();
    expect(container.querySelector('[data-months-key]')).toBeNull();
    expect(links(container)).toEqual([]);
    expect(container.querySelector('[data-country-finder-count]').textContent).toBe(`${PAGES.length} countries to find`);
    fireEvent.click(letter(container, 'F'));
    await waitFor(() => expect(links(container)).toEqual(['France', 'Finland']));
    expect(container.querySelector('[data-country-finder-count]').textContent).toBe(`Showing 2 of ${PAGES.length} countries`);
    expect(container.querySelector('[data-months-key]')).toBeTruthy();
    // All letters again: nothing listed
    fireEvent.click(letter(container, 'all'));
    await waitFor(() => expect(container.querySelector('[data-country-results]')).toBeNull());
  });

  it('names the guides’ heading for their continent when told to', () => {
    const { container } = render(
      <MemoryRouter>
        <CountryFinder pages={PAGES.slice(0, 2)} listTitle={(continent) => `Countries in ${continent}`} />
      </MemoryRouter>,
    );
    expect(continents(container)).toEqual(['Countries in Europe']);
    expect(links(container)).toEqual(['France', 'Finland']);
  });
});
