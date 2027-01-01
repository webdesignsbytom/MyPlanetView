import React from 'react';
import { describe, expect, it } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import CountryPageHeader from '@/components/countries/CountryPageHeader';
import CountryPagePoster from '@/components/countries/CountryPagePoster';
import { CompanyName } from '@/utils/constants/constants';
import { guideStampPlaces } from '@/utils/countries/guideStampPlaces';

const MONTHS = ['good', 'good', 'good', 'best', 'best', 'best', 'avoid', 'avoid', 'best', 'best', 'good', 'good'];

const page = (overrides = {}) => ({
  code: 'FR',
  slug: 'france',
  name: 'France',
  continentSlug: 'europe',
  continentName: 'Europe',
  summary: 'Cafés, castles and coast.',
  stamp: ['Bonjour', 'Paris'],
  lastChecked: '2026-11-16',
  whenToGo: { months: MONTHS },
  ...overrides,
});

const show = (props) =>
  render(
    <MemoryRouter>
      <CountryPageHeader page={page(props)} />
    </MemoryRouter>,
  );

describe('CountryPageHeader', () => {
  it('makes the country’s name the page’s one h1, under the site’s kicker', () => {
    const { container } = show();
    const headings = container.querySelectorAll('h1');
    expect(headings.length).toBe(1);
    expect(headings[0].id).toBe('country-title');
    expect(headings[0].textContent).toBe('France');
    expect(screen.getByText(`${CompanyName} · Country guide`)).toBeTruthy();
    expect(container.querySelector('#country-summary').textContent).toBe('Cafés, castles and coast.');
  });

  // 21 Dec 2026, the user's wish: who writes the guides moved to the end of the practical facts
  // (CountryFacts); the day last checked stays at the top, as the guides' index says
  it('has no byline on the top, only the day last checked', () => {
    const { container } = show();
    expect(container.querySelector('[data-guide-byline]')).toBeNull();
    expect(container.textContent).not.toContain('Written and checked by');
    expect(container.querySelector('[data-guide-glance]').textContent).toContain('Last checked');
  });

  // 13 Dec 2026, the user's wishes: "Germany - Deutschland", on two rows
  it('gives the country’s own name on a second row of the h1, in its language; the trail and poster keep the English', () => {
    const { container } = show({ code: 'DE', slug: 'germany', name: 'Germany', ownName: { lang: 'de', name: 'Deutschland' } });
    const h1 = container.querySelector('h1');
    expect(h1.textContent).toBe('Germany – Deutschland');
    const [first, own] = h1.children;
    expect(first.textContent).toBe('Germany – ');
    expect(first.className).toBe('block');
    expect(own.tagName).toBe('BDI');
    expect(own.className).toBe('block');
    expect(own.getAttribute('lang')).toBe('de');
    expect(own.textContent).toBe('Deutschland');
    expect(container.querySelector('nav[aria-label="Breadcrumb"] [aria-current="page"]').textContent).toBe('Germany');
    expect(screen.getByAltText('Travel poster of Germany')).toBeTruthy();
  });

  // The user's wish: "dont split any word mid word"
  it('draws the title at each width small enough for its widest word, English or own, never splitting one', () => {
    const { container } = show({ code: 'DE', slug: 'germany', name: 'Germany', ownName: { lang: 'de', name: 'Deutschland' } });
    const h1 = container.querySelector('h1');
    expect(h1.style.getPropertyValue('--title-xs')).toBe('min(3rem, calc((100vw - 6.5rem - 2px) / 8.25))');
    expect(h1.style.getPropertyValue('--title-lg')).toBe('min(4.5rem, calc(((min(100vw - 1.5rem, 104rem) - 10rem) / 2) / 8.25))');
    for (const band of ['text-[length:var(--title-xs)]', 'sm:text-[length:var(--title-sm)]', 'md:text-[length:var(--title-md)]', 'lg:text-[length:var(--title-lg)]']) {
      expect(h1.className.split(' ')).toContain(band);
    }
    expect(h1.className).not.toContain('overflow-wrap');
  });

  it('keeps a right-to-left name apart in its own direction', () => {
    const { container } = show({ code: 'EG', slug: 'egypt', name: 'Egypt', ownName: { lang: 'ar', name: 'مصر' } });
    const own = container.querySelector('h1 bdi');
    expect(own.getAttribute('lang')).toBe('ar');
    expect(own.textContent).toBe('مصر');
  });

  it('gives the English name alone where the own one is spelt the same', () => {
    const { container } = show({ ownName: null });
    expect(container.querySelector('h1').textContent).toBe('France');
    expect(container.querySelector('h1 bdi')).toBeNull();
  });

  it('leads back to /travel and its continent in its breadcrumb trail, the country itself not a link', () => {
    const { container } = show();
    const nav = container.querySelector('nav[aria-label="Breadcrumb"]');
    expect([...nav.querySelectorAll('a')].map((a) => [a.textContent, a.getAttribute('href')])).toEqual([
      ['Travel', '/travel'],
      ['Europe', '/travel/europe'],
    ]);
    expect(nav.querySelector('[aria-current="page"]').textContent).toBe('France');
    // The trail as structured data, from the same list
    const ld = JSON.parse(container.querySelector('script[type="application/ld+json"]').textContent);
    expect(ld['@type']).toBe('BreadcrumbList');
    expect(ld.itemListElement.map((item) => item.name)).toEqual(['Travel', 'Europe', 'France']);
  });

  it('leads a guide that is its continent straight back to /travel (Antarctica’s)', () => {
    const { container } = show({ code: 'AQ', slug: 'antarctica', name: 'Antarctica', continentSlug: 'antarctica', continentName: 'Antarctica', stamp: ['Antarctica', 'Pole'] });
    const nav = container.querySelector('nav[aria-label="Breadcrumb"]');
    expect([...nav.querySelectorAll('a')].map((a) => a.getAttribute('href'))).toEqual(['/travel']);
    expect(nav.querySelector('[aria-current="page"]').textContent).toBe('Antarctica');
  });

  it('gives the best months in short and the day it was last checked', () => {
    const { container } = show();
    const values = [...container.querySelectorAll('dd')].map((dd) => dd.textContent);
    expect(values).toEqual(['Apr–Jun, Sep–Oct', '16 November 2026']);
  });

  it('says so when no month stands out or it was never checked', () => {
    const { container } = show({ lastChecked: null, whenToGo: { months: Array(12).fill('good') } });
    const values = [...container.querySelectorAll('dd')].map((dd) => dd.textContent);
    expect(values).toEqual(['No month stands out', 'Not yet']);
  });

  // 19 Dec 2026, the user's wish: the stamp moved to the room under the Overview heading
  // (CountryStamp), and the photo's credit went (the credits page has every landmark's)
  it('has no stamp on the top', () => {
    const { container } = show();
    expect(container.querySelector('[data-guide-stamp]')).toBeNull();
  });

  it('shows the country’s travel poster, alone in the middle with no landmark photo', () => {
    const { container } = show();
    expect(screen.getByAltText('Travel poster of France')).toBeTruthy();
    expect(container.querySelector('[data-guide-print="poster"]').className).toContain('left-[28%]');
    expect(container.querySelector('[data-guide-print="landmark"]')).toBeNull();
    expect(container.querySelector('[data-guide-prints] figcaption')).toBeNull();
    // The postmark low down, half on the poster's left edge
    expect(container.querySelector('[data-guide-postmark]').getAttribute('class')).toContain('top-[54%]');
  });

  // 21 Dec 2026, the user's wish: "a travel stamp here"; since 23 Dec 2026 placed by one of a few
  // arrangements the country's code picks (utils/countries/guideStampPlaces.js), no pattern from
  // guide to guide: France's the brown postmark on the photo's lower left corner, lines to the right
  it('has a "Safe travels" postmark by the prints, where its arrangement puts it, hidden from screen readers', () => {
    const landmarks = [{ slug: 'eiffel-tower', name: 'Eiffel Tower', photo: { width: 480, height: 360, author: 'Jane Doe', licence: 'CC BY-SA 4.0', file: 'Tower.jpg' } }];
    const { container } = show({ landmarks });
    const postmark = container.querySelector('[data-guide-prints] svg[data-guide-postmark]');
    expect(postmark.getAttribute('aria-hidden')).toBe('true');
    const { postmark: place } = guideStampPlaces('FR', true);
    expect(place.ink).toBe('postmark-brown');
    expect(postmark.getAttribute('class').split(' ')).toEqual(expect.arrayContaining([place.ink, ...place.place.split(' ')]));
    expect(postmark.getAttribute('viewBox')).toBe('0 0 300 200');
    expect([...postmark.querySelectorAll('textPath')].map((path) => path.textContent)).toEqual(['SAFE', 'TRAVELS']);
  });

  // 22 Dec 2026, the user's wish: "the country pages only have stamps for that country and custom
  // ones. we need at least 3 stamps. 1 circle one and 2 city stamps"
  it('has the circle postmark and two city stamps of the country, the map’s own one among them', () => {
    const landmarks = [{ slug: 'eiffel-tower', name: 'Eiffel Tower', photo: { width: 480, height: 360, author: 'Jane Doe', licence: 'CC BY-SA 4.0', file: 'Tower.jpg' } }];
    const stampsOf = (root) => [...root.querySelectorAll('[data-guide-prints] svg[data-guide-hero-stamp]')];
    let stamps = stampsOf(show({ landmarks }).container);
    // France: the map's Paris stamp, then Nice
    expect(stamps.map((stamp) => stamp.dataset.guideHeroStamp)).toEqual(['PARIS', 'NICE']);
    for (const stamp of stamps) {
      expect(stamp.getAttribute('aria-hidden')).toBe('true');
      expect(stamp.getAttribute('class')).toContain('stamp-cream-in-dark');
    }
    expect(stamps[1].textContent).toContain('FRANCE');
    // Where France's arrangement puts them: off the poster's foot and over the photo's top edge
    const [first, second] = guideStampPlaces('FR', true).stamps;
    expect(stamps[0].getAttribute('class').split(' ')).toEqual(expect.arrayContaining(first.place.split(' ')));
    expect(stamps[1].getAttribute('class').split(' ')).toEqual(expect.arrayContaining(second.place.split(' ')));
    expect(stamps[1].getAttribute('class')).toContain('top-[-3%]');
    expect(document.querySelectorAll('[data-guide-prints] [data-guide-postmark]')).toHaveLength(1);
    cleanup();
    // The poster alone: over its bottom right and top right corners
    stamps = stampsOf(show().container);
    expect(stamps[0].getAttribute('class')).toContain('right-[8%]');
    expect(stamps[1].getAttribute('class')).toContain('top-[2%]');
    cleanup();
    // A country the map has no stamp for gets two of its cities all the same
    stamps = stampsOf(show({ code: 'AO', slug: 'angola', name: 'Angola' }).container);
    expect(stamps.map((stamp) => stamp.dataset.guideHeroStamp)).toEqual(['LUANDA', 'BENGUELA']);
    expect(stamps.every((stamp) => stamp.textContent.includes('ANGOLA'))).toBe(true);
  });

  // 19 Dec 2026, the guides' new look (the user's wish: a cross between About and the bucket list)
  it('is the bucket list’s top: the best months on a ribbon, the poster and the best-known landmark’s photo as prints, with no credit there', () => {
    const landmarks = [
      { slug: 'mont-blanc', name: 'Mont Blanc' },
      { slug: 'eiffel-tower', name: 'Eiffel Tower', photo: { width: 480, height: 360, author: 'Jane Doe', licence: 'CC BY-SA 4.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0', file: 'Tower.jpg' } },
    ];
    const { container } = show({ landmarks });
    const hero = container.querySelector('header[data-guide-hero]');
    expect(hero.querySelector('[data-guide-glance] dd').className).toContain('guide-ribbon');
    const photo = hero.querySelector('[data-guide-print="landmark"] img');
    expect(photo.getAttribute('alt')).toBe('Eiffel Tower, France');
    expect(photo.getAttribute('src')).toMatch(/landmarkPhotos\/eiffel-tower-480\.webp$/);
    expect(hero.querySelector('[data-guide-print="poster"] img').getAttribute('alt')).toBe('Travel poster of France');
    // Both a hero's prints, whose white edge is thinner on a phone (styles/prints.css)
    expect(hero.querySelectorAll('[data-guide-print] > .deckle-print.deckle-print-hero')).toHaveLength(2);
    expect(hero.querySelector('figcaption')).toBeNull();
    expect(hero.textContent).not.toContain('Jane Doe');
  });
});

describe('CountryPagePoster', () => {
  it('loads the poster first, as AVIF with a WebP fallback', () => {
    const { container } = render(<CountryPagePoster code='FR' name='France' />);
    const img = screen.getByAltText('Travel poster of France');
    expect(img.getAttribute('src')).toMatch(/visitCountryPosters\/fr-paris-riverside-800\.webp$/);
    expect(img.getAttribute('loading')).toBe('eager');
    expect(img.getAttribute('fetchpriority')).toBe('high');
    const source = container.querySelector('source');
    expect(source.getAttribute('type')).toBe('image/avif');
    expect(source.getAttribute('srcset')).toMatch(/fr-paris-riverside-800\.avif$/);
  });

  it('shows the "poster coming soon" card for a place without one', () => {
    render(<CountryPagePoster code='ZZ' name='Nowhere' />);
    expect(screen.getByRole('img').getAttribute('aria-label')).toBe('Nowhere: travel poster coming soon');
    expect(screen.queryByAltText('Travel poster of Nowhere')).toBeNull();
  });
});
