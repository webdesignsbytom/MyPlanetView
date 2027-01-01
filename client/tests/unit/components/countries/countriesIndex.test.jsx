import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { AuthContext } from '@/auth/AuthContext';
import CountriesHero from '@/components/countries/CountriesHero';
import CountriesGuideContents from '@/components/countries/CountriesGuideContents';
import CountriesMonthKey from '@/components/countries/CountriesMonthKey';
import CountriesQuestions from '@/components/countries/CountriesQuestions';
import CountryIndexCard from '@/components/countries/CountryIndexCard';
import CountryStartMap from '@/components/countries/CountryStartMap';
import { RATING_MEANINGS } from '@/utils/countries/countryContent';

const show = (ui) => render(<MemoryRouter>{ui}</MemoryRouter>);

const MONTHS = ['good', 'good', 'good', 'best', 'best', 'best', 'avoid', 'avoid', 'best', 'best', 'good', 'good'];
const guide = (overrides) => ({ code: 'FR', slug: 'france', name: 'France', status: 'checked', summary: 'Paris and more.', months: MONTHS, ...overrides });

// 19 Dec 2026, the user's wish: "match the cool new style and probably needs some more text info
// to help with seo"
describe('the guides’ index', () => {
  it('opens with About’s top: the h1, its swash, the tagline, the description and two prints with their postmarks', () => {
    const { container } = show(<CountriesHero title='Countries' />);
    const hero = container.querySelector('[data-countries-hero]');
    expect(hero.querySelector('h1#countries-title').textContent).toBe('Countries');
    expect(hero.querySelector('[data-gold-swash]')).toBeTruthy();
    expect(hero.textContent).toContain('Where to go next, and when to go.');
    expect(container.querySelector('#countries-subtitle').textContent).toMatch(/^When to go, month by month/);
    // Three prints and their stamps (19 Dec 2026, the user's wish), scattered rather than the
    // other pages' row ("have them random layout"): their own box, each its own tilt
    expect(hero.querySelectorAll('[data-countries-print] img')).toHaveLength(3);
    expect(hero.querySelector('[data-countries-prints]').className).toContain('aspect-[8/7]');
    const tilts = [...hero.querySelectorAll('[data-countries-print]')].map((print) => print.className.match(/sm:-?rotate-\[-?\d+deg\]/)?.[0]);
    expect(new Set(tilts).size).toBe(3);
    expect([...hero.querySelectorAll('[data-countries-postmark]')].map((mark) => mark.dataset.countriesPostmark)).toEqual(['next', 'air', 'train']);
    // 22 Dec 2026, the user's wish ("a combination of these country stamps and the little stamps"):
    // the prints' own countries' stamps, Egypt's on Giza's foot and Japan's on Tokyo's
    // and since 23 Dec 2026 Bangladesh's Dhaka, a rectangle, for Paharpur (the user's wish: every
    // page's prints with the daily landmark's mix of stamps)
    expect([...hero.querySelectorAll('[data-countries-stamp]')].map((mark) => mark.dataset.countriesStamp)).toEqual(['EG', 'BD', 'JP']);
    const dhaka = hero.querySelector('[data-countries-stamp="BD"]');
    expect(dhaka.textContent).toContain('DHAKA');
    expect(dhaka.querySelectorAll('rect')).toHaveLength(2);
    // "Air mail" blue, so no two postmarks share an ink, and "Where next?" from sm on Tokyo's frame
    expect(hero.querySelector('[data-countries-postmark="air"]').getAttribute('class')).toContain('postmark-blue');
    expect(hero.querySelector('[data-countries-postmark="next"]').getAttribute('class')).toContain('sm:top-[-7%]');
    for (const mark of hero.querySelectorAll('[data-countries-stamp]')) expect(mark.getAttribute('class')).toContain('stamp-cream-in-dark');
    // 20 Dec 2026, the user's wish: "All aboard" a train under the middle print, only where the
    // prints are in a row (from sm)
    const train = hero.querySelector('[data-countries-postmark="train"]');
    expect(train.textContent).toBe('ALLABOARD');
    expect(train.querySelector('svg').getAttribute('viewBox')).toBe('0 0 448 512');
    expect(train.getAttribute('class')).toMatch(/(^| )hidden( |$)/);
    expect(train.getAttribute('class')).toContain('sm:block');
    // 20 Dec 2026, the user's wish: on a phone "Air mail" half on Giza's print and half over its top
    // edge
    const air = hero.querySelector('[data-countries-postmark="air"]').getAttribute('class');
    expect(air).toContain('left-[14%] top-[-5%]');
    expect(air).toContain('sm:left-[16%] sm:top-[3%]');
  });

  it('says what a guide tells you, a ticket for each part', () => {
    const { container } = show(<CountriesGuideContents />);
    const section = container.querySelector('section[aria-labelledby="countries-contents-title"]');
    expect(section.querySelector('h2').textContent).toBe('What a guide tells you');
    const items = [...section.querySelectorAll('[data-countries-content-item]')];
    expect(items.map((item) => item.dataset.countriesContentItem)).toEqual(['when', 'festivals', 'culture', 'landmarks', 'facts', 'map']);
    items.forEach((item, index) => {
      expect(item.className).toContain('stub-ticket');
      expect(item.querySelector('[data-tear-off]').textContent).toBe(`No. 0${index + 1}`);
      expect(item.querySelector('h3')).toBeTruthy();
    });
  });

  it('keys the months once: each rating in words with its meaning, best starred and avoid crossed out', () => {
    const { container } = show(<CountriesMonthKey />);
    const key = container.querySelector('[data-countries-month-key]');
    const rows = [...key.querySelectorAll('[data-month-rating]')];
    expect(rows.map((row) => row.textContent)).toEqual(['Best', 'Good', 'Avoid']);
    expect(rows[0].querySelector('svg')).toBeTruthy();
    expect(rows[2].firstElementChild.className).toContain('line-through');
    rows.forEach((row) => expect(row.nextElementSibling.textContent).toBe(RATING_MEANINGS[row.dataset.monthRating]));
  });

  // 20 Dec 2026, the user's wish: "this needs restyling on the country page"
  it('is a ticket as the finder is: its stamped heading, then the ratings behind a punched perforation', () => {
    const { container } = show(<CountriesMonthKey />);
    const key = container.querySelector('[data-countries-month-key]');
    expect(key.tagName).toBe('SECTION');
    expect(key.className).toContain('stub-ticket');
    expect(key.querySelector('h2').id).toBe('countries-key-heading');
    expect(key.getAttribute('aria-labelledby')).toBe('countries-key-heading');
    expect(key.querySelector('header .border-double').getAttribute('aria-hidden')).toBe('true');
    // The list holds only its terms and meanings; the notches are on the part round it
    const list = key.querySelector('[data-countries-month-ratings]');
    expect(list.tagName).toBe('DL');
    for (const child of list.children) expect(child.tagName).toBe('DIV');
    const part = list.parentElement;
    expect(part.className).toContain('border-dashed');
    expect(part.querySelectorAll(':scope > .atlas-navy')).toHaveLength(2);
    // Each rating a column with its large tile, the second and third parted by dashed lines
    const columns = [...list.children];
    expect(columns.map((column) => column.dataset.monthKeyRating)).toEqual(['best', 'good', 'avoid']);
    columns.forEach((column, index) => {
      const tile = column.querySelector('[data-key-tile]');
      expect(tile.getAttribute('aria-hidden')).toBe('true');
      expect(tile.className).toContain(`month-${column.dataset.monthKeyRating}`);
      expect(column.className.includes('border-dashed')).toBe(index > 0);
    });
  });

  it('answers the questions about the guides, every answer in the page while closed, one open at a time', () => {
    const { container } = show(<CountriesQuestions published={20} months />);
    const section = container.querySelector('[data-countries-questions]');
    expect(section.querySelector('h2').textContent).toBe('Questions about the guides');
    expect(section.textContent).toContain('20 are published so far');
    expect(section.textContent).toContain('From Wikidata');
    const buttons = within(section).getAllByRole('button');
    fireEvent.click(buttons[0]);
    expect(buttons[0].getAttribute('aria-expanded')).toBe('true');
    fireEvent.click(buttons[1]);
    expect(buttons[0].getAttribute('aria-expanded')).toBe('false');
    expect(buttons[1].getAttribute('aria-expanded')).toBe('true');
  });

  it('draws a guide as a card: its poster hidden from screen readers, a link covering the card, its months', () => {
    const { container } = show(
      <ul>
        <CountryIndexCard page={guide()} />
      </ul>,
    );
    const card = container.querySelector('[data-country-guide="france"]');
    expect(card.className).toContain('atlas-card');
    const poster = card.querySelector('[data-guide-poster]');
    expect(poster.getAttribute('aria-hidden')).toBe('true');
    expect(poster.dataset.guidePoster).toBe('poster');
    expect(poster.querySelector('img').getAttribute('loading')).toBe('lazy');
    const link = card.querySelector('a');
    expect(link.getAttribute('href')).toBe('/travel/europe/france');
    expect(link.className).toContain('after:inset-0');
    expect(card.textContent).toContain('Best: Apr–Jun, Sep–Oct');
  });

  it('gives a place with no poster the coming-soon card, still hidden from screen readers', () => {
    const { container } = show(
      <ul>
        <CountryIndexCard page={guide({ code: 'ZZ', slug: 'nowhere', name: 'Nowhere' })} />
      </ul>,
    );
    const poster = container.querySelector('[data-guide-poster]');
    expect(poster.dataset.guidePoster).toBe('none');
    expect(poster.getAttribute('aria-hidden')).toBe('true');
  });

  // 20 Dec 2026, the user's wish: every banner back to the map has a photo of a map (Nahanni before)
  it('closes with the ticket back to the map, a compass on an old map beside the call to start one', () => {
    const { container } = render(
      <AuthContext.Provider value={{ user: null, loading: false, isAuthenticated: false }}>
        <MemoryRouter>
          <CountryStartMap />
        </MemoryRouter>
      </AuthContext.Provider>,
    );
    const photo = container.querySelector('[data-call-to-action-photo]');
    expect(photo.closest('[aria-hidden="true"]')).not.toBeNull();
    expect(photo.querySelector('img').getAttribute('src')).toMatch(/world-map-1600\.webp$/);
  });
});
