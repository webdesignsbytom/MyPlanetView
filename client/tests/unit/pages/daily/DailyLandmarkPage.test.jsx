import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import { renderToString } from 'react-dom/server';
import { HeadProvider } from 'react-head';
import { MemoryRouter } from 'react-router-dom';
import DailyLandmarkPage from '@/pages/daily/DailyLandmarkPage';
import { AuthContext } from '@/auth/AuthContext';
import { DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
import { MAP_SETTINGS_STORAGE_KEY } from '@/utils/map/mapSettings';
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
    expect(marks('left', 'stamp')).toEqual(['PE', 'EG']);
    expect(marks('right', 'postmark')).toEqual(['new', 'six']);
    expect(marks('right', 'stamp')).toEqual(['JP', 'CA']);
    for (const mark of prints.querySelectorAll('[data-daily-postmark], [data-daily-stamp]')) expect(mark.getAttribute('class')).toContain('z-20');
    // "Six tries to guess" has the game's six squares in its middle
    expect(prints.querySelectorAll('[data-daily-postmark="six"] [data-postmark-middle="squares"] rect')).toHaveLength(6);
    // The game and the rest under it, as wide as before
    const content = document.querySelector('[data-daily-content]');
    expect(content.className).toContain('max-w-6xl');
    expect(hero.compareDocumentPosition(content) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    expect(document.querySelector('main').className).toContain('max-w-[104rem]');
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
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('index,follow'));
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
