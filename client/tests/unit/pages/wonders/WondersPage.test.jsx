// The Wonders page (src/pages/wonders/WondersPage.jsx; 15 Dec 2026, the user's wishes: a page
// outside the map of every landmark seen, a scrapbook page each on fine card under an album's
// cover, sorted by date, name or country, and the rest in a grey grid at the bottom).
import React from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import WondersPage from '@/pages/wonders/WondersPage';
import { getPassport, getPhotoPage } from '@/api/travelApi';
import useDefaultMap from '@/hooks/useDefaultMap';
import useLandmarks from '@/hooks/useLandmarks';
import { clearPanelCache } from '@/utils/data/panelCache';
import { MAP_WONDERS_PAGE_URL, WONDERS_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';
import { install, uninstall } from '../../components/wonders/observer';

vi.mock('@/api/travelApi', () => ({ getPassport: vi.fn(), getPhotoPage: vi.fn() }));
vi.mock('@/hooks/useDefaultMap', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useModelFacts', () => ({ default: () => null }));
vi.mock('@/hooks/useLandmarks', () => ({ default: vi.fn() }));
vi.mock('@/components/map/celebration/LandmarkPhotoPrint', () => ({ default: () => <div data-commons-print='' /> }));


const LANDMARKS = [
  { id: 'lm-eiffel', name: 'Eiffel Tower', slug: 'eiffel-tower', wikidataId: 'Q243', countryCode: 'FR', isUnesco: false },
  { id: 'lm-colosseum', name: 'Colosseum', slug: 'colosseum', wikidataId: 'Q10285', countryCode: 'IT', isUnesco: true },
  { id: 'lm-aachen', name: 'Aachen Cathedral', slug: 'aachen-cathedral', wikidataId: 'Q5908', countryCode: 'DE', isUnesco: true },
  { id: 'lm-alhambra', name: 'Alhambra', slug: 'alhambra', wikidataId: 'Q11241', countryCode: 'ES', isUnesco: true },
];
const stamp = (landmarkId, name, stampedOn) => ({ landmarkId, name, isUnesco: false, stampedOn, photoCount: 0, ticked: true, photo: null, moments: [] });
const PASSPORT = {
  map: { id: 'map-1', name: 'Charlie & Alex’s travels' },
  travellers: [],
  pages: [
    { countryCode: 'FR', stamps: [stamp('lm-eiffel', 'Eiffel Tower', '2019-04-12')] },
    { countryCode: 'IT', stamps: [stamp('lm-colosseum', 'Colosseum', '2016-08-01')] },
    { countryCode: 'DE', stamps: [stamp('lm-aachen', 'Aachen Cathedral', '2021-05-02')] },
  ],
};
const entries = () => [...document.querySelectorAll('[data-wonder-entry]')].map((e) => e.getAttribute('data-wonder-entry'));
const tiles = () => [...document.querySelectorAll('[data-wonder-tile]')].map((t) => t.getAttribute('data-wonder-tile'));

const openMap = () => renderPage(<WondersPage />, { path: MAP_WONDERS_PAGE_URL, at: '/maps/map-1/wonders', auth: signedIn() });
const openOwn = () => renderPage(<WondersPage />, { path: WONDERS_PAGE_URL, at: '/wonders', auth: signedIn() });

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  install();
  useDefaultMap.mockReturnValue({ mapId: null, noMap: false, error: null });
  useLandmarks.mockReturnValue({ landmarks: LANDMARKS, loading: false, error: null });
  getPassport.mockResolvedValue({ passport: PASSPORT });
  getPhotoPage.mockResolvedValue({ photos: [], nextCursor: null });
});
afterEach(uninstall);

