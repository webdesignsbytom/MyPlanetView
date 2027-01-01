// The map page asks for each thing once as it loads (2 Jan 2027, the browser test run's finding 3,
// the user: "we dont want to double call apis"). The whole data path is the real one: the page
// (useDefaultMap, useTravelMap), the map (MapExperience and its preloads, hooks and tags), the
// map list's and the panels' caches, and the background fetch once signed in
// (useSignedInPreloads), with only the API client answered here, every request it's asked for
// written down. The drawing (the world map, the toolbar, the hover layer) is a stand-in: it asks
// for nothing. What was asked twice: your maps (GET /maps: read by /map's pick of your map, or
// the background fetch, then again by the map's preload for the switcher), the unplaced photos
// (preloaded by the page, then asked again by the map's own list of them as it mounted) and your
// challenges (the background fetch, then the map's challenges tag).
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import MapPage from '@/pages/map/MapPage';
import useSignedInPreloads from '@/hooks/useSignedInPreloads';
import { MAP_BY_ID_PAGE_URL, MAP_PAGE_URL } from '@/utils/constants/routes';
import { clearPanelCache } from '@/utils/data/panelCache';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { renderPage, signedIn } from '../renderPage';

const { asked } = vi.hoisted(() => ({ asked: [] }));

vi.mock('@/api/client', () => {
  const MAP = {
    id: 'map-1',
    name: 'Our trips',
    role: 'OWNER',
    groupType: 'COUPLE',
    splitUk: false,
    visits: [{ countryCode: 'GB', status: 'LIVED' }],
    travellers: [{ id: 't1', name: 'Charlie' }],
    stats: { countries: 1, continents: 1, photos: 0, specialPlaces: 0 },
  };
  // Your maps and the map itself; everything else an empty answer
  const answer = (path) => {
    if (path === '/api/maps') return { maps: [{ id: 'map-1', name: 'Our trips', role: 'OWNER', isDefault: true }] };
    if (path === '/api/maps/map-1') return { map: MAP };
    return {};
  };
  const method = (name) => (path) => {
    asked.push(`${name} ${path}`);
    return Promise.resolve({ data: { status: 'success', data: answer(path.split('?')[0]) } });
  };
  const client = { get: method('GET'), post: method('POST'), put: method('PUT'), patch: method('PATCH'), delete: method('DELETE') };
  return { default: client, httpClient: { request: () => Promise.resolve({ data: {} }) }, apiHost: '', NO_RESPONSE_MESSAGE: 'No response' };
});
vi.mock('@/hooks/useMapViewport', () => ({
  default: () => ({ svgRef: () => {}, handlers: {}, afterTap: (run) => run(), focusOn: () => {}, zoomIn: () => {}, zoomOut: () => {}, reset: () => {} }),
  useViewportZoom: () => false,
}));
vi.mock('@/components/map/WorldMap', () => ({ default: () => <div data-world-map='' /> }));
vi.mock('@/components/map/MapToolbar', () => ({ default: () => <nav data-toolbar='' /> }));
vi.mock('@/components/map/MapHoverLayer', () => ({ default: () => null }));

// The page as App draws it: the background fetch once signed in beside it
function Page() {
  useSignedInPreloads();
  return <MapPage />;
}

const times = (request) => asked.filter((line) => line === request).length;
const twice = () => [...new Set(asked.filter((line, at) => asked.indexOf(line) !== at))];

// Everything in: the map drawn, its loading screen lifted, and the last hooks' requests made
const loaded = () =>
  waitFor(
    () => {
      expect(document.querySelector('[data-world-map]')).not.toBeNull();
      expect(document.querySelector('[data-map-loading]')).toBeNull();
      expect(times('GET /api/maps/map-1/one-shots')).toBe(1);
      expect(times('GET /api/challenges')).toBe(1);
    },
    { timeout: 15000 },
  );

beforeEach(() => {
  asked.length = 0;
  clearPanelCache();
  forgetMapLists();
});

describe('the map page’s requests as it loads', { timeout: 30000 }, () => {
  it('/map, with your map remembered from last time: each asked for once', async () => {
    localStorage.setItem('mpv:defaultMap', JSON.stringify({ userId: 'user-1', mapId: 'map-1' }));
    renderPage(<Page />, { path: MAP_PAGE_URL, auth: signedIn() });
    await loaded();
    expect(times('GET /api/maps')).toBe(1);
    expect(times('GET /api/maps/map-1')).toBe(1);
    expect(times('GET /api/maps/map-1/photos?unplaced=1&limit=60&display=1')).toBe(1);
    expect(twice()).toEqual([]);
  });

  it('/map on a first visit (no map remembered): each asked for once', async () => {
    renderPage(<Page />, { path: MAP_PAGE_URL, auth: signedIn() });
    await loaded();
    expect(times('GET /api/maps')).toBe(1);
    expect(times('GET /api/maps/map-1')).toBe(1);
    expect(twice()).toEqual([]);
  });

  it('a map’s own address: each asked for once', async () => {
    renderPage(<Page />, { path: MAP_BY_ID_PAGE_URL, at: '/maps/map-1', auth: signedIn() });
    await loaded();
    expect(times('GET /api/maps')).toBe(1);
    expect(times('GET /api/maps/map-1')).toBe(1);
    expect(times('GET /api/maps/map-1/trips')).toBe(1);
    expect(twice()).toEqual([]);
  });
});
