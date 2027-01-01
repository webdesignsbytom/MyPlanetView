// The photo scan from a folder (job 17; src/pages/scan/ScanPage.jsx): step 1 reads the folder
// here (scanPhotos, tested on its own), step 2 colours the countries in with their first
// visits, step 3 uploads the chosen countries' photos under the plan, with the upgrade dialog.
import React from 'react';
import { createHash } from 'node:crypto';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, screen, waitFor } from '@testing-library/react';
import ScanPage from '@/pages/scan/ScanPage';
import { checkPhotoDuplicates, createStop, createTrip, getMap, getMapSettings, getMapTrips, getMyMaps, quickFillVisits } from '@/api/travelApi';
import { getScannedPhotos } from '@/api/importsApi';
import { scanPhotos } from '@/utils/scan/photoScan';
import { runScanUpload } from '@/utils/scan/runScanUpload';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { clearPanelCache, recall, remember } from '@/utils/data/panelCache';
import { trackCountriesMarked } from '@/utils/analytics/siteActions';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useUpgradeDialog from '@/hooks/useUpgradeDialog';
import { SCAN_PAGE_URL } from '@/utils/constants/routes';
import { headings, onlyMain, renderPage, signedIn } from '../renderPage';

vi.mock('@/api/travelApi', () => ({
  getMap: vi.fn(),
  getMapTrips: vi.fn(),
  getMyMaps: vi.fn(),
  quickFillVisits: vi.fn(),
  createTrip: vi.fn(),
  createStop: vi.fn(),
  getMapSettings: vi.fn(),
  putMapSettings: vi.fn(),
  // The check for photos already on the map (finding 33): none, unless a test says
  checkPhotoDuplicates: vi.fn(),
}));
// The celebration as a stand-in (its own tests: CelebrationDialog.test.jsx), ready at once
vi.mock('@/components/map/lazyMapPanels', () => {
  const CelebrationDialog = ({ celebration, passportHref, waiting, onSkipRest, onClose }) => (
    <div role='dialog' data-celebration={celebration.kind} data-code={celebration.code} data-first={celebration.firstVisitedOn ?? ''} data-passport={passportHref ?? ''}>
      <button type='button' onClick={onClose}>
        Carry on
      </button>
      {onSkipRest && waiting ? (
        <button type='button' onClick={onSkipRest}>
          Skip the other {waiting}
        </button>
      ) : null}
    </div>
  );
  CelebrationDialog.preload = () => Promise.resolve();
  return { CelebrationDialog };
});
vi.mock('@/hooks/useLandmarks', async (original) => ({ ...(await original()), preloadLandmarks: vi.fn(() => Promise.resolve()) }));
vi.mock('@/utils/map/countryOutline', async (original) => ({ ...(await original()), preloadOutlineDetail: vi.fn(() => Promise.resolve()) }));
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
// The countries added during a test: the map has them when it's loaded again
let addedCodes = [];
const mapDetail = (id) => ({
  map: { id, role: id === 'm-1' ? 'OWNER' : 'CO_OWNER', splitUk: false, visits: [{ countryCode: 'FR', status: 'VISITED' }, ...addedCodes.map((countryCode) => ({ countryCode, status: 'VISITED' }))], photoCounts: { FR: 29 }, uploadRules: { photosPerCountry: 30 } },
});

let upgrade;
const fillOk = (result) =>
  quickFillVisits.mockImplementation(async (id, codes) => {
    addedCodes.push(...codes);
    return result;
  });
