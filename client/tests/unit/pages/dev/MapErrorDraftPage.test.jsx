import React from 'react';
import { afterEach, describe, expect, it } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import MapErrorDraftPage from '@/pages/dev/MapErrorDraftPage';
import MapCantOpen from '@/components/map/MapCantOpen';
import { MAP_ERROR_REASONS } from '@/utils/mapErrorDraft/mapErrorReasons';
import { NO_RESPONSE_MESSAGE } from '@/api/client';
import { helmetData } from '@/utils/data/helmetData';
import { MAP_SETTINGS_STORAGE_KEY, cleanMapSettings } from '@/utils/map/mapSettings';
import { EVENT_MESSAGES } from '../../../../../server/src/utils/responses/responses.js';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

// The map page's "This map can't be opened" screen, a page for each reason it shows (dev server
// only, /dev/map-error/<reason>; 9 Dec 2026, the user's wish: to try ideas for a better look). Each
// draws the map page's own screen, MapCantOpen, which MapPage.test.jsx tests on the map page
const REASONS = Object.keys(MAP_ERROR_REASONS);
// Each reason's look (MapCantOpen.test.jsx tests them): its h1 and its way on (a link, or a button)
const LOOKS = {
  session: { heading: 'Pass expired', way: 'Sign in again', role: 'button' },
  notFound: { heading: 'Lost luggage', way: 'Go to your own map' },
  offline: { heading: 'Flight delayed', way: 'Go to your own map' },
};
const open = (reason) =>
  renderPage(<MapErrorDraftPage reason={reason} />, { path: MAP_ERROR_REASONS[reason].path, auth: signedIn() });

afterEach(() => localStorage.clear());

describe('The three reasons', () => {
  it('are the session ended, a map not found or not shared, and no answer from the server', () => {
    expect(REASONS).toEqual(['session', 'notFound', 'offline']);
    expect(REASONS.map((reason) => MAP_ERROR_REASONS[reason].path)).toEqual([
      '/dev/map-error/session',
      '/dev/map-error/not-found',
      '/dev/map-error/offline',
    ]);
  });

  it('say exactly what the map page says: the server’s words, and the API client’s for no answer', () => {
    expect(MAP_ERROR_REASONS.session.message).toBe(EVENT_MESSAGES.noValidSession);
    expect(MAP_ERROR_REASONS.notFound.message).toBe(EVENT_MESSAGES.mapNotFound);
    expect(MAP_ERROR_REASONS.offline.message).toBe(NO_RESPONSE_MESSAGE);
    expect(NO_RESPONSE_MESSAGE).toBe('No response from the server. Please try again.');
  });

  it('each have a page head of their own', () => {
    for (const reason of REASONS) {
      const head = helmetData[MAP_ERROR_REASONS[reason].path];
      expect(head.pageName).toMatch(/^Map Can’t Be Opened: .+ \(Dev\)$/);
      expect(head.indexing).toBe('noindex,nofollow');
    }
  });
});

describe.each(REASONS)('MapErrorDraftPage, %s (dev server only)', (reason) => {
  const { message } = MAP_ERROR_REASONS[reason];

  it('is the map page’s screen in that reason’s look, with its h1 and its way on', () => {
    open(reason);
    const { count, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(headings()).toEqual([LOOKS[reason].heading]);
    expect(document.querySelector('[data-cant-open]').getAttribute('data-cant-open')).toBe(reason);
    expect(screen.getByRole(LOOKS[reason].role ?? 'link', { name: LOOKS[reason].way })).toBeTruthy();
    // The site's navy, as on the map page
    expect(document.querySelector('main').className).toContain('bg-atlas-night');
  });

  it('draws exactly what the map page draws for another map that can’t be opened, in the same style', () => {
    const draft = open(reason);
    const drawn = draft.container.querySelector('main').outerHTML;
    draft.unmount();
    // The map page passes this browser's style: with none kept, the default one
    const { style } = cleanMapSettings(null);
    const real = renderPage(<MapCantOpen styleId={style} message={message} reason={reason} ownMapLink />, {
      path: MAP_ERROR_REASONS[reason].path,
    });
    expect(real.container.querySelector('main').outerHTML).toBe(drawn);
  });

  it('is never indexed', async () => {
    open(reason);
    await waitFor(() => expect(document.head.querySelector('meta[name="robots"]').getAttribute('content')).toBe('noindex,nofollow'));
  });

  it('wears this browser’s map style, as the map page does', () => {
    localStorage.setItem(MAP_SETTINGS_STORAGE_KEY, JSON.stringify({ style: 'mono' }));
    open(reason);
    expect(document.querySelector('main').getAttribute('data-map-style')).toBe('mono');
  });
});

describe('MapCantOpen', () => {
  it('offers your own map only when asked to', () => {
    renderPage(<MapCantOpen message='Maps are resting.' />);
    expect(headings()).toEqual(['This map can’t be opened']);
    expect(screen.getByText('Maps are resting.')).toBeTruthy();
    expect(screen.queryByRole('link', { name: 'Go to your own map' })).toBeNull();
  });
});
