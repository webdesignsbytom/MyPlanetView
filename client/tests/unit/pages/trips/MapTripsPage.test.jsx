// The map's trips page (src/pages/trips/MapTripsPage.jsx; 21 Dec 2026, the user's wish: "a new page
// for all trips. That we go to if we click the button on the individual trip page").
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import MapTripsPage from '@/pages/trips/MapTripsPage';
import { getMapTrips } from '@/api/travelApi';
import useDefaultMap from '@/hooks/useDefaultMap';
import { clearPanelCache } from '@/utils/data/panelCache';
import { MAP_TRIPS_PAGE_URL, TRIPS_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/travelApi', () => ({ getMapTrips: vi.fn() }));
vi.mock('@/hooks/useDefaultMap', () => ({ default: vi.fn() }));

const MAP = { id: 'm1', name: 'Charlie & Alex’s travels' };
const TRIPS = [
  { id: 't-done', title: 'Italian summer', status: 'COMPLETED', startDate: '2025-07-01', endDate: '2025-07-10', stopCount: 2, photoCount: 4, countryCodes: ['IT'] },
  { id: 't-japan', title: 'Japan in spring', status: 'PLANNED', startDate: '2027-04-01', stopCount: 3, photoCount: 0, countryCodes: ['JP'] },
  { id: 't-norway', title: 'Norway', status: 'ACTIVE', startDate: '2026-11-20', stopCount: 1, photoCount: 2, countryCodes: ['NO'] },
];

const open = () => renderPage(<MapTripsPage />, { path: MAP_TRIPS_PAGE_URL, at: '/maps/m1/trips', auth: signedIn() });
const openOwn = () => renderPage(<MapTripsPage />, { path: TRIPS_PAGE_URL, at: '/trips', auth: signedIn() });
const ticketIds = (group) => [...document.querySelectorAll(`[data-trip-group="${group}"] [data-map-trip]`)].map((t) => t.getAttribute('data-map-trip'));

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  localStorage.removeItem('mpv:lastMap');
  getMapTrips.mockResolvedValue({ trips: TRIPS, map: MAP });
  useDefaultMap.mockReturnValue({ mapId: null, noMap: false, error: null });
});

