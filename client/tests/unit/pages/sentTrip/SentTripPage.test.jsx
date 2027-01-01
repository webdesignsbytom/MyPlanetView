import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import SentTripPage from '@/pages/sentTrip/SentTripPage';
import { acceptTripOffer, declineTripOffer, getTripOffer } from '@/api/tripOffersApi';
import { continueTravelCopy } from '@/api/travelCopiesApi';
import { forgetMapLists, myMaps } from '@/utils/map/mapListCache';
import { clearPanelCache, recall, remember } from '@/utils/data/panelCache';
import { SENT_TRIP_PAGE_URL } from '@/utils/constants/routes';
import { authValue, elsewhere, headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/tripOffersApi', () => ({ acceptTripOffer: vi.fn(), declineTripOffer: vi.fn(), getTripOffer: vi.fn() }));
vi.mock('@/api/travelCopiesApi', () => ({ continueTravelCopy: vi.fn() }));
vi.mock('@/utils/map/mapListCache', () => ({ forgetMapLists: vi.fn(), myMaps: { load: vi.fn() } }));

const TOKEN = 'tok-abcdefghijklmnopqrstuvwxyz';
const AT = `/sent-trip/${TOKEN}`;
const open = (auth = authValue(), at = AT) => renderPage(<SentTripPage />, { path: SENT_TRIP_PAGE_URL, at, auth });
const offer = (over = {}) => ({
  id: 'offer-1',
  email: 'test@myplanetview.local',
  name: 'Charlie',
  from: 'Alex Morgan',
  trip: { title: 'Spain at Easter', status: 'COMPLETED', startDate: '2010-04-01', endDate: '2010-04-08', countryCodes: ['ES'] },
  photos: 2,
  moments: 1,
  forYou: false,
  ...over,
});
const copy = (over = {}) => ({ id: 'copy-1', status: 'DONE', toMap: { id: 'map-home', name: 'Charlie’s travels' }, photos: 2, progress: { done: 2, copied: 2, skipped: 0 }, ...over });
const MAPS = [
  { id: 'map-home', name: 'Charlie’s travels', role: 'OWNER', isDefault: true },
  { id: 'map-shared', name: 'The Morgans', role: 'VIEWER' },
  { id: 'map-couple', name: 'Us two', role: 'CO_OWNER' },
];

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  myMaps.load.mockResolvedValue(MAPS);
});