describe('WondersPage', () => {
  it('has one main labelled by its one h1, busy while the passport opens', () => {
    getPassport.mockReturnValue(new Promise(() => {}));
    openMap();
    const { count, main } = onlyMain();
    expect(count).toBe(1);
    expect(headings()).toEqual(['Wonders']);
    expect(main.getAttribute('aria-busy')).toBe('true');
    expect(screen.getByText('Opening the wonders…')).toBeTruthy();
  });

  it('opens the map’s wonders from its passport, a binder page each in the order first seen, with the count', async () => {
    openMap();
    await waitFor(() => expect(entries()).toEqual(['lm-colosseum', 'lm-eiffel', 'lm-aachen']));
    expect(getPassport).toHaveBeenCalledWith({ mapId: 'map-1' });
    expect(document.querySelector('[data-wonders-count]').textContent).toBe('3 of 4 seen');
    expect(screen.getByText(/Every landmark seen on Charlie & Alex’s travels/)).toBeTruthy();
    expect(document.querySelector('[data-wonders-passport-link]').getAttribute('href')).toBe('/maps/map-1/passport');
    expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/maps/map-1');
    // Never the same card twice in a row
    const papers = [...document.querySelectorAll('[data-wonder-entry]')].map((e) => e.getAttribute('data-wonder-paper'));
    for (const paper of papers) expect(['kraft', 'chalk', 'corners', 'postcard']).toContain(paper);
    for (let i = 1; i < papers.length; i += 1) expect(papers[i]).not.toBe(papers[i - 1]);
  });

  it('opens under an album’s cover holding the h1, the count and the links, with the first wonders’ models stuck on it', async () => {
    openMap();
    await waitFor(() => expect(entries()).toHaveLength(3));
    const cover = document.querySelector('[data-wonders-cover]');
    expect(cover.querySelector('h1').textContent).toBe('Wonders');
    expect(cover.contains(document.querySelector('[data-wonders-count]'))).toBe(true);
    expect(cover.contains(document.querySelector('[data-wonders-passport-link]'))).toBe(true);
    expect(cover.querySelectorAll('[data-cover-model]').length).toBeGreaterThan(0);
    expect(cover.querySelector('[data-postage-stamp]')).toBeTruthy();
  });

  it('sorts the pages by name or by country', async () => {
    openMap();
    await waitFor(() => expect(entries()).toHaveLength(3));
    const sort = screen.getByLabelText('Sort by');
    fireEvent.change(sort, { target: { value: 'name' } });
    expect(entries()).toEqual(['lm-aachen', 'lm-colosseum', 'lm-eiffel']);
    // France, Germany, Italy
    fireEvent.change(sort, { target: { value: 'country' } });
    expect(entries()).toEqual(['lm-eiffel', 'lm-aachen', 'lm-colosseum']);
  });

  it('lists every landmark still to see in the grey grid under them', async () => {
    openMap();
    await waitFor(() => expect(tiles()).toEqual(['lm-alhambra']));
    expect(screen.getByText('Still to see (1)')).toBeTruthy();
    expect(screen.getByText('Wonders you’ve seen')).toBeTruthy();
  });

  it('says how to start when nothing has been seen yet', async () => {
    getPassport.mockResolvedValue({ passport: { ...PASSPORT, pages: [] } });
    openMap();
    await waitFor(() => expect(document.querySelector('[data-wonders-empty]')).toBeTruthy());
    expect(entries()).toEqual([]);
    expect(tiles()).toHaveLength(4);
    // Nothing to sort
    expect(screen.queryByLabelText('Sort by')).toBeNull();
  });

  it('says so for a map that isn’t there or isn’t shared with you', async () => {
    getPassport.mockRejectedValue(Object.assign(new Error('Not found'), { response: { status: 404 } }));
    openMap();
    expect(await screen.findByText('This map doesn’t exist, or it hasn’t been shared with you.')).toBeTruthy();
    expect(document.querySelector('[data-wonders-passport-link]')).toBeNull();
  });

  it('waits for the landmarks with a spinner for the grid, the pages already showing', async () => {
    useLandmarks.mockReturnValue({ landmarks: [], loading: true, error: null });
    openMap();
    await waitFor(() => expect(entries()).toHaveLength(3));
    expect(screen.getByText('Loading the landmarks…')).toBeTruthy();
    expect(document.querySelector('[data-wonders-count]').textContent).toBe('3 seen');
  });

  // 16 Dec 2026, the user's wish: one map site wide
  it('remembers the map whose wonders are open as the last map', async () => {
    localStorage.clear();
    openMap();
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-1' }));
  });

  describe('your own map’s, at /wonders', () => {
    it('opens your map, found as /map finds it, back to /map', async () => {
      useDefaultMap.mockReturnValue({ mapId: 'map-1', noMap: false, error: null });
      openOwn();
      await waitFor(() => expect(entries()).toHaveLength(3));
      expect(getPassport).toHaveBeenCalledWith({ mapId: 'map-1' });
      expect(screen.getByText('Back to the map').getAttribute('href')).toBe('/map');
    });

    it('with no map at all, offers to set one up', async () => {
      useDefaultMap.mockReturnValue({ mapId: null, noMap: true, error: null });
      openOwn();
      expect(await screen.findByText('You don’t have a map yet.')).toBeTruthy();
      expect(screen.getByText('Set up my map').getAttribute('href')).toBe('/welcome');
      expect(getPassport).not.toHaveBeenCalled();
    });
  });
});
