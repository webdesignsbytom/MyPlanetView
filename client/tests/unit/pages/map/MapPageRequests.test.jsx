// DISCOVERY (temporary): every GET the map page makes on load, through the real data path
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { waitFor } from '@testing-library/react';
import MapPage from '@/pages/map/MapPage';
import { MAP_PAGE_URL } from '@/utils/constants/routes';
import { clearPanelCache } from '@/utils/data/panelCache';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { renderPage, signedIn } from '../renderPage';

const { asked, answer } = vi.hoisted(() => {
  const asked = [];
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
  const answer = (path) => {
    if (path === '/api/maps') return { maps: [{ id: 'map-1', name: 'Our trips', role: 'OWNER', isDefault: true }] };
    if (path === '/api/maps/map-1') return { map: MAP };
    return {};
  };
  return { asked, answer };
});

vi.mock('@/api/client', () => {
  const reply = (path) => Promise.resolve({ data: { status: 'success', data: answer(path.split('?')[0]) } });
  const client = {
    get: (path) => {
      asked.push(`GET ${path}`);
      return reply(path);
    },
    post: (path) => {
      asked.push(`POST ${path}`);
      return reply(path);
    },
    put: (path) => {
      asked.push(`PUT ${path}`);
      return reply(path);
    },
    patch: (path) => {
      asked.push(`PATCH ${path}`);
      return reply(path);
    },
    delete: (path) => {
      asked.push(`DELETE ${path}`);
      return reply(path);
    },
  };
  return { default: client, httpClient: { request: vi.fn(() => Promise.resolve({ data: {} })) }, apiHost: '', NO_RESPONSE_MESSAGE: 'No response' };
});
vi.mock('@/hooks/useMapViewport', () => ({
  default: () => ({ svgRef: () => {}, handlers: {}, afterTap: (run) => run(), focusOn: vi.fn(), zoomIn: vi.fn(), zoomOut: vi.fn(), reset: vi.fn() }),
  useViewportZoom: () => false,
}));
vi.mock('@/components/map/WorldMap', () => ({ default: () => <div data-world-map='' /> }));
vi.mock('@/components/map/MapToolbar', () => ({ default: () => <nav data-toolbar='' /> }));
vi.mock('@/components/map/MapHoverLayer', () => ({ default: () => null }));

beforeEach(() => {
  asked.length = 0;
  clearPanelCache();
  forgetMapLists();
});

describe('the map page’s requests on load', { timeout: 30000 }, () => {
  it('lists them', async () => {
    renderPage(<MapPage />, { path: MAP_PAGE_URL, auth: signedIn() });
    await waitFor(() => expect(document.querySelector('[data-world-map]')).not.toBeNull(), { timeout: 15000 });
    await new Promise((resolve) => setTimeout(resolve, 3000));
    const { writeFileSync } = await import('node:fs');
    writeFileSync('C:/Users/User/AppData/Local/Temp/claude/s/780020428671/scratchpad/asked.txt', asked.join('\n'));
  });
});
