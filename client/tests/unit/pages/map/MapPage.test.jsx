import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { HeadProvider } from 'react-head';
import { Link, MemoryRouter, Route, Routes } from 'react-router-dom';
import { AuthContext } from '@/auth/AuthContext';
import MapPage from '@/pages/map/MapPage';
import useTravelMap from '@/hooks/useTravelMap';
import { preloadPhotoPage } from '@/hooks/usePhotoPage';
import { preloadLandmarks } from '@/hooks/useLandmarks';
import { myMaps } from '@/utils/map/mapListCache';
import { MAP_BY_ID_PAGE_URL, MAP_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/hooks/useTravelMap', () => ({ default: vi.fn() }));
vi.mock('@/hooks/useMapSettings', () => ({ default: () => ({ settings: { style: 'animated', landmarkPins: 'stamped' }, updateSetting: vi.fn() }) }));
vi.mock('@/hooks/usePhotoPage', () => ({ preloadPhotoPage: vi.fn() }));
vi.mock('@/hooks/useLandmarks', () => ({ preloadLandmarks: vi.fn() }));
vi.mock('@/utils/map/mapListCache', () => ({ myMaps: { load: vi.fn() } }));
// The map itself is MapExperience's own test's: a stand-in that names what it was given
vi.mock('@/components/map/MapExperience', () => ({
  default: ({ map, role, shareCode, currentUser }) => (
    <main id='main-content' data-map-experience={map.id} data-role={role} data-share={shareCode ?? ''} data-user={currentUser?.id ?? ''}>
      <h1>{map.name}</h1>
    </main>
  ),
}));

const MAP = { id: 'map-1', name: 'Charlie & Alex’s travels', role: 'OWNER' };
const state = (over = {}) => ({ map: null, trips: [], error: null, ...over });

const openDefault = () => renderPage(<MapPage />, { path: MAP_PAGE_URL, auth: signedIn() });
const openById = (id = 'map-7') => renderPage(<MapPage />, { path: MAP_BY_ID_PAGE_URL, at: `/maps/${id}`, auth: signedIn() });

// The map's and trip's code is lazy: on a busy machine it takes more than waitFor's second
const LAZY = { timeout: 8000 };

beforeEach(() => {
  vi.clearAllMocks();
  useTravelMap.mockReturnValue(state());
  myMaps.load.mockResolvedValue([]);
});

describe('MapPage', { timeout: 20000 }, () => {
  it('shows one main with a loading screen while the map comes', () => {
    myMaps.load.mockReturnValue(new Promise(() => {}));
    openDefault();
    const { count, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(document.querySelector('main [role="status"]').textContent).toBe('Loading');
    expect(document.querySelector('main [role="progressbar"]')).not.toBeNull();
    // The page always has its h1: a hidden one while loading, the map's name once it opens
    expect(headings()).toEqual(['Opening your map']);
    expect(document.querySelector('h1').className).toContain('sr-only');
  });

  it('/map opens your own default map and remembers it', async () => {
    myMaps.load.mockResolvedValue([{ id: 'shared', role: 'VIEWER' }, { id: 'map-1', role: 'OWNER', isDefault: true }]);
    useTravelMap.mockImplementation((mapId) => state(mapId === 'map-1' ? { map: MAP } : {}));
    openDefault();
    await waitFor(() => expect(document.querySelector('[data-map-experience]')?.getAttribute('data-map-experience')).toBe('map-1'), LAZY);
    expect(myMaps.load).toHaveBeenCalledWith('user-1');
    expect(JSON.parse(localStorage.getItem('mpv:defaultMap'))).toEqual({ userId: 'user-1', mapId: 'map-1' });
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual([MAP.name]);
    expect(document.querySelector('[data-map-experience]').getAttribute('data-user')).toBe('user-1');
    // Everything starts together: the unplaced photos, and the landmarks when pins show at once
    expect(preloadPhotoPage).toHaveBeenCalledWith(expect.objectContaining({ mapId: 'map-1', unplaced: true }));
    expect(preloadLandmarks).toHaveBeenCalled();
  });

  it('/map starts with the map remembered from last time while the list confirms it', () => {
    localStorage.setItem('mpv:defaultMap', JSON.stringify({ userId: 'user-1', mapId: 'map-1' }));
    myMaps.load.mockReturnValue(new Promise(() => {}));
    openDefault();
    expect(useTravelMap).toHaveBeenCalledWith('map-1', expect.anything());
  });

  // 16 Dec 2026, the user's wish: "Once a map is selected we need to make sure its the one used
  // site wide": the third map, opened from the switcher, is the one the site bar's "My map" opens
  it('/map opens the map you last had open, while the list still has it, at once', async () => {
    localStorage.clear();
    localStorage.setItem('mpv:lastMap', JSON.stringify({ userId: 'user-1', mapId: 'map-3' }));
    myMaps.load.mockResolvedValue([{ id: 'map-1', role: 'OWNER', isDefault: true }, { id: 'map-2', role: 'OWNER' }, { id: 'map-3', role: 'OWNER' }]);
    useTravelMap.mockImplementation((mapId) => state(mapId === 'map-3' ? { map: { ...MAP, id: 'map-3', name: 'Third map' } } : {}));
    openDefault();
    await waitFor(() => expect(document.querySelector('[data-map-experience]')?.getAttribute('data-map-experience')).toBe('map-3'), LAZY);
    await waitFor(() => expect(myMaps.load).toHaveBeenCalled());
    // Asked for at once, and never your main map's
    expect(useTravelMap.mock.calls.map(([mapId]) => mapId).filter(Boolean)).toEqual(expect.arrayContaining(['map-3']));
    expect(useTravelMap).not.toHaveBeenCalledWith('map-1', expect.anything());
    // Your main map is still noted as your main one
    expect(JSON.parse(localStorage.getItem('mpv:defaultMap'))).toEqual({ userId: 'user-1', mapId: 'map-1' });
  });

  it('/map opens your main map when the map last open is no longer one you can open', async () => {
    localStorage.clear();
    localStorage.setItem('mpv:lastMap', JSON.stringify({ userId: 'user-1', mapId: 'gone' }));
    myMaps.load.mockResolvedValue([{ id: 'map-1', role: 'OWNER', isDefault: true }]);
    useTravelMap.mockImplementation((mapId) => state(mapId === 'map-1' ? { map: MAP } : { error: mapId === 'gone' ? 'Gone.' : null }));
    openDefault();
    await waitFor(() => expect(document.querySelector('[data-map-experience]')?.getAttribute('data-map-experience')).toBe('map-1'), LAZY);
    expect(screen.queryByText('Gone.')).toBeNull();
  });

  it('from a map’s own address, the site bar’s “My map” keeps that map', async () => {
    localStorage.clear();
    myMaps.load.mockResolvedValue([{ id: 'map-1', role: 'OWNER', isDefault: true }, { id: 'map-3', role: 'OWNER' }]);
    const maps = { 'map-1': MAP, 'map-3': { ...MAP, id: 'map-3', name: 'Third map' } };
    useTravelMap.mockImplementation((mapId) => state(maps[mapId] ? { map: maps[mapId] } : {}));
    // As App has it: /map and /maps/:mapId the same page
    render(
      <HeadProvider>
        <AuthContext.Provider value={signedIn()}>
          <MemoryRouter initialEntries={['/maps/map-3']}>
            <Link to={MAP_PAGE_URL}>My map</Link>
            <Routes>
              <Route path={MAP_PAGE_URL} element={<MapPage />} />
              <Route path={MAP_BY_ID_PAGE_URL} element={<MapPage />} />
            </Routes>
          </MemoryRouter>
        </AuthContext.Provider>
      </HeadProvider>,
    );
    await waitFor(() => expect(document.querySelector('[data-map-experience]')?.getAttribute('data-map-experience')).toBe('map-3'), LAZY);
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-3' }));
    useTravelMap.mockClear();
    fireEvent.click(screen.getByText('My map'));
    await waitFor(() => expect(myMaps.load).toHaveBeenCalled());
    await waitFor(() => expect(document.querySelector('[data-map-experience]')?.getAttribute('data-map-experience')).toBe('map-3'), LAZY);
    expect(useTravelMap).not.toHaveBeenCalledWith('map-1', expect.anything());
  });

  it('a map remembered for someone else is not used', () => {
    localStorage.setItem('mpv:defaultMap', JSON.stringify({ userId: 'someone-else', mapId: 'map-1' }));
    myMaps.load.mockReturnValue(new Promise(() => {}));
    openDefault();
    expect(useTravelMap).not.toHaveBeenCalledWith('map-1', expect.anything());
  });

  it('with no map at all, offers to set one up', async () => {
    myMaps.load.mockResolvedValue([]);
    openDefault();
    expect(await screen.findByText('No map yet')).toBeTruthy();
    expect(screen.getByText('Set up my map').getAttribute('href')).toBe('/welcome');
    expect(onlyMain().count).toBe(1);
    expect(headings()).toEqual(['No map yet']);
  });

  it('when the map list fails, says why', async () => {
    myMaps.load.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Maps are resting.' }));
    openDefault();
    expect(await screen.findByText('Maps are resting.')).toBeTruthy();
    expect(headings()).toEqual(['This map can’t be opened']);
    // Already on your own map: no link to it
    expect(screen.queryByText('Go to your own map')).toBeNull();
  });

  it('/maps/:mapId opens that map, without reading the list', async () => {
    useTravelMap.mockReturnValue(state({ map: { ...MAP, id: 'map-7', role: 'VIEWER' } }));
    openById();
    await waitFor(() => expect(document.querySelector('[data-map-experience]')).toBeTruthy(), LAZY);
    expect(useTravelMap).toHaveBeenCalledWith('map-7', { optimistic: true });
    expect(myMaps.load).not.toHaveBeenCalled();
    expect(document.querySelector('[data-map-experience]').getAttribute('data-role')).toBe('VIEWER');
  });

  // 14 Dec 2026, the user's wish: the site bar's "Passport" opens the map last open here first
  it('notes the map open, its own address or /map, as the last one this user had open', async () => {
    localStorage.clear();
    useTravelMap.mockReturnValue(state({ map: { ...MAP, id: 'map-7' } }));
    const { unmount } = openById();
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-7' }), LAZY);
    unmount();
    myMaps.load.mockResolvedValue([{ id: 'map-1', role: 'OWNER', isDefault: true }]);
    useTravelMap.mockImplementation((mapId) => state(mapId === 'map-1' ? { map: MAP } : {}));
    openDefault();
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'map-1' }), LAZY);
  });

  it('notes nothing while the map is still loading, or when it can’t be opened', async () => {
    localStorage.clear();
    const { unmount } = openById();
    unmount();
    useTravelMap.mockReturnValue(state({ error: 'This map doesn’t exist, or it hasn’t been shared with you.' }));
    openById('map-9');
    await screen.findByText('This map doesn’t exist, or it hasn’t been shared with you.');
    expect(localStorage.getItem('mpv:lastMap')).toBeNull();
  });

  it('a map that can’t be opened says why and links to your own', async () => {
    useTravelMap.mockReturnValue(state({ error: 'This map doesn’t exist, or it hasn’t been shared with you.' }));
    openById();
    expect(await screen.findByText('This map doesn’t exist, or it hasn’t been shared with you.')).toBeTruthy();
    expect(screen.getByText('Go to your own map').getAttribute('href')).toBe('/map');
    expect(onlyMain().count).toBe(1);
  });

  it('an unverified user’s visit changes wait for the server', () => {
    renderPage(<MapPage />, { path: MAP_BY_ID_PAGE_URL, at: '/maps/map-7', auth: signedIn({ emailVerified: false }) });
    expect(useTravelMap).toHaveBeenCalledWith('map-7', { optimistic: false });
  });
});