describe('MapTripsPage', () => {
  it('has one main labelled by its one h1, busy with the trips’ loading stamp while they load', () => {
    getMapTrips.mockReturnValue(new Promise(() => {}));
    open();
    // A map in its address: your own isn't looked for
    expect(useDefaultMap).toHaveBeenCalledWith(false);
    const { count, main } = onlyMain();
    expect(count).toBe(1);
    expect(headings()).toEqual(['All trips']);
    expect(document.getElementById(main.getAttribute('aria-labelledby')).textContent).toBe('All trips');
    expect(main.getAttribute('aria-busy')).toBe('true');
    expect(document.querySelector('[data-list-loading="trips"]')).toBeTruthy();
    expect(getMapTrips).toHaveBeenCalledWith('m1');
  });

  it('draws its top on the page’s paper: the way back, the map’s name between gold lines, the swash, the count', async () => {
    open();
    const summary = await screen.findByText('3 trips: 2 coming up, 1 past.');
    const header = document.querySelector('[data-map-trips-header]');
    expect(header.closest('[data-atlas-card]')).toBeNull();
    expect(header.className).toContain('text-ground-ink');
    expect(header.querySelector('[data-map-trips-back]').getAttribute('href')).toBe('/maps/m1');
    expect(header.querySelector('[data-map-trips-back]').textContent).toBe('Back to the map');
    expect(header.querySelector('[data-kicker-words]').textContent).toBe('Charlie & Alex’s travels');
    expect(header.querySelector('h1').nextElementSibling.getAttribute('data-gold-swash')).toBe('');
    const main = onlyMain().main;
    expect(main.getAttribute('aria-busy')).toBeNull();
    expect(main.getAttribute('aria-describedby')).toBe(summary.id);
    // Its document title names the map
    await waitFor(() => expect(document.title).toContain('Trips: Charlie & Alex’s travels'));
  });

  it('lists the trips coming up, on the go first, then the past ones, each a ticket opening its trip', async () => {
    open();
    await screen.findByText('3 trips: 2 coming up, 1 past.');
    expect([...document.querySelectorAll('[data-trip-group] h2')].map((h) => h.firstChild.textContent)).toEqual(['Coming up', 'Past trips']);
    expect(document.querySelector('[data-trip-group="coming"] [data-trip-group-count]').textContent).toBe(', 2');
    expect(ticketIds('coming')).toEqual(['t-norway', 't-japan']);
    expect(ticketIds('past')).toEqual(['t-done']);
    expect(document.querySelector('[data-map-trip="t-japan"] a').getAttribute('href')).toBe('/trips/t-japan');
  });

  // 1 Jan 2027, the user's wish: "each trip section needs limiting at 10 items and then having a load
  // more button"
  it('shows each group’s first ten, then ten more each press of “Show more trips”, focusing the first new one', async () => {
    const many = (status, n) =>
      Array.from({ length: n }, (_, i) => ({
        id: `${status}-${i + 1}`,
        title: `${status} trip ${i + 1}`,
        status,
        startDate: `20${status === 'COMPLETED' ? 10 : 30}-01-${String(i + 1).padStart(2, '0')}`,
        stopCount: 1,
        photoCount: 0,
        countryCodes: ['FR'],
      }));
    getMapTrips.mockResolvedValue({ trips: [...many('PLANNED', 6), ...many('COMPLETED', 23)], map: MAP });
    open();
    await screen.findByText('29 trips: 6 coming up, 23 past.');
    const group = (key) => document.querySelector(`[data-trip-group="${key}"]`);
    const more = (key) => [...group(key).querySelectorAll('button')].find((b) => b.textContent === 'Show more trips') || null;
    // Six coming up: all of them, no button
    expect(ticketIds('coming')).toHaveLength(6);
    expect(more('coming')).toBeNull();
    // Twenty-three past: the first ten, the count still all of them, the site's navy button under them
    expect(ticketIds('past')).toHaveLength(10);
    expect(group('past').querySelector('[data-trip-group-count]').textContent).toBe(', 23');
    expect(more('past').className).toContain('btn-paper');
    expect(group('past').querySelector('ul').nextElementSibling).toBe(more('past'));
    fireEvent.click(more('past'));
    expect(ticketIds('past')).toHaveLength(20);
    // Newest first: the eleventh newest is the 13th of January
    expect(document.activeElement.textContent).toBe('COMPLETED trip 13');
    fireEvent.click(more('past'));
    expect(ticketIds('past')).toHaveLength(23);
    expect(document.activeElement.textContent).toBe('COMPLETED trip 3');
    expect(more('past')).toBeNull();
  });

  // 21 Dec 2026, the user's wish: "add the back to map cta at the bottom"
  it('ends with every page’s banner back to the map, under the trips', async () => {
    open();
    await screen.findByText('3 trips: 2 coming up, 1 past.');
    const banner = document.querySelector('section[data-call-to-action]');
    expect(banner.className).toContain('stub-ticket');
    expect(banner.querySelector('h2').textContent).toBe('Back to the map');
    expect(banner.textContent).toContain('See where these trips went on Charlie & Alex’s travels.');
    expect(banner.querySelector('a').getAttribute('href')).toBe('/maps/m1');
    // Last on the page, after the past trips
    expect(banner.previousElementSibling.getAttribute('data-trip-group')).toBe('past');
  });

  it('has no banner while the trips load, or when they can’t', async () => {
    getMapTrips.mockReturnValue(new Promise(() => {}));
    const { unmount } = open();
    expect(document.querySelector('[data-call-to-action]')).toBeNull();
    unmount();
    clearPanelCache();
    getMapTrips.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Map not found.' }));
    open();
    await screen.findByText('Map not found.');
    expect(document.querySelector('[data-call-to-action]')).toBeNull();
  });

  // The footer's "Trips" (21 Dec 2026, the user's wish): your own map's, found as /map finds it
  it('opens your own map’s trips at /trips, its way back to /map', async () => {
    useDefaultMap.mockReturnValue({ mapId: 'm1', noMap: false, error: null });
    openOwn();
    await screen.findByText('3 trips: 2 coming up, 1 past.');
    expect(useDefaultMap).toHaveBeenCalledWith(true);
    expect(getMapTrips).toHaveBeenCalledWith('m1');
    expect(document.querySelector('[data-map-trips-back]').getAttribute('href')).toBe('/map');
    expect(ticketIds('coming')).toEqual(['t-norway', 't-japan']);
    expect(document.querySelector('[data-call-to-action] a').getAttribute('href')).toBe('/map');
  });

  it('waits for your map at /trips before asking for its trips', () => {
    openOwn();
    expect(document.querySelector('[data-list-loading="trips"]')).toBeTruthy();
    expect(getMapTrips).not.toHaveBeenCalled();
  });

  it('offers to set up a map at /trips when you have none', () => {
    useDefaultMap.mockReturnValue({ mapId: null, noMap: true, error: null });
    openOwn();
    expect(screen.getByText('You don’t have a map yet.')).toBeTruthy();
    expect(screen.getByText('Set up my map').getAttribute('href')).toBe('/welcome');
    expect(getMapTrips).not.toHaveBeenCalled();
  });

  it('notes the map as the one last open', async () => {
    open();
    await screen.findByText('3 trips: 2 coming up, 1 past.');
    await waitFor(() => expect(JSON.parse(localStorage.getItem('mpv:lastMap'))).toEqual({ userId: 'user-1', mapId: 'm1' }));
  });

  it('says so with no trips, and when the map can’t be opened', async () => {
    getMapTrips.mockResolvedValue({ trips: [], map: MAP });
    const { unmount } = open();
    expect(await screen.findByText('No trips on this map yet.')).toBeTruthy();
    expect(document.querySelector('[data-map-trips-empty]')).toBeTruthy();
    unmount();
    clearPanelCache();
    getMapTrips.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Map not found.' }));
    open();
    expect(await screen.findByText('Map not found.')).toBeTruthy();
    expect(document.querySelector('[data-trip-group]')).toBeNull();
  });
});
