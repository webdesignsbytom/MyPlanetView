// The photo scan from a folder (job 17; src/pages/scan/ScanPage.jsx): step 1 reads the folder
// here (scanPhotos, tested on its own), step 2 colours the countries in with their first
// visits, step 3 uploads the chosen countries' photos under the plan, with the upgrade dialog.
import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import ScanPage from '@/pages/scan/ScanPage';
import { createStop, createTrip, getMap, getMapTrips, getMyMaps, quickFillVisits } from '@/api/travelApi';
import { getScannedPhotos } from '@/api/importsApi';
import { scanPhotos } from '@/utils/scan/photoScan';
import { runScanUpload } from '@/utils/scan/runScanUpload';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { trackCountriesMarked } from '@/utils/analytics/siteActions';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useUpgradeDialog from '@/hooks/useUpgradeDialog';
import { SCAN_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/travelApi', () => ({ getMap: vi.fn(), getMapTrips: vi.fn(), getMyMaps: vi.fn(), quickFillVisits: vi.fn(), createTrip: vi.fn(), createStop: vi.fn() }));
vi.mock('@/api/importsApi', () => ({ getScannedPhotos: vi.fn() }));
vi.mock('@/utils/scan/photoScan', async (original) => ({ ...(await original()), scanPhotos: vi.fn() }));
vi.mock('@/utils/scan/runScanUpload', () => ({ runScanUpload: vi.fn() }));
vi.mock('@/utils/map/mapListCache', () => ({ forgetMapLists: vi.fn() }));
vi.mock('@/utils/analytics/siteActions', async (original) => ({ ...(await original()), trackCountriesMarked: vi.fn(), trackPhotosUploaded: vi.fn() }));
vi.mock('@/hooks/useMustVerifyEmail', () => ({ default: vi.fn(() => false) }));
vi.mock('@/hooks/useUpgradeDialog', async (original) => ({ ...(await original()), default: vi.fn() }));

const MAPS = [
  { id: 'm-1', name: 'My map', role: 'OWNER' },
  { id: 'm-2', name: 'Our trips', role: 'CO_OWNER' },
  { id: 'm-3', name: 'Jo’s map', role: 'EDITOR' },
];
const jpg = (name) => new File(['x'], name, { type: 'image/jpeg' });
const photo = (key, country, day) => ({ file: jpg(`${key}.jpg`), key, takenAt: `${day}T12:00:00.000Z`, day, latitude: 1, longitude: 1, country, nation: null });
// France: three photos, one on the map from an earlier scan, room for one more of its 30
const FOUND = [photo('fr-1', 'FR', '2015-03-12'), photo('fr-2', 'FR', '2016-04-01'), photo('fr-3', 'FR', '2019-04-02'), photo('it-1', 'IT', '2012-08-01')];
const RESULT = { total: 6, read: 6, others: 1, noLocation: 1, atSea: 1, found: FOUND, stopped: false };
const mapDetail = (id) => ({
  map: { id, role: id === 'm-1' ? 'OWNER' : 'CO_OWNER', splitUk: false, visits: [{ countryCode: 'FR', status: 'VISITED' }], photoCounts: { FR: 29 }, uploadRules: { photosPerCountry: 30 } },
});

let upgrade;
const open = (at = SCAN_PAGE_URL) => renderPage(<ScanPage />, { path: SCAN_PAGE_URL, at, auth: signedIn() });
const pickFolder = (files = [jpg('a.jpg')]) => {
  fireEvent.change(document.querySelector('[data-scan-folder]'), { target: { files } });
  return files;
};
const countries = () => [...document.querySelectorAll('[data-scan-country]')].map((li) => li.getAttribute('data-scan-country'));
const colourIn = async () => {
  await waitFor(() => expect(countries()).toEqual(['IT', 'FR']));
  fireEvent.click(await screen.findByText('Colour in 2 countries'));
  await screen.findByText('1 country coloured in, 2 countries given their first visit from your photos.');
};

beforeEach(() => {
  vi.clearAllMocks();
  upgrade = { open: vi.fn(), fromError: vi.fn(() => false), available: true };
  useUpgradeDialog.mockReturnValue(upgrade);
  useMustVerifyEmail.mockReturnValue(false);
  getMyMaps.mockResolvedValue({ maps: MAPS });
  getMap.mockImplementation((id) => Promise.resolve(mapDetail(id)));
  getMapTrips.mockResolvedValue({ trips: [] });
  getScannedPhotos.mockResolvedValue({ photos: ['fr-1'] });
  scanPhotos.mockResolvedValue(RESULT);
  quickFillVisits.mockResolvedValue({ added: 1, dated: 2 });
});

describe('ScanPage', () => {
  it('has one main and its h1, says the photos stay here, and starts with the folder to pick', () => {
    open();
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('scan-page-heading');
    expect(headings()).toEqual(['Colour in your map from your photos']);
    expect(main.textContent).toContain('Your photos stay on your device unless you choose to upload them.');
    expect(main.querySelector('[data-scan-folder]').hasAttribute('webkitdirectory')).toBe(true);
    expect(main.querySelector('[data-scan-country]')).toBeNull();
  });

  it('reads the folder and lists the countries found, all ticked, the earliest first', async () => {
    open(`${SCAN_PAGE_URL}?map=m-2`);
    const files = pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT', 'FR']));
    expect(scanPhotos).toHaveBeenCalledWith(files, expect.objectContaining({ signal: expect.any(AbortSignal) }));
    expect(document.querySelector('[data-scan-found]').getAttribute('data-scan-found')).toBe('4');
    expect(document.querySelector('[data-scan-summary]').textContent).toContain('1 photo with no location.');
    expect([...document.querySelectorAll('[data-scan-country] input')].every((input) => input.checked)).toBe(true);
    // France is on the map already
    expect(document.querySelector('[data-scan-country="FR"]').textContent).toContain('· on your map');
    expect(screen.getByLabelText('Colour them in on').value).toBe('m-2');
    // The maps you own or co-own, never one you only edit
    expect([...screen.getByLabelText('Colour them in on').options].map((o) => o.value)).toEqual(['m-1', 'm-2']);
  });

  it('shows how far the reading has got, with Stop', async () => {
    let finish;
    scanPhotos.mockImplementation((files, { onProgress, signal }) => {
      onProgress({ read: 2, total: 10, found: 1 });
      return new Promise((resolve) => {
        finish = resolve;
        signal.addEventListener('abort', () => resolve({ ...RESULT, read: 2, total: 10, stopped: true }));
      });
    });
    open();
    pickFolder();
    expect(await screen.findByText('Read 2 of 10 photos, 1 with a place…')).toBeTruthy();
    fireEvent.click(screen.getByText('Stop'));
    await screen.findByText(/Stopped after 2 of 10 photos/);
    expect(finish).toBeTypeOf('function');
  });

  it('says when no photo has a place', async () => {
    scanPhotos.mockResolvedValue({ ...RESULT, found: [] });
    open();
    pickFolder();
    expect(await screen.findByText(/None of these photos say where they were taken/)).toBeTruthy();
    expect(document.querySelector('[data-scan-country]')).toBeNull();
  });

  it('colours in the ticked countries with their first visits, then offers their photos', async () => {
    open();
    pickFolder();
    await colourIn();
    expect(quickFillVisits).toHaveBeenCalledWith('m-1', ['IT', 'FR'], { IT: '2012-08-01', FR: '2015-03-12' });
    expect(trackCountriesMarked).toHaveBeenCalledWith({ status: 'VISITED', count: 2, method: 'photo_scan' });
    expect(forgetMapLists).toHaveBeenCalled();
    // Step 3: Italy's one photo; France's room for one (29 of 30), one on the map already
    await waitFor(() => expect(document.querySelectorAll('[data-scan-upload]').length).toBe(2));
    expect(document.querySelector('[data-scan-upload="IT"]').getAttribute('data-scan-sends')).toBe('1');
    expect(document.querySelector('[data-scan-upload="FR"]').getAttribute('data-scan-sends')).toBe('1');
    expect(document.querySelector('[data-scan-upload="FR"]').textContent).toContain('1 on the map already, 1 over the plan’s 30 a country');
    expect(document.querySelector('[data-scan-over-cap]').textContent).toContain('This map keeps 30 photos of each country');
    fireEvent.click(screen.getByText('Make room for more'));
    expect(upgrade.open).toHaveBeenCalledWith('photosPerCountry', { used: 29, max: 30, place: 'FR', isOwner: true });
  });

  it('colours in only the countries left ticked', async () => {
    open();
    pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT', 'FR']));
    fireEvent.click(document.querySelector('[data-scan-country="FR"] input'));
    fireEvent.click(screen.getByText('Colour in 1 country'));
    await waitFor(() => expect(quickFillVisits).toHaveBeenCalledWith('m-1', ['IT'], { IT: '2012-08-01' }));
  });

  it('uploads the chosen countries’ photos, then opens the upgrade dialog for the ones left out', async () => {
    const limitError = Object.assign(new Error('full'), { planLimit: { limit: 'photosPerCountry' } });
    runScanUpload.mockImplementation(async ({ onProgress }) => {
      const done = { stage: 'done', sent: 1, total: 1, already: 0, full: 1, failed: 0, waitingUntil: null, failures: [], limitError };
      onProgress(done);
      return done;
    });
    open();
    pickFolder();
    await colourIn();
    await waitFor(() => expect(document.querySelectorAll('[data-scan-upload]').length).toBe(2));
    // Only France's
    fireEvent.click(document.querySelector('[data-scan-upload="IT"] input'));
    fireEvent.click(screen.getByText('Upload 1 photo'));
    await waitFor(() => expect(document.querySelector('[data-scan-stage]').getAttribute('data-scan-stage')).toBe('done'));
    const [{ mapId, plan, uploadRules }] = runScanUpload.mock.calls[0];
    expect(mapId).toBe('m-1');
    expect(plan.map((row) => [row.code, row.send.map((p) => p.key)])).toEqual([['FR', ['fr-2']]]);
    expect(uploadRules).toEqual({ photosPerCountry: 30 });
    expect(document.querySelector('[data-scan-sent]').getAttribute('data-scan-sent')).toBe('1');
    expect(document.querySelector('[data-scan-full]').getAttribute('data-scan-full')).toBe('1');
    expect(upgrade.fromError).toHaveBeenCalledWith(limitError, { isOwner: true });
    // fromError didn't open it here, so the left-out country's own numbers do
    expect(upgrade.open).toHaveBeenCalledWith('photosPerCountry', { used: 29, max: 30, place: 'FR', isOwner: true });
  });

  it('asks for a verified email before uploading', async () => {
    useMustVerifyEmail.mockReturnValue(true);
    open();
    pickFolder();
    await colourIn();
    expect(await screen.findByText(/Verify your email address to upload photos/)).toBeTruthy();
    expect(screen.queryByText(/^Upload \d/)).toBeNull();
  });

  it('says when there’s no map to colour in', async () => {
    getMyMaps.mockResolvedValue({ maps: [{ id: 'm-3', name: 'Jo’s map', role: 'EDITOR' }] });
    open();
    pickFolder();
    expect(await screen.findByText('You need a map of your own (or one you co-own) to colour in.')).toBeTruthy();
  });
});

describe('ScanPage: the photos’ trips', () => {
  // Italy in August 2012: a trip on the map covers it; ten photos in Japan in May 2018 on no trip
  const JAPAN = Array.from({ length: 10 }, (_, i) => photo(`jp-${i}`, 'JP', `2018-05-${String(10 + i).padStart(2, '0')}`));

  it('puts the photos on the map’s trips their days fall in, and offers a run of photos as a new trip', async () => {
    scanPhotos.mockResolvedValue({ ...RESULT, found: [...FOUND, ...JAPAN] });
    quickFillVisits.mockResolvedValue({ added: 2, dated: 2 });
    getMap.mockImplementation((id) =>
      Promise.resolve({ map: { ...mapDetail(id).map, photoCounts: {}, uploadRules: { photosPerCountry: 200 }, stats: { homeCountryCode: 'GB' } } }),
    );
    getMapTrips.mockResolvedValue({ trips: [{ id: 'trip-it', title: 'Italian summer', startDate: '2012-07-28', endDate: '2012-08-10', status: 'COMPLETED' }] });
    createTrip.mockResolvedValue({ trip: { id: 'trip-new' } });
    createStop.mockResolvedValue({ stop: {} });
    runScanUpload.mockResolvedValue({ stage: 'done', sent: 13, full: 0 });
    open();
    pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT', 'FR', 'JP']));
    fireEvent.click(await screen.findByText('Colour in 3 countries'));
    await waitFor(() => expect(document.querySelector('[data-scan-trips]')).toBeTruthy());
    const existing = document.querySelector('[data-scan-trip="trip-it"]');
    expect(existing.textContent).toContain('Put 1 photo on Italian summer');
    expect(existing.querySelector('input').checked).toBe(true);
    const offered = document.querySelector('[data-scan-new-trip="2018-05-10"]');
    expect(offered.textContent).toContain('Make a trip: Japan 2018');
    expect(offered.querySelector('input').checked).toBe(false);
    fireEvent.click(offered.querySelector('input'));
    fireEvent.click(screen.getByText(/^Upload \d+ photos$/));
    await waitFor(() => expect(runScanUpload).toHaveBeenCalled());
    expect(createTrip).toHaveBeenCalledWith('m-1', { title: 'Japan 2018', startDate: '2018-05-10', endDate: '2018-05-19', status: 'COMPLETED' });
    expect(createStop).toHaveBeenCalledWith('trip-new', { countryCode: 'JP' });
    const { tripOf } = runScanUpload.mock.calls[0][0];
    expect(tripOf.get('it-1')).toBe('trip-it');
    expect(tripOf.get('jp-0')).toBe('trip-new');
    expect(tripOf.has('fr-2')).toBe(false);
  });
});
