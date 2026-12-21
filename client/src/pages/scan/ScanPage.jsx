import React, { Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { IoMap } from 'react-icons/io5';
// Api
import { createStop, createTrip, getMap, getMapTrips, quickFillVisits } from '@/api/travelApi';
import { getScannedPhotos } from '@/api/importsApi';
// Constants
import { SCAN_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useCountableMaps from '@/hooks/useCountableMaps';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useMapSettings from '@/hooks/useMapSettings';
import useCelebrationQueue from '@/hooks/useCelebrationQueue';
import useUpgradeDialog, { UpgradeMapContext, upgradeMapOf } from '@/hooks/useUpgradeDialog';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageLoading from '@/components/common/PageLoading';
import PageTitleCard from '@/components/common/PageTitleCard';
import ScanPickCard from '@/components/scan/ScanPickCard';
import ScanCountriesCard from '@/components/scan/ScanCountriesCard';
import ScanPhotosCard from '@/components/scan/ScanPhotosCard';
import ScanUploadCard, { ScanUploadProgress } from '@/components/scan/ScanUploadCard';
import ScanLocationCard from '@/components/scan/ScanLocationCard';
import { CelebrationDialog } from '@/components/map/lazyMapPanels';
import ScanTripChoices from '@/components/scan/ScanTripChoices';
import ScanUnplacedCard from '@/components/scan/ScanUnplacedCard';
// Utils
import { firstVisitsOf, placeChosen, scanCountries, scanPhotos, unplacedFolders, uploadPlan } from '@/utils/scan/photoScan';
import { runScanUpload } from '@/utils/scan/runScanUpload';
import { scanTripPlan, startingTripChoice, tripOfPhotos } from '@/utils/scan/scanTrips';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { celebratesVisit } from '@/utils/map/celebrations';
import { trackCountriesMarked, trackPhotosUploaded } from '@/utils/analytics/siteActions';

const ALL_AT_SEA = 'These photos were all taken at sea, so there are no countries to add.';
const NO_PHOTOS = 'There are no JPEG or HEIC photos in that folder.';
const NONE = [];

/** What to say when a scan has nothing to offer: no photos, or every one taken at sea (a photo with no location can be given its country). */
function scanProblem(result) {
  if (!result.total) return NO_PHOTOS;
  if (result.found.length || result.unplaced?.length || !result.read) return '';
  return ALL_AT_SEA;
}

// The photo scan from a folder (job 17, 10 Dec 2026, the user's priority; docs/API.md "The
// photo scan"). Step 1 reads a folder's photos on this device (utils/scan/photoScan.js), only
// their dates and places; step 2 colours the countries in on a map you own or co-own, each
// with its first visit; step 3 uploads the chosen countries' photos under the map's plan,
// where a free map meets its photos per country and the upgrade dialog. `?map=<id>` picks the
// map (the country list's and the welcome page's links). Leaving while it uploads asks first.
// Before uploading, the photos go on the map's trips their dates fall in, and runs of photos away
// from home can be made new trips (15 Dec 2026, the user's wish; utils/scan/scanTrips.js).
// Photos with no location are listed by folder, each folder given a country at once
// (ScanUnplacedCard; 21 Dec 2026, the user's wish), and then join the photos found.
function ScanPage() {
  const mustVerify = useMustVerifyEmail();
  const upgrade = useUpgradeDialog();
  const [params] = useSearchParams();
  const maps = useCountableMaps({ manage: true });
  const [mapChoice, setMapChoice] = useState(params.get('map') || '');
  const mapId = maps.options.some((option) => option.value === mapChoice) ? mapChoice : (maps.options[0]?.value ?? '');
  // Each map's detail (its visits, plan and photo counts) and the scan's photos on it
  const [mapInfo, setMapInfo] = useState({});
  const info = mapInfo[mapId] ?? null;
  const map = info?.map ?? null;
  const splitUk = Boolean(map?.splitUk);
  const isOwner = map?.role === 'OWNER';

  const [scan, setScan] = useState({ scanning: false, progress: null, result: null, error: '' });
  // The country given to each folder of photos with no location: folder -> place code
  const [folderPlaces, setFolderPlaces] = useState({});
  const [chosen, setChosen] = useState(() => new Set());
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(null);
  const [saveError, setSaveError] = useState('');
  const [run, setRun] = useState(null);
  // A country new on the map plays its celebration, as on the map page, unless turned off there
  const { settings } = useMapSettings({ remote: true });
  const celebrations = useCelebrationQueue({ wanted: settings.showCelebrations !== false });
  const scanStopRef = useRef(null);
  const uploadStopRef = useRef(null);
  const uploading = Boolean(run && !run.error && !run.stopped && run.progress?.stage !== 'done');

  const loadMapInfo = useCallback(async (id) => {
    if (!id) return;
    try {
      const [{ map: detail }, scanned, { trips }] = await Promise.all([getMap(id), getScannedPhotos(id), getMapTrips(id)]);
      setMapInfo((was) => ({ ...was, [id]: { map: detail, keys: new Set(scanned.photos ?? []), trips: trips ?? [] } }));
    } catch {
      // The steps wait for it; the map's own page says what's wrong
    }
  }, []);
  useEffect(() => {
    loadMapInfo(mapId);
  }, [mapId, loadMapInfo]);

  // Leaving while it uploads asks first; leaving the page stops the reading and the uploads
  useEffect(() => {
    if (!uploading) return undefined;
    const warn = (e) => {
      e.preventDefault();
      e.returnValue = '';
    };
    window.addEventListener('beforeunload', warn);
    return () => window.removeEventListener('beforeunload', warn);
  }, [uploading]);
  useEffect(
    () => () => {
      scanStopRef.current?.abort();
      uploadStopRef.current?.abort();
    },
    [],
  );

  // The photos with no location by folder, and those whose folder has been given a country,
  // which join the ones found
  const unplaced = scan.result?.unplaced ?? NONE;
  const folders = useMemo(() => unplacedFolders(unplaced), [unplaced]);
  const allFound = useMemo(
    () => (scan.result ? [...scan.result.found, ...placeChosen(unplaced, folderPlaces, { splitUk })] : NONE),
    [scan.result, unplaced, folderPlaces, splitUk],
  );
  const chooseFolderPlace = (folder, code) => {
    setFolderPlaces((was) => ({ ...was, [folder]: code }));
    // The countries have changed: added to the map again (nothing is ever done twice)
    setSaved(null);
    setRun(null);
  };

  // The countries found, as this map keeps places (a UK photo in its nation on a map that splits it)
  const rows = useMemo(() => (scan.result ? scanCountries(allFound, { splitUk }) : []), [scan.result, allFound, splitUk]);
  useEffect(() => setChosen(new Set(rows.map((row) => row.code))), [rows]);
  const visitsByCode = useMemo(() => Object.fromEntries((map?.visits ?? []).map((visit) => [visit.countryCode, visit.status])), [map]);
  // What colouring in did, on the map it did it on
  const savedHere = saved?.mapId === mapId ? saved : null;

  const plan = useMemo(() => {
    if (!savedHere || !scan.result || !info) return [];
    return uploadPlan(allFound, {
      codes: savedHere.codes,
      splitUk,
      keysOnMap: info.keys,
      photoCounts: map?.photoCounts ?? null,
      cap: map?.uploadRules?.photosPerCountry ?? null,
    });
  }, [savedHere, scan.result, allFound, info, splitUk, map]);

  // The scan's trips for the photos about to go (every chosen country's)
  const tripPlan = useMemo(() => {
    const photos = plan.flatMap((row) => row.send);
    return scanTripPlan(photos, info?.trips ?? [], { splitUk, home: map?.stats?.homeCountryCode ?? map?.homeCountryCode ?? null });
  }, [plan, info, splitUk, map]);
  // The trips ticked: every existing trip's to start with, again whenever the trips on offer change
  const tripPlanKeys = [...tripPlan.existing, ...tripPlan.suggested].map((choice) => choice.key).join('|');
  const [tripTicks, setTripTicks] = useState({ keys: null, chosen: new Set() });
  const tripChoice = tripTicks.keys === tripPlanKeys ? tripTicks.chosen : startingTripChoice(tripPlan);
  const toggleTrip = (key) =>
    setTripTicks(() => {
      const next = new Set(tripChoice);
      if (next.has(key)) next.delete(key);
      else next.add(key);
      return { keys: tripPlanKeys, chosen: next };
    });

  // The new trips ticked, made with a stop for each place, before their photos go: key -> trip id
  const makeChosenTrips = async () => {
    const created = new Map();
    for (const choice of tripPlan.suggested.filter((item) => tripChoice.has(item.key))) {
      const { trip } = await createTrip(mapId, { title: choice.title, startDate: choice.from, endDate: choice.to, status: 'COMPLETED' });
      for (const place of choice.places) await createStop(trip.id, { countryCode: place });
      created.set(choice.key, trip.id);
    }
    return created;
  };

  const pick = async (files) => {
    scanStopRef.current?.abort();
    uploadStopRef.current?.abort();
    const controller = new AbortController();
    scanStopRef.current = controller;
    setScan({ scanning: true, progress: null, result: null, error: '' });
    setFolderPlaces({});
    setSaved(null);
    setRun(null);
    try {
      const result = await scanPhotos(files, { signal: controller.signal, onProgress: (progress) => setScan((was) => ({ ...was, progress })) });
      setScan({ scanning: false, progress: null, result, error: scanProblem(result) });
    } catch (err) {
      setScan({ scanning: false, progress: null, result: null, error: err?.message || 'Those photos couldn’t be read.' });
    } finally {
      if (scanStopRef.current === controller) scanStopRef.current = null;
    }
  };

  const toggle = (setter) => (code) =>
    setter((was) => {
      const next = new Set(was);
      if (next.has(code)) next.delete(code);
      else next.add(code);
      return next;
    });

  const colourIn = async () => {
    const picked = rows.filter((row) => chosen.has(row.code));
    // The ones new on the map (not visited or lived in yet), for their celebrations
    const fresh = picked.filter((row) => celebratesVisit(visitsByCode[row.code] ?? null, 'VISITED'));
    setSaving(true);
    setSaveError('');
    try {
      const { added = 0, dated = 0 } = await quickFillVisits(
        mapId,
        picked.map((row) => row.code),
        firstVisitsOf(picked),
      );
      // How many, never which (utils/analytics/siteActions.js)
      trackCountriesMarked({ status: 'VISITED', count: picked.length, method: 'photo_scan' });
      // Each new country's celebration, the earliest first (22 Dec 2026, the user's wish)
      celebrations.celebrate(fresh.map((row) => ({ kind: 'country', code: row.code, status: 'VISITED', firstVisitedOn: row.firstDay || null })));
      setSaved({ mapId, added, dated, codes: picked.map((row) => row.code) });
      setRun(null);
      // The switcher's counts are out of date, and the map's visits here
      forgetMapLists();
      await loadMapInfo(mapId);
    } catch (err) {
      setSaveError(err?.friendlyMessage || 'The countries couldn’t be saved. Try again.');
    } finally {
      setSaving(false);
    }
  };

  // The upgrade dialog for a country over the plan's photos per country (its numbers, never
  // past the cap, as the server's refusals)
  const makeRoom = (row) => upgrade.open('photosPerCountry', { used: Math.min(row.used, row.cap), max: row.cap, place: row.code, isOwner });
  const firstOverCap = (chosenPlan) => chosenPlan.find((row) => row.overCap);

  const startUpload = async () => {
    // Every country added in Step 2 that has photos to send (22 Dec 2026: no ticks here)
    const chosenPlan = plan.filter((row) => row.send.length);
    const controller = new AbortController();
    uploadStopRef.current = controller;
    setRun({ progress: null, error: '', stopped: false, mapId, plan: chosenPlan });
    try {
      const tripOf = tripOfPhotos(tripPlan, tripChoice, await makeChosenTrips());
      const done = await runScanUpload({
        mapId,
        plan: chosenPlan,
        tripOf,
        uploadRules: map?.uploadRules ?? null,
        signal: controller.signal,
        onProgress: (progress) => setRun((was) => ({ ...was, progress })),
      });
      if (done.sent) trackPhotosUploaded(done.sent);
      // Photos left out for the plan: where a free map meets its limit, and what lifts it
      if (done.full && !upgrade.fromError(done.limitError, { isOwner })) {
        const row = firstOverCap(chosenPlan);
        if (row) makeRoom(row);
      }
    } catch (err) {
      if (err?.name === 'AbortError') setRun((was) => ({ ...was, stopped: true }));
      else setRun((was) => ({ ...was, error: err?.friendlyMessage || err?.message || 'The upload stopped.' }));
    } finally {
      if (uploadStopRef.current === controller) uploadStopRef.current = null;
      forgetMapLists();
      // Its photo counts and the scan's photos on it, for another run
      loadMapInfo(mapId);
    }
  };

  const runMakeRoom = () => {
    const row = run?.plan ? firstOverCap(run.plan) : null;
    if (row) makeRoom(row);
    else if (!upgrade.fromError(run?.progress?.limitError, { isOwner })) upgrade.open('photosPerCountry', { isOwner });
  };

  const upgradeMap = useMemo(() => upgradeMapOf(map, { isOwner }), [map, isOwner]);
  const showCountries = rows.length > 0 && !scan.scanning;
  const runProps = run
    ? {
        progress: run.progress,
        mapId: run.mapId,
        error: run.error,
        stoppedEarly: run.stopped,
        isOwner,
        canMakeRoom: upgrade.available,
        onMakeRoom: runMakeRoom,
        onStop: () => uploadStopRef.current?.abort(),
      }
    : null;

  return (
    <>
      <AppPageHead route={SCAN_PAGE_URL} />
      <UpgradeMapContext.Provider value={upgradeMap}>
        <AppPageShell width='max-w-3xl' mainProps={{ 'aria-labelledby': 'scan-page-heading' }}>
          <PageTitleCard
            page='Scan'
            title='Colour in your map from your photos'
            headingId='scan-page-heading'
            subtitle='Choose a folder of photos: the countries they were taken in are coloured in on your map, each with the day you first went. Your photos stay on your device unless you choose to upload them.'
          />
          {/* Before Step 1, so it stays short (22 Dec 2026, the user's wish) */}
          {uploading ? null : <ScanLocationCard />}
          {uploading ? null : (
            <ScanPickCard
              scanning={scan.scanning}
              progress={scan.progress}
              result={scan.result}
              error={scan.error}
              onPick={pick}
              onStop={() => scanStopRef.current?.abort()}
            />
          )}
          {folders.length && !uploading && !scan.scanning ? (
            <ScanUnplacedCard folders={folders} places={folderPlaces} splitUk={splitUk} onChoose={chooseFolderPlace} />
          ) : null}
          {showCountries ? (
            maps.options.length ? (
              // While the chosen map's details load (a map just picked too), the card stays with
              // its dropdown and the loading stamp in place of the countries
              <ScanCountriesCard
                loading={!map}
                rows={rows}
                chosen={chosen}
                onToggle={toggle(setChosen)}
                mapId={mapId}
                mapOptions={maps.options}
                onMap={setMapChoice}
                visitsByCode={visitsByCode}
                saving={saving}
                saved={savedHere}
                error={saveError}
                onSave={colourIn}
              />
            ) : maps.loading ? (
              <PageLoading shape='card' icon={<IoMap />} title='Loading your maps…' data-scan-maps-loading />
            ) : (
              <p className='ticket-edge bg-paper-cream px-6 py-4'>{maps.error || 'You need a map of your own (or one you co-own) to add them to.'}</p>
            )
          ) : null}
          {/* Step 3, one card (22 Dec 2026, the user's report: a run's progress was a second
              "Step 3" card): the countries' photos, then a run's progress in their place, then
              its result, with the countries again while some are left to send (to carry on, or
              once there's room: what's on the map already is counted, never sent twice) */}
          {savedHere && plan.length ? (
            <ScanPhotosCard
              plan={plan}
              isOwner={isOwner}
              keepsPrintCopy={map?.uploadRules?.keepsOriginals === false}
              mustVerify={mustVerify}
              mapLocked={Boolean(map?.uploadRules?.locked)}
              canMakeRoom={upgrade.available}
              onMakeRoom={makeRoom}
              onStart={startUpload}
              uploading={uploading}
              progressPart={run ? <ScanUploadProgress {...runProps} /> : null}
            >
              <ScanTripChoices tripPlan={tripPlan} chosen={tripChoice} onToggle={toggleTrip} />
            </ScanPhotosCard>
          ) : run ? (
            // A run on a map no longer chosen keeps a card of its own
            <ScanUploadCard {...runProps} />
          ) : null}
        </AppPageShell>
        {celebrations.current ? (
          <Suspense fallback={null}>
            <CelebrationDialog
              key={celebrations.id}
              celebration={celebrations.current}
              passportHref={null}
              waiting={celebrations.waiting}
              onSkipRest={celebrations.skipRest}
              onClose={celebrations.close}
            />
          </Suspense>
        ) : null}
      </UpgradeMapContext.Provider>
    </>
  );
}

export default ScanPage;