const open = (at = SCAN_PAGE_URL) => renderPage(<ScanPage />, { path: SCAN_PAGE_URL, at, auth: signedIn() });
const pickFolder = (files = [jpg('a.jpg')]) => {
  fireEvent.change(document.querySelector('[data-scan-folder]'), { target: { files } });
  return files;
};
const countries = () => [...document.querySelectorAll('[data-scan-country]')].map((li) => li.getAttribute('data-scan-country'));
const colourIn = async () => {
  await waitFor(() => expect(countries()).toEqual(['IT']));
  fireEvent.click(await screen.findByText('Add 1 country to my map'));
  expect((await screen.findAllByText('1 country added to your map, 2 countries given their first visit from your photos.')).length).toBeGreaterThan(0);
};

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  addedCodes = [];
  upgrade = { open: vi.fn(), fromError: vi.fn(() => false), available: true };
  useUpgradeDialog.mockReturnValue(upgrade);
  useMustVerifyEmail.mockReturnValue(false);
  getMyMaps.mockResolvedValue({ maps: MAPS });
  getMapSettings.mockResolvedValue({ mapSettings: {} });
  getMap.mockImplementation((id) => Promise.resolve(mapDetail(id)));
  getMapTrips.mockResolvedValue({ trips: [] });
  getScannedPhotos.mockResolvedValue({ photos: ['fr-1'] });
  scanPhotos.mockResolvedValue(RESULT);
  fillOk({ added: 1, dated: 2 });
  checkPhotoDuplicates.mockResolvedValue({ hashes: [] });
});