// A look for each reason the map can't be opened (9 Dec 2026, the user's wish; MapCantOpen.test.jsx
// tests the looks): the page passes the reason that goes with the error it shows
describe('MapPage: why the map can’t be opened', () => {
  it('a map not found or not shared is the lost luggage tag, with the way to your own map', async () => {
    useTravelMap.mockReturnValue(state({ error: 'That map doesn’t exist, or it hasn’t been shared with you.', errorReason: 'notFound' }));
    openById();
    expect(await screen.findByText('Lost luggage')).toBeTruthy();
    expect(document.querySelector('[data-cant-open]').getAttribute('data-cant-open')).toBe('notFound');
    expect(screen.getByText('Go to your own map').getAttribute('href')).toBe('/map');
    expect(onlyMain().count).toBe(1);
  });

  it('a session that ended is the expired boarding pass', async () => {
    useTravelMap.mockReturnValue(state({ error: 'No valid session found.', errorReason: 'session' }));
    openById();
    expect(await screen.findByText('Pass expired')).toBeTruthy();
    expect(screen.getByText('Sign in again')).toBeTruthy();
  });

  it('a map list that got no answer is the departures board, the reason from the list', async () => {
    myMaps.load.mockRejectedValue(
      Object.assign(new Error('Network Error'), { request: {}, friendlyMessage: 'No response from the server. Please try again.' }),
    );
    openDefault();
    expect(await screen.findByText('Flight delayed')).toBeTruthy();
    expect(headings()).toEqual(['Flight delayed']);
    // Already on your own map's address: no link to it
    expect(screen.queryByText('Go to your own map')).toBeNull();
  });

  it('anything else keeps the plain card', async () => {
    useTravelMap.mockReturnValue(state({ error: 'An unexpected server error occurred.', errorReason: null }));
    openById();
    expect(await screen.findByText('An unexpected server error occurred.')).toBeTruthy();
    expect(headings()).toEqual(['This map can’t be opened']);
  });
});
