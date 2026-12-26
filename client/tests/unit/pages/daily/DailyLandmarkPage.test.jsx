import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import { HeadProvider } from 'react-head';
import { MemoryRouter } from 'react-router-dom';
import DailyLandmarkPage from '@/pages/daily/DailyLandmarkPage';
import { AuthContext } from '@/auth/AuthContext';
import { DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
import { UNDER_HERO_GAPS } from '@/components/common/PrintsHero';
import { MAP_SETTINGS_STORAGE_KEY } from '@/utils/map/mapSettings';
import { COUNTRY_PAGES, countryPagePath } from '@/utils/countries/countryPages';
import { DAILY_ORDER } from '@/utils/daily/dailyOrder';
import { authValue, headings, onlyMain, renderPage, signedIn } from '../renderPage';

// The day's model loads after the first render: none here, so the page stays on "Opening…"
vi.mock('@/utils/daily/dailyModels', () => ({ loadDailyModels: () => new Promise(() => {}), modelById: () => null }));
// Signed in, the page reads the profile's map settings for the distance unit: none saved
vi.mock('@/api/travelApi', async (importOriginal) => ({ ...(await importOriginal()), getMapSettings: () => Promise.resolve({ mapSettings: null }) }));

describe('DailyLandmarkPage', () => {
  it('has one main, labelled by its h1', () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('daily-title');
    expect(main.getAttribute('aria-describedby')).toBe('daily-subtitle');
    expect(headings()).toEqual(['The daily landmark game']);
  });

  // 21 Dec 2026, the user's wish: "a hero similar to" Vs mode's "but with 3 smaller images on each
  // side of the text. with pictures of landmarks in them"
  it('opens with Vs mode’s top: the words in the middle, three landmark prints a side, and its stamps', () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    const hero = document.querySelector('header[data-daily-hero]');
    expect(hero.querySelector('h1#daily-title').textContent).toBe('The daily landmark game');
    expect(hero.querySelector('#daily-subtitle').textContent).toBe(
      'One landmark a day, drawn as a little 3D model. Guess which country it’s in, in six tries, then share your squares with your friends.',
    );
    const prints = hero.querySelector('[data-daily-prints]');
    expect(prints.getAttribute('aria-hidden')).toBe('true');
    const side = (name) => [...prints.querySelectorAll(`[data-daily-side="${name}"] [data-daily-print]`)].map((print) => print.getAttribute('data-daily-print'));
    expect(side('left')).toEqual(['sydney-opera-house', 'taj-mahal', 'humayun-s-tomb']);
    expect(side('right')).toEqual(['angkor-wat', 'uluru-kata-tjuta-national-park', 'itsukushima-shrine']);
    // Two postmarks and two country stamps on each side (21 Dec 2026, the user's wish: "add 4 more
    // stamps"), each over the prints
    const marks = (name, kind) => [...prints.querySelectorAll(`[data-daily-side="${name}"] [data-daily-${kind}]`)].map((mark) => mark.getAttribute(`data-daily-${kind}`));
    expect(marks('left', 'postmark')).toEqual(['guess', 'where']);
    expect(marks('left', 'stamp')).toEqual(['IN', 'AU']);
    expect(marks('right', 'postmark')).toEqual(['new', 'six']);
    expect(marks('right', 'stamp')).toEqual(['JP', 'KH']);
    for (const mark of prints.querySelectorAll('[data-daily-postmark], [data-daily-stamp]')) expect(mark.getAttribute('class')).toContain('z-20');
    // "Six tries to guess" has the game's six squares in its middle
    expect(prints.querySelectorAll('[data-daily-postmark="six"] [data-postmark-middle="squares"] rect')).toHaveLength(6);
    // The game and the rest under it, as wide as before
    const content = document.querySelector('[data-daily-content]');
    expect(content.className).toContain('max-w-6xl');
    expect(hero.compareDocumentPosition(content) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(document.querySelector('main').className).toContain('max-w-[104rem]');
  });

  // 21 Dec 2026, the user's wish: "make the gaps match other pages so we are uniform"
  it('spaces its parts as About does', () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    const content = document.querySelector('[data-daily-content]');
    for (const name of UNDER_HERO_GAPS.split(' ')) expect(content.classList.contains(name), name).toBe(true);
    expect(content.className).not.toMatch(/\bgap-6\b/);
  });

  // 21 Dec 2026, the user's wish: out of its card, "as plain text on the page like we do on the
  // about page and country pages"
  it('draws “How to play” on the page, not in a card: its heading on the left, the rules on the right', () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    const how = document.querySelector('[data-daily-how]');
    expect(how.tagName).toBe('SECTION');
    expect(how.classList.contains('guide-paper')).toBe(true);
    expect(how.className).toContain('lg:grid-cols-[minmax(0,0.75fr)_1px_minmax(0,1.25fr)]');
    expect(how.querySelector('[data-card-strip]')).toBeNull();
    expect(how.closest('[data-atlas-card]')).toBeNull();
    expect(how.getAttribute('aria-labelledby')).toBe('daily-how-title');
    expect(how.querySelector('h2#daily-how-title').textContent).toBe('How to play');
    expect(how.textContent).toContain('The rules');
    expect(how.querySelector('[data-daily-key]')).toBeTruthy();
  });

  it('draws the title, the rules and the closing card in the first render, never the day’s game', () => {
    const html = renderToString(
      <HeadProvider>
        <AuthContext.Provider value={authValue()}>
          <MemoryRouter initialEntries={[DAILY_LANDMARK_PAGE_URL]}>
            <DailyLandmarkPage />
          </MemoryRouter>
        </AuthContext.Provider>
      </HeadProvider>,
    );
    expect(html).toContain('The daily landmark');
    expect(html).toContain('Opening today’s landmark…');
    expect(html).toContain('How to play');
    expect(html).toContain('Under 1,000 km away');
    expect(html).toContain('Start your map');
    expect(html).not.toContain('Landmark #');
    // The page's own words on where the landmarks come from (the SEO review of 26 Dec 2026, 3)
    expect(html).toContain('Where they come from');
    expect(html).toContain(`draws from ${DAILY_ORDER.length.toLocaleString('en-GB')} landmarks`);
  });

  // The SEO review of 26 Dec 2026, section 3: words of the page's own, as the game draws in the
  // browser, drawn as "How to play" is, with the published guides to read up in
  it('says where the landmarks come from under the rules, on the page, linking the published guides', () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    const part = document.querySelector('[data-daily-landmarks]');
    expect(part.tagName).toBe('SECTION');
    expect(part.classList.contains('guide-paper')).toBe(true);
    expect(part.closest('[data-atlas-card]')).toBeNull();
    expect(part.previousElementSibling.hasAttribute('data-daily-how')).toBe(true);
    expect(part.nextElementSibling.textContent).toContain('Start your map');
    expect(part.getAttribute('aria-labelledby')).toBe('daily-landmarks-title');
    expect(part.querySelector('h2#daily-landmarks-title').textContent).toBe('Where they come from');
    expect(part.textContent).toContain('The landmarks');
    // Every published guide, by name, and never a draft (the dev server has those too)
    const links = [...part.querySelectorAll('[data-daily-guides] li a')];
    const published = COUNTRY_PAGES.filter((page) => page.status === 'checked');
    expect(published.length).toBeGreaterThan(0);
    expect(links.map((link) => link.getAttribute('href')).sort()).toEqual(published.map((page) => countryPagePath(page.slug)).sort());
    const names = links.map((link) => link.textContent);
    expect(names).toEqual([...names].sort((a, b) => a.localeCompare(b, 'en')));
    expect(names).toContain('Japan');
    const all = [...part.querySelectorAll('a')].at(-1);
    expect(all.textContent).toBe('All the country guides');
    expect(all.getAttribute('href')).toBe('/travel');
  });

  it('closes with “Open your map” once signed in', () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL, auth: signedIn() });
    expect(document.querySelector('[data-call-to-action] a').textContent).toBe('Open your map');
  });

  // 21 Dec 2026, the user's wish: "Collect the ones you've seen" is about collecting landmarks, so
  // its picture is the United States' map with its landmark models, not the other banners' world map
  it('closes with the United States’ map and its landmarks', () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    const banner = document.querySelector('[data-call-to-action]');
    expect(banner.querySelector('h2').textContent).toBe('Collect the ones you’ve seen');
    const photo = banner.querySelector('[data-call-to-action-photo]');
    expect(photo.dataset.callToActionPhoto).toBe('united-states-landmarks-map');
    expect(photo.querySelector('img').getAttribute('src')).toMatch(/united-states-landmarks-map-1485\.webp$/);
    expect(banner.querySelector('[data-call-to-action-photo="world-map"]')).toBeNull();
  });

  it('is indexed, with its structured data', async () => {
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('index,follow,max-image-preview:large'));
    expect(document.title).toBe('The Daily Landmark: Guess the Country | My Planet View');
    expect(document.querySelectorAll('script[type="application/ld+json"]').length).toBeGreaterThan(0);
  });

  it('keys the squares in the unit chosen in the map’s Settings, never both', () => {
    localStorage.setItem(MAP_SETTINGS_STORAGE_KEY, JSON.stringify({ distanceUnit: 'miles' }));
    renderPage(<DailyLandmarkPage />, { path: DAILY_LANDMARK_PAGE_URL });
    const key = document.querySelector('[data-daily-key]').textContent;
    expect(key).toContain('Under 621 miles away');
    expect(key).not.toContain('km');
  });
});