describe('ScanPage', () => {
  it('has one main and its h1, says the photos stay here, and starts with the folder to pick', () => {
    open();
    const { count, main, id } = onlyMain();
    expect(count).toBe(1);
    expect(id).toBe('main-content');
    expect(main.getAttribute('aria-labelledby')).toBe('scan-page-heading');
    expect(headings()).toEqual(['Map your travels from your photos']);
    expect(main.textContent).toContain('Your photos stay on your device unless you choose to upload them.');
    expect(main.querySelector('[data-scan-folder]').hasAttribute('webkitdirectory')).toBe(true);
    expect(main.querySelector('[data-scan-country]')).toBeNull();
  });

  it('reads the folder and lists the countries found, all ticked, the earliest first', async () => {
    open(`${SCAN_PAGE_URL}?map=m-2`);
    const files = pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT']));
    expect(scanPhotos).toHaveBeenCalledWith(files, expect.objectContaining({ signal: expect.any(AbortSignal) }));
    expect(document.querySelector('[data-scan-found]').getAttribute('data-scan-found')).toBe('4');
    expect(document.querySelector('[data-scan-summary]').textContent).toContain('1 photo with no location.');
    expect([...document.querySelectorAll('[data-scan-country] input')].every((input) => input.checked)).toBe(true);
    // France is on the map already
    expect(document.querySelector('[data-scan-already]').getAttribute('data-scan-already')).toBe('FR');
    expect(screen.getByLabelText('Add them to').value).toBe('m-2');
    // The maps you own or co-own, never one you only edit
    expect([...screen.getByLabelText('Add them to').options].map((o) => o.value)).toEqual(['m-1', 'm-2']);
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

  it('says when every photo was taken at sea', async () => {
    scanPhotos.mockResolvedValue({ ...RESULT, noLocation: 0, found: [], unplaced: [] });
    open();
    pickFolder();
    expect(await screen.findByText('These photos were all taken at sea, so there are no countries to add.')).toBeTruthy();
    expect(document.querySelector('[data-scan-country]')).toBeNull();
    expect(document.querySelector('[data-scan-unplaced]')).toBeNull();
  });

  it('warns before the scan that a camera may not save where a photo was taken', () => {
    open();
    const note = document.querySelector('[data-scan-location-note]');
    expect(note.textContent).toContain('Is your camera saving the location?');
    // Each phone on a line of its own
    expect([...note.querySelectorAll('[data-scan-location-phones] li')].map((li) => li.textContent)).toEqual([
      'Samsung: Camera › Settings › Location tags',
      'iPhone: Settings › Privacy & Security › Location Services › Camera › While Using the App',
    ]);
  });

  it('keeps the countries’ card while a map just picked loads, with the loading stamp', async () => {
    let finish;
    getMap.mockImplementation((id) => (id === 'm-2' ? new Promise((resolve) => (finish = () => resolve(mapDetail(id)))) : Promise.resolve(mapDetail(id))));
    open();
    pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT']));
    fireEvent.change(screen.getByLabelText('Add them to'), { target: { value: 'm-2' } });
    const loading = await waitFor(() => {
      const box = document.querySelector('[data-scan-map-loading]');
      expect(box).toBeTruthy();
      return box;
    });
    expect(loading.textContent).toContain('Loading Our trips…');
    expect(loading.querySelector('[data-panel-busy]')).toBeTruthy();
    // The dropdown stays, on the map picked; the countries come back once it's in
    expect(screen.getByLabelText('Add them to').value).toBe('m-2');
    expect(countries()).toEqual([]);
    finish();
    await waitFor(() => expect(countries()).toEqual(['IT']));
    expect(document.querySelector('[data-scan-map-loading]')).toBeNull();
  });

  it('colours in the ticked countries with their first visits, then offers their photos', async () => {
    open();
    pickFolder();
    await colourIn();
    expect(quickFillVisits).toHaveBeenCalledWith('m-1', ['IT', 'FR'], { IT: '2012-08-01', FR: '2015-03-12' });
    expect(trackCountriesMarked).toHaveBeenCalledWith({ status: 'VISITED', count: 1, method: 'photo_scan' });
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
    scanPhotos.mockResolvedValue({ ...RESULT, found: [...FOUND, photo('jp-1', 'JP', '2018-05-10')] });
    open();
    pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT', 'JP']));
    fireEvent.click(document.querySelector('[data-scan-country="JP"] input'));
    // Waited for, not read at once: on a slow runner the count can redraw after the click
    // (26 Dec 2026, CI: "Unable to find an element with the text")
    fireEvent.click(await screen.findByText('Add 1 country to my map'));
    await waitFor(() => expect(quickFillVisits).toHaveBeenCalledWith('m-1', ['IT', 'FR'], { IT: '2012-08-01', FR: '2015-03-12' }));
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
    // Every country added goes: no ticks in Step 3
    fireEvent.click(screen.getByText('Upload 2 photos'));
    await waitFor(() => expect(document.querySelector('[data-scan-stage]').getAttribute('data-scan-stage')).toBe('done'));
    const [{ mapId, plan, uploadRules }] = runScanUpload.mock.calls[0];
    expect(mapId).toBe('m-1');
    expect(plan.map((row) => [row.code, row.send.map((p) => p.key)])).toEqual([
      ['IT', ['it-1']],
      ['FR', ['fr-2']],
    ]);
    expect(uploadRules).toEqual({ photosPerCountry: 30 });
    expect(document.querySelector('[data-scan-sent]').getAttribute('data-scan-sent')).toBe('1');
    expect(document.querySelector('[data-scan-full]').getAttribute('data-scan-full')).toBe('1');
    expect(upgrade.fromError).toHaveBeenCalledWith(limitError, { isOwner: true });
    // fromError didn't open it here, so the left-out country's own numbers do
    expect(upgrade.open).toHaveBeenCalledWith('photosPerCountry', { used: 29, max: 30, place: 'FR', isOwner: true });
  });

  // 2 Jan 2027, the browser test run's finding 33: the scan uploaded again the Paris and Rome photos
  // the map's uploader had added (the scan's keys know only its own uploads)
  describe('photos already on the map by their files', () => {
    const sha = (text) => createHash('sha256').update(text).digest('hex');
    const own = (p, text) => ({ ...p, file: new File([text], `${p.key}.jpg`, { type: 'image/jpeg' }) });
    const upload = async () => {
      open();
      pickFolder();
      await colourIn();
      await waitFor(() => expect(document.querySelectorAll('[data-scan-upload]').length).toBe(2));
      fireEvent.click(screen.getByText('Upload 2 photos'));
    };

    beforeEach(() => {
      // Italy's and France's photos to send, each its own file; France's on the map already
      const [fr1, fr2, fr3, it1] = FOUND;
      scanPhotos.mockResolvedValue({ ...RESULT, found: [fr1, own(fr2, 'eiffel'), fr3, own(it1, 'colosseum')] });
      checkPhotoDuplicates.mockImplementation(async (mapId, { hashes }) => ({ hashes: hashes.filter((h) => h === sha('eiffel')) }));
      runScanUpload.mockResolvedValue({ stage: 'done', sent: 1, total: 2, already: 1, full: 0, failed: 0, failures: [] });
    });

    it('checks the photos to send against the map, then asks once; "Skip it" skips them', async () => {
      await upload();
      expect(await screen.findByText('1 of these 2 photos is already on this map. Add it again?')).toBeTruthy();
      expect(checkPhotoDuplicates).toHaveBeenCalledTimes(1);
      const [mapId, body] = checkPhotoDuplicates.mock.calls[0];
      expect(mapId).toBe('m-1');
      expect(body.hashes.sort()).toEqual([sha('eiffel'), sha('colosseum')].sort());
      expect(runScanUpload).not.toHaveBeenCalled();
      fireEvent.click(screen.getByText('Skip it'));
      await waitFor(() => expect(runScanUpload).toHaveBeenCalledTimes(1));
      const [{ skip, hashOf, plan }] = runScanUpload.mock.calls[0];
      expect([...skip]).toEqual(['fr-2']);
      expect(Object.fromEntries(hashOf)).toEqual({ 'it-1': sha('colosseum'), 'fr-2': sha('eiffel') });
      // The plan stays whole: the skipped one counts as on the map already
      expect(plan.flatMap((row) => row.send.map((p) => p.key))).toEqual(['it-1', 'fr-2']);
    });

    it('"Add it anyway" skips nothing', async () => {
      await upload();
      fireEvent.click(await screen.findByText('Add it anyway'));
      await waitFor(() => expect(runScanUpload).toHaveBeenCalledTimes(1));
      expect(runScanUpload.mock.calls[0][0].skip).toBeNull();
    });

    it('asks nothing when the check fails: everything goes, as before', async () => {
      checkPhotoDuplicates.mockRejectedValue(new Error('offline'));
      await upload();
      await waitFor(() => expect(runScanUpload).toHaveBeenCalledTimes(1));
      expect(screen.queryByText('Add it anyway')).toBeNull();
      expect(runScanUpload.mock.calls[0][0].skip).toBeNull();
    });
  });

  // 1 Jan 2027, the browser test run's finding 31: after a scan uploaded 3 photos, "Open the map"
  // showed the album's old 6 and the Netherlands' ticket "No photos from Netherlands yet", from
  // what the map page had kept of the map before (utils/data/panelCache.js)
  describe('what the map page kept of the map', () => {
    const album = (mapId) => `photos:${JSON.stringify([mapId, null, null, null, false, 30, true])}`;
    const ticket = (code) => `photos:${JSON.stringify(['m-1', null, null, code, false, 12, true])}`;
    const tripPage = `photos:${JSON.stringify([null, 't-1', null, null, false, 30, false])}`;
    const keepAll = () => {
      remember(album('m-1'), { photos: [], nextCursor: null, total: 6 });
      remember(ticket('IT'), { photos: [], nextCursor: null, total: 0 });
      remember('photo-groups:map:m-1', { total: 6 });
      remember(tripPage, { photos: [], nextCursor: null, total: 0 });
      remember(album('m-2'), { photos: [], nextCursor: null, total: 2 });
    };

    beforeEach(() => {
      getMapTrips.mockResolvedValue({ trips: [{ id: 't-1', title: 'Long ago', startDate: '2001-01-01', endDate: '2001-01-05', status: 'COMPLETED', stops: [] }] });
    });

    it('goes when countries are added, the other maps’ staying', async () => {
      keepAll();
      open();
      pickFolder();
      await colourIn();
      expect(recall(album('m-1'))).toBeNull();
      expect(recall(ticket('IT'))).toBeNull();
      expect(recall('photo-groups:map:m-1')).toBeNull();
      expect(recall(album('m-2'))).toEqual({ photos: [], nextCursor: null, total: 2 });
    });

    it('goes, with its trips’ pages, once the upload ends, so the map shows the photos sent', async () => {
      let finish;
      runScanUpload.mockImplementation(
        ({ onProgress }) =>
          new Promise((resolve) => {
            onProgress({ stage: 'photos', sent: 0, total: 2, already: 0, full: 0, failed: 0, waitingUntil: null, failures: [] });
            finish = () => {
              const done = { stage: 'done', sent: 2, total: 2, already: 0, full: 0, failed: 0, waitingUntil: null, failures: [] };
              onProgress(done);
              resolve(done);
            };
          }),
      );
      open();
      pickFolder();
      await colourIn();
      await waitFor(() => expect(document.querySelectorAll('[data-scan-upload]').length).toBe(2));
      // Kept again after the countries were added (the map page opened in between, say)
      keepAll();
      fireEvent.click(screen.getByText('Upload 2 photos'));
      await waitFor(() => expect(finish).toBeTypeOf('function'));
      expect(recall(album('m-1'))).not.toBeNull();
      finish();
      await waitFor(() => expect(recall(album('m-1'))).toBeNull());
      expect(recall(ticket('IT'))).toBeNull();
      expect(recall('photo-groups:map:m-1')).toBeNull();
      expect(recall(tripPage)).toBeNull();
      expect(recall(album('m-2'))).toEqual({ photos: [], nextCursor: null, total: 2 });
    });

    it('goes when the upload stops early too: what was sent before shows', async () => {
      runScanUpload.mockImplementation(
        ({ signal, onProgress }) =>
          new Promise((resolve, reject) => {
            onProgress({ stage: 'photos', sent: 1, total: 2, already: 0, full: 0, failed: 0, waitingUntil: null, failures: [] });
            signal.addEventListener('abort', () => reject(Object.assign(new Error('stopped'), { name: 'AbortError' })));
          }),
      );
      open();
      pickFolder();
      await colourIn();
      await waitFor(() => expect(document.querySelectorAll('[data-scan-upload]').length).toBe(2));
      keepAll();
      fireEvent.click(screen.getByText('Upload 2 photos'));
      fireEvent.click(await screen.findByText('Stop'));
      await waitFor(() => expect(recall(album('m-1'))).toBeNull());
      expect(recall(album('m-2'))).not.toBeNull();
    });
  });

  it('asks for a verified email before uploading', async () => {
    useMustVerifyEmail.mockReturnValue(true);
    open();
    pickFolder();
    await colourIn();
    expect(await screen.findByText(/Verify your email address to upload photos/)).toBeTruthy();
    expect(screen.queryByText(/^Upload \d/)).toBeNull();
  });

  it('says when there’s no map to add them to', async () => {
    getMyMaps.mockResolvedValue({ maps: [{ id: 'm-3', name: 'Jo’s map', role: 'EDITOR' }] });
    open();
    pickFolder();
    expect(await screen.findByText('You need a map of your own (or one you co-own) to add them to.')).toBeTruthy();
  });
});

describe('ScanPage: the photos’ trips', () => {
  // Italy in August 2012: a trip on the map covers it; ten photos in Japan in May 2018 on no trip
  const JAPAN = Array.from({ length: 10 }, (_, i) => photo(`jp-${i}`, 'JP', `2018-05-${String(10 + i).padStart(2, '0')}`));

  it('puts the photos on the map’s trips their days fall in, and offers a run of photos as a new trip', async () => {
    scanPhotos.mockResolvedValue({ ...RESULT, found: [...FOUND, ...JAPAN] });
    fillOk({ added: 2, dated: 2 });
    getMap.mockImplementation((id) =>
      Promise.resolve({ map: { ...mapDetail(id).map, photoCounts: {}, uploadRules: { photosPerCountry: 200 }, stats: { homeCountryCode: 'GB' } } }),
    );
    getMapTrips.mockResolvedValue({ trips: [{ id: 'trip-it', title: 'Italian summer', startDate: '2012-07-28', endDate: '2012-08-10', status: 'COMPLETED' }] });
    createTrip.mockResolvedValue({ trip: { id: 'trip-new' } });
    createStop.mockResolvedValue({ stop: {} });
    runScanUpload.mockResolvedValue({ stage: 'done', sent: 13, full: 0 });
    open();
    pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT', 'JP']));
    fireEvent.click(await screen.findByText('Add 2 countries to my map'));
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

describe('ScanPage: photos with no location', () => {
  // Three photos from a phone whose camera didn't save the location: two in travel/bali, one in
  // travel/philippines; and Italy's one with its location
  const lost = (key, folder, day) => ({ file: jpg(`${key}.jpg`), key, takenAt: day ? `${day}T12:00:00.000Z` : null, day, latitude: null, longitude: null, country: null, nation: null, folder });
  const UNPLACED = [lost('bali-1', 'travel/bali', '2026-05-15'), lost('bali-2', 'travel/bali', '2026-11-08'), lost('ph-1', 'travel/philippines', '2026-05-30')];
  const folderRow = (folder) => document.querySelector(`[data-scan-unplaced-folder="${folder}"]`);
  const choose = (folder, code) => fireEvent.change(folderRow(folder).querySelector('select'), { target: { value: code } });

  beforeEach(() => {
    scanPhotos.mockResolvedValue({ ...RESULT, noLocation: 3, atSea: 0, found: [photo('it-1', 'IT', '2012-08-01')], unplaced: UNPLACED });
    getScannedPhotos.mockResolvedValue({ photos: [] });
    getMap.mockImplementation((id) => Promise.resolve({ map: { ...mapDetail(id).map, photoCounts: {}, uploadRules: { photosPerCountry: 30 } } }));
  });

  it('lists each folder of them with its photos and days, none given a country', async () => {
    open();
    pickFolder();
    await waitFor(() => expect(folderRow('travel/bali')).toBeTruthy());
    expect([...document.querySelectorAll('[data-scan-unplaced-folder]')].map((li) => li.getAttribute('data-scan-unplaced-folder'))).toEqual([
      'travel/bali',
      'travel/philippines',
    ]);
    expect(folderRow('travel/bali').textContent).toMatch(/travel\/bali2 photos, .*2026/);
    expect(screen.getByLabelText('travel/bali').value).toBe('');
    expect(screen.getByLabelText('travel/bali').options[0].textContent).toBe('Not sure: leave them out');
    expect(document.querySelector('[data-scan-unplaced]').textContent).toContain('These 3 photos don’t say where they were taken.');
    expect(document.querySelector('[data-scan-unplaced-given]').textContent).toBe('None given a country yet.');
    // Only the photo with its location is a country so far
    await waitFor(() => expect(countries()).toEqual(['IT']));
  });

  it('adds a folder given a country to the map with its first photo’s day, and uploads its photos there', async () => {
    runScanUpload.mockResolvedValue({ stage: 'done', sent: 3, full: 0 });
    fillOk({ added: 2, dated: 2 });
    open();
    pickFolder();
    await waitFor(() => expect(folderRow('travel/bali')).toBeTruthy());
    choose('travel/bali', 'ID');
    await waitFor(() => expect(countries()).toEqual(['IT', 'ID']));
    expect(document.querySelector('[data-scan-country="ID"]').textContent).toMatch(/Indonesia2 photos, .*2026/);
    expect(document.querySelector('[data-scan-unplaced-given]').textContent).toBe('2 of 3 photos given a country.');
    // The Philippines' folder is left out: only the countries given and found
    fireEvent.click(screen.getByText('Add 2 countries to my map'));
    await waitFor(() => expect(quickFillVisits).toHaveBeenCalledWith('m-1', ['IT', 'ID'], { IT: '2012-08-01', ID: '2026-05-15' }));
    await waitFor(() => expect(document.querySelector('[data-scan-upload="ID"]')).toBeTruthy());
    expect(document.querySelector('[data-scan-upload="ID"]').getAttribute('data-scan-sends')).toBe('2');
    fireEvent.click(screen.getByText('Upload 3 photos'));
    await waitFor(() => expect(runScanUpload).toHaveBeenCalled());
    const { plan } = runScanUpload.mock.calls[0][0];
    expect(plan.map((row) => [row.code, row.send.map((p) => p.key)])).toEqual([
      ['IT', ['it-1']],
      ['ID', ['bali-1', 'bali-2']],
    ]);
  });

  it('asks to add the countries again when a folder’s country changes after adding them', async () => {
    open();
    pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT']));
    fireEvent.click(await screen.findByText('Add 1 country to my map'));
    await waitFor(() => expect(document.querySelector('[data-scan-saved]')).toBeTruthy());
    choose('travel/philippines', 'PH');
    await waitFor(() => expect(countries()).toEqual(['PH']));
    expect(document.querySelector('[data-scan-saved]')).toBeNull();
    expect(screen.getByText('Add 1 country to my map')).toBeTruthy();
    // Back to "Not sure" leaves it out again
    choose('travel/philippines', '');
    await waitFor(() => expect(countries()).toEqual([]));
  });

  it('offers the UK’s nations on a map that splits the UK', async () => {
    getMap.mockImplementation((id) => Promise.resolve({ map: { ...mapDetail(id).map, splitUk: true, photoCounts: {}, uploadRules: { photosPerCountry: 30 } } }));
    open();
    pickFolder();
    await waitFor(() => expect(folderRow('travel/bali')).toBeTruthy());
    await waitFor(() => expect([...screen.getByLabelText('travel/bali').options].some((o) => o.value === 'XW')).toBe(true));
    expect([...screen.getByLabelText('travel/bali').options].some((o) => o.value === 'GB')).toBe(false);
    choose('travel/bali', 'XW');
    await waitFor(() => expect(countries()).toEqual(['IT', 'XW']));
  });

  it('says nothing is wrong when every photo has no location: they wait for a country', async () => {
    scanPhotos.mockResolvedValue({ ...RESULT, noLocation: 3, atSea: 0, found: [], unplaced: UNPLACED });
    open();
    pickFolder();
    await waitFor(() => expect(folderRow('travel/bali')).toBeTruthy());
    expect(screen.queryByRole('alert')).toBeNull();
    expect(document.querySelector('[data-scan-country]')).toBeNull();
    choose('travel/bali', 'ID');
    await waitFor(() => expect(countries()).toEqual(['ID']));
  });
});

describe('ScanPage: a new country’s celebration', () => {
  const celebrating = () => [...document.querySelectorAll('[data-celebration]')].map((d) => d.getAttribute('data-code'));

  it('plays for each country new on the map, the earliest first, with no way to the passport', async () => {
    // France is on the map already; Italy and Japan are new
    scanPhotos.mockResolvedValue({ ...RESULT, found: [...FOUND, photo('jp-1', 'JP', '2018-05-10')] });
    open();
    pickFolder();
    await waitFor(() => expect(countries()).toEqual(['IT', 'JP']));
    fireEvent.click(screen.getByText('Add 2 countries to my map'));
    await waitFor(() => expect(celebrating()).toEqual(['IT']));
    const dialog = document.querySelector('[data-celebration]');
    expect(dialog.getAttribute('data-celebration')).toBe('country');
    expect(dialog.getAttribute('data-first')).toBe('2012-08-01');
    // Leaving for the passport would lose the scan
    expect(dialog.getAttribute('data-passport')).toBe('');
    expect(screen.getByText('Skip the other 1')).toBeTruthy();
    fireEvent.click(screen.getByText('Carry on'));
    await waitFor(() => expect(celebrating()).toEqual(['JP']));
    expect(screen.queryByText(/^Skip the other/)).toBeNull();
    fireEvent.click(screen.getByText('Carry on'));
    await waitFor(() => expect(celebrating()).toEqual([]));
  });

  it('skips the rest at once', async () => {
    scanPhotos.mockResolvedValue({ ...RESULT, found: [...FOUND, photo('jp-1', 'JP', '2018-05-10'), photo('pe-1', 'PE', '2019-01-01')] });
    open();
    pickFolder();
    fireEvent.click(await screen.findByText('Add 3 countries to my map'));
    await waitFor(() => expect(celebrating()).toEqual(['IT']));
    fireEvent.click(screen.getByText('Skip the other 2'));
    await waitFor(() => expect(celebrating()).toEqual([]));
  });

  it('plays none when every country was on the map already', async () => {
    scanPhotos.mockResolvedValue({ ...RESULT, found: FOUND.filter((p) => p.country === 'FR') });
    open();
    pickFolder();
    expect(await screen.findByText('France is on your map already.')).toBeTruthy();
    expect(celebrating()).toEqual([]);
  });

  it('plays none while celebrations are turned off in Settings', async () => {
    getMapSettings.mockResolvedValue({ mapSettings: { showCelebrations: false } });
    open();
    pickFolder();
    await waitFor(() => expect(getMapSettings).toHaveBeenCalled());
    await colourIn();
    await waitFor(() => expect(document.querySelector('[data-scan-saved]')).toBeTruthy());
    expect(celebrating()).toEqual([]);
  });
});

describe('ScanPage: step 3 is one card', () => {
  const stepThrees = () => [...document.querySelectorAll('[data-scan-step="upload"]')];

  it('shows the upload’s progress and result in the card, the countries only while some are left to send', async () => {
    let finish;
    runScanUpload.mockImplementation(({ onProgress }) => {
      onProgress({ stage: 'photos', sent: 0, total: 2, already: 0, full: 0, failed: 0, waitingUntil: null, failures: [], limitError: null });
      return new Promise((resolve) => (finish = (done) => (onProgress(done), resolve(done))));
    });
    getMap.mockImplementation((id) => Promise.resolve({ map: { ...mapDetail(id).map, photoCounts: {}, uploadRules: { photosPerCountry: 30 } } }));
    open();
    pickFolder();
    await colourIn();
    fireEvent.click(await screen.findByText('Upload 3 photos'));
    // While it runs: the progress alone, in the one Step 3 card
    await waitFor(() => expect(document.querySelector('[data-scan-stage]')?.getAttribute('data-scan-stage')).toBe('photos'));
    expect(stepThrees()).toHaveLength(1);
    expect(document.querySelector('[data-scan-choices]')).toBeNull();
    // Done, and every photo on the map now: the result alone, no "Upload 0 photos"
    getScannedPhotos.mockResolvedValue({ photos: ['fr-1', 'fr-2', 'fr-3', 'it-1'] });
    const done = { stage: 'done', sent: 3, total: 3, already: 0, full: 0, failed: 0, waitingUntil: null, failures: [], limitError: null };
    finish(done);
    await waitFor(() => expect(document.querySelector('[data-scan-stage]').getAttribute('data-scan-stage')).toBe('done'));
    await waitFor(() => expect(document.querySelector('[data-scan-choices]')).toBeNull());
    expect(stepThrees()).toHaveLength(1);
    expect(screen.queryByText(/^Upload \d/)).toBeNull();
    expect(screen.getByText('Open the map')).toBeTruthy();
  });

  it('shows the countries again under the result while some are left to send', async () => {
    runScanUpload.mockImplementation(async ({ onProgress }) => {
      const done = { stage: 'done', sent: 1, total: 1, already: 0, full: 1, failed: 0, waitingUntil: null, failures: [], limitError: null };
      onProgress(done);
      return done;
    });
    open();
    pickFolder();
    await colourIn();
    // Both countries go; the ones left out of the run (the plan's cap) stay to send
    fireEvent.click(await screen.findByText('Upload 2 photos'));
    await waitFor(() => expect(document.querySelector('[data-scan-stage]')?.getAttribute('data-scan-stage')).toBe('done'));
    expect(stepThrees()).toHaveLength(1);
    expect(document.querySelector('[data-scan-run]')).toBeTruthy();
    expect(document.querySelector('[data-scan-choices]').textContent).toContain('Some photos are still to upload.');
  });
});