describe('SentTripPage', () => {
  it('has one main, labelled by its h1', () => {
    getTripOffer.mockReturnValue(new Promise(() => {}));
    open();
    const { count, main } = onlyMain();
    expect(count).toBe(1);
    expect(main.getAttribute('aria-labelledby')).toBe('sent-trip-heading');
    expect(headings()).toEqual(['A trip for your map']);
  });

  it('signed out: says what was sent, and sign-up carries the token along', async () => {
    getTripOffer.mockResolvedValue({ offer: offer() });
    open();
    expect(await screen.findByText('Alex Morgan sent you a copy of “Spain at Easter”, for Charlie.')).toBeTruthy();
    expect(getTripOffer).toHaveBeenCalledWith(TOKEN);
    expect(document.querySelector('[data-sent-trip-what]').textContent).toContain('2 photos, 1 trip and 1 moment');
    fireEvent.click(screen.getByText('Create an account'));
    expect(JSON.parse(elsewhere().textContent)).toEqual({ from: AT, tripOffer: { token: TOKEN, email: 'test@myplanetview.local', name: 'Charlie' } });
  });

  it('says so when the link no longer works', async () => {
    getTripOffer.mockRejectedValue(new Error('404'));
    open();
    expect(await screen.findByText(/This link has expired or has already been used/)).toBeTruthy();
  });

  it('signed in with another address: says which one it went to', async () => {
    getTripOffer.mockResolvedValue({ offer: offer({ forYou: false }) });
    open(signedIn({ email: 'other@example.com' }));
    expect(await screen.findByText(/This trip was sent to test@myplanetview.local/)).toBeTruthy();
    expect(document.querySelector('[data-sent-trip-actions]')).toBeNull();
  });

  it('yours: saves it to a map you own or co-own, and copies until it is done', async () => {
    getTripOffer.mockResolvedValue({ offer: offer({ forYou: true }) });
    acceptTripOffer.mockResolvedValue({ copy: copy({ status: 'APPROVED', progress: { done: 1, copied: 1, skipped: 0 } }) });
    continueTravelCopy.mockResolvedValue({ request: copy() });
    open(signedIn());
    await waitFor(() => expect(document.querySelector('[data-sent-trip-actions]')).toBeTruthy());
    const select = document.querySelector('select');
    expect([...select.options].map((o) => o.textContent)).toEqual(['Charlie’s travels', 'Us two']);
    fireEvent.change(select, { target: { value: 'map-couple' } });
    fireEvent.click(screen.getByText('Save to my map'));
    await waitFor(() => expect(document.querySelector('[data-sent-trip-done]')).toBeTruthy());
    expect(acceptTripOffer).toHaveBeenCalledWith({ token: TOKEN, mapId: 'map-couple' });
    expect(continueTravelCopy).toHaveBeenCalledWith('copy-1');
    expect(forgetMapLists).toHaveBeenCalled();
    expect(document.querySelector('[data-sent-trip-done]').textContent).toContain('Saved to “Charlie’s travels”: Copied 2 photos');
  });

  // 1 Jan 2027, the browser test run's finding 31 (/scan's photos didn't show on the map): each
  // run adds photos and moments to the map, so what the map page kept of it goes
  it('yours: once saved and after each run, drops what the map page kept of that map, and only that map', async () => {
    const album = (mapId) => `photos:${JSON.stringify([mapId, null, null, null, false, 30, true])}`;
    getTripOffer.mockResolvedValue({ offer: offer({ forYou: true }) });
    acceptTripOffer.mockResolvedValue({ copy: copy({ status: 'APPROVED', toMap: { id: 'map-couple', name: 'Us two' }, progress: { done: 1, copied: 1, skipped: 0 } }) });
    let runDone;
    continueTravelCopy.mockImplementation(
      () =>
        new Promise((resolve) => {
          runDone = () => resolve({ request: copy({ toMap: { id: 'map-couple', name: 'Us two' } }) });
        }),
    );
    remember(album('map-couple'), { photos: [], nextCursor: null, total: 0 });
    remember('photo-groups:map:map-couple', { total: 0 });
    remember(album('map-home'), { photos: [], nextCursor: null, total: 4 });
    open(signedIn());
    await waitFor(() => expect(document.querySelector('[data-sent-trip-actions]')).toBeTruthy());
    fireEvent.change(document.querySelector('select'), { target: { value: 'map-couple' } });
    fireEvent.click(screen.getByText('Save to my map'));
    await waitFor(() => expect(runDone).toBeTypeOf('function'));
    expect(recall(album('map-couple'))).toBeNull();
    expect(recall('photo-groups:map:map-couple')).toBeNull();
    // The map page opened meanwhile, say: the run's answer drops its copy again
    remember(album('map-couple'), { photos: [], nextCursor: null, total: 1 });
    runDone();
    await waitFor(() => expect(document.querySelector('[data-sent-trip-done]')).toBeTruthy());
    expect(recall(album('map-couple'))).toBeNull();
    expect(recall(album('map-home'))).toEqual({ photos: [], nextCursor: null, total: 4 });
  });

  it('yours, from Your maps: names it by its id, and "No thanks" saves nothing', async () => {
    const id = '0b6c1d6e-1f7a-4a53-9a5e-2f8d6f1c9a10';
    getTripOffer.mockResolvedValue({ offer: offer({ forYou: true }) });
    declineTripOffer.mockResolvedValue({ message: 'ok' });
    open(signedIn(), `/sent-trip/${id}`);
    fireEvent.click(await screen.findByText('No thanks'));
    expect(await screen.findByText('No problem: nothing was saved.')).toBeTruthy();
    expect(declineTripOffer).toHaveBeenCalledWith({ id });
    expect(acceptTripOffer).not.toHaveBeenCalled();
  });
});
