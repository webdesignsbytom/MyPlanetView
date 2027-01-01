import React, { Suspense, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { IoMap } from 'react-icons/io5';
import { FaMapMarkerAlt } from 'react-icons/fa';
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
import PageTitleCard from '@/components/common/PageTitleCard';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import ScanStep from '@/components/scan/ScanStep';
import ScanLocationTip from '@/components/scan/ScanLocationTip';
import ScanPickCard from '@/components/scan/ScanPickCard';
import ScanCountriesCard from '@/components/scan/ScanCountriesCard';
import ScanPhotosCard from '@/components/scan/ScanPhotosCard';
import { ScanUploadProgress } from '@/components/scan/ScanUploadCard';
import ScanSentPreview from '@/components/scan/ScanSentPreview';
import { CelebrationDialog } from '@/components/map/lazyMapPanels';
import ScanTripChoices from '@/components/scan/ScanTripChoices';
import ScanAddToTrip from '@/components/scan/ScanAddToTrip';
import ScanUnplacedCard from '@/components/scan/ScanUnplacedCard';
import DuplicatePhotosAsk from '@/components/photos/DuplicatePhotosAsk';
import useDuplicateAsk from '@/hooks/useDuplicateAsk';
// Utils
import { earlierFirstVisits, firstVisitsOf, placeChosen, scanCountries, scanPhotos, splitByMap, unplacedFolders, uploadPlan } from '@/utils/scan/photoScan';
import { runScanUpload } from '@/utils/scan/runScanUpload';
import { setAsideDuplicates } from '@/utils/photos/duplicatePhotos';
import { addSent, emptyPreview, previewUrls } from '@/utils/scan/sentPreview';
import { savedWords, scanSummary, unplacedSummary, uploadSummary } from '@/utils/scan/scanWords';
import { scanTripPlan, startingTripChoice, tripOfPhotos } from '@/utils/scan/scanTrips';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { forgetMap } from '@/utils/data/panelCache';
import { celebratesVisit } from '@/utils/map/celebrations';
import { trackCountriesMarked, trackPhotosUploaded } from '@/utils/analytics/siteActions';

const WHILE_UPLOADING = 'Locked while your photos upload';
const afterStep = (n) => `After step ${n}`;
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
  // The photos uploaded, as small copies from this browser's memory (utils/scan/sentPreview.js)
  const previewRef = useRef(emptyPreview());
  const [preview, setPreview] = useState(previewRef.current);
  const resetPreview = useCallback((forMap = null) => {
    for (const url of previewUrls(previewRef.current)) URL.revokeObjectURL(url);
    previewRef.current = emptyPreview(forMap);
    setPreview(previewRef.current);
  }, []);
  const noteSent = useCallback((sent) => {
    previewRef.current = addSent(previewRef.current, sent, (blob) => URL.createObjectURL(blob));
    setPreview(previewRef.current);
  }, []);
  useEffect(() => () => previewUrls(previewRef.current).forEach((url) => URL.revokeObjectURL(url)), []);
  const scanStopRef = useRef(null);
  const uploadStopRef = useRef(null);
  // The one question about photos already on the map, before the upload (finding 33)
  const duplicates = useDuplicateAsk();
  const uploading = Boolean(run && !run.error && !run.stopped && run.progress?.stage !== 'done');

  // The steps (22 Dec 2026, the user's wish: one card, one step open at a time, each opening the
  // next as it's done). `open` the step showing (or none); a step the page opens by itself gets
  // the focus and is scrolled to the top (`focusStep`), and the countries step, opened by itself
  // with nothing to do there, goes straight on (`autoOpened`); one opened by hand stays.
  const [open, setOpen] = useState('tip');
  const [tipPassed, setTipPassed] = useState(false);
  const [unplacedDone, setUnplacedDone] = useState(false);
  const headerRefs = useRef({});
  const focusStep = useRef(null);
  const autoOpened = useRef(false);
  const advanceTo = useCallback((key) => {
    autoOpened.current = true;
    focusStep.current = key;
    setOpen(key);
  }, []);
  const toggleStep = (key) => {
    autoOpened.current = false;
    setOpen((was) => (was === key ? null : key));
  };
  useEffect(() => {
    if (!open || focusStep.current !== open) return;
    focusStep.current = null;
    const header = headerRefs.current[open];
    if (!header) return;
    header.focus({ preventScroll: true });
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    header.scrollIntoView?.({ block: 'start', behavior: still ? 'auto' : 'smooth' });
  }, [open]);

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
  const visitsByCode = useMemo(() => Object.fromEntries((map?.visits ?? []).map((visit) => [visit.countryCode, visit.status])), [map]);
  const firstVisitByCode = useMemo(() => Object.fromEntries((map?.visits ?? []).map((visit) => [visit.countryCode, visit.firstVisitedOn ?? null])), [map]);
  // Step 2 ticks only the countries new to the map; the rest are on it already, some with an
  // earlier first visit in the photos (22 Dec 2026, the user's wish)
  const { fresh, already } = useMemo(() => splitByMap(rows, visitsByCode), [rows, visitsByCode]);
  const earlier = useMemo(() => earlierFirstVisits(already, firstVisitByCode), [already, firstVisitByCode]);
  // Every new one ticked to start with, again whenever the new ones change
  const freshKey = fresh.map((row) => row.code).join(' ');
  useEffect(() => setChosen(new Set(freshKey ? freshKey.split(' ') : [])), [freshKey]);
  // What adding them did, on the map it did it on
  const savedHere = saved?.mapId === mapId ? saved : null;
  // Step 3 once there's nothing new left to add: the countries on the map (those just added too)
  const uploadsReady = Boolean(map) && (Boolean(savedHere) || !fresh.length);

  const plan = useMemo(() => {
    if (!uploadsReady || !scan.result || !info) return [];
    return uploadPlan(allFound, {
      codes: already.map((row) => row.code),
      splitUk,
      keysOnMap: info.keys,
      photoCounts: map?.photoCounts ?? null,
      cap: map?.uploadRules?.photosPerCountry ?? null,
    });
  }, [uploadsReady, scan.result, allFound, already, info, splitUk, map]);

  // The countries step, opened by itself with nothing to add or to date: straight on to the upload
  const nothingToAdd = uploadsReady && !savedHere && !earlier.length && plan.length > 0;
  useEffect(() => {
    if (open === 'countries' && autoOpened.current && nothingToAdd && !saving) advanceTo('upload');
  }, [open, nothingToAdd, saving, advanceTo]);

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

  // "Add these photos to a trip" (22 Dec 2026, the user's wish): every photo on the one trip
  // chosen, in place of the dates' trips; a trip made in its dialog joins the map's list here
  const [addToTrip, setAddToTrip] = useState({ on: false, tripId: '' });
  const manualTripId = addToTrip.on && (info?.trips ?? NONE).some((trip) => trip.id === addToTrip.tripId) ? addToTrip.tripId : null;
  const noteNewTrip = (trip) => setMapInfo((was) => (was[mapId] ? { ...was, [mapId]: { ...was[mapId], trips: [...was[mapId].trips, trip] } } : was));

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
    resetPreview();
    setFolderPlaces({});
    setUnplacedDone(false);
    setSaved(null);
    setRun(null);
    try {
      const result = await scanPhotos(files, { signal: controller.signal, onProgress: (progress) => setScan((was) => ({ ...was, progress })) });
      setScan({ scanning: false, progress: null, result, error: scanProblem(result) });
      // On to the photos with no location, else the countries (which go straight on to the
      // upload when there's nothing to add); nothing found stays here, saying why
      if (result.unplaced?.length) advanceTo('unplaced');
      else if (result.found.length) advanceTo('countries');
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

  // Adds the new countries ticked, and gives those on the map already the photos' earlier first
  // visit where it's later; with `datesOnly` (nothing new to add) only the latter
  const colourIn = async ({ datesOnly = false } = {}) => {
    const picked = datesOnly ? [] : fresh.filter((row) => chosen.has(row.code));
    const sent = [...picked, ...earlier];
    setSaving(true);
    setSaveError('');
    try {
      const { added = 0, dated = 0 } = await quickFillVisits(
        mapId,
        sent.map((row) => row.code),
        firstVisitsOf(sent),
      );
      // How many, never which (utils/analytics/siteActions.js)
      if (picked.length) trackCountriesMarked({ status: 'VISITED', count: picked.length, method: 'photo_scan' });
      // Each new country's celebration, the earliest first (22 Dec 2026, the user's wish)
      celebrations.celebrate(
        picked
          .filter((row) => celebratesVisit(visitsByCode[row.code] ?? null, 'VISITED'))
          .map((row) => ({ kind: 'country', code: row.code, status: 'VISITED', firstVisitedOn: row.firstDay || null })),
      );
      setSaved({ mapId, added, dated, codes: sent.map((row) => row.code) });
      setRun(null);
      // The switcher's counts are out of date, and the map's visits here; and what the map page
      // kept of it (its badges' stories, its countries' lists: utils/data/panelCache.js forgetMap)
      forgetMapLists();
      forgetMap(mapId);
      await loadMapInfo(mapId);
      advanceTo('upload');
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
    // Another run on the same map adds to the preview; on another map it starts afresh
    if (previewRef.current.mapId !== mapId) resetPreview(mapId);
    try {
      // Photos already on the map by their files, whatever put them there (2 Jan 2027, the browser
      // test run's finding 33: the scan uploaded again the Paris and Rome photos the map's uploader
      // had added, as the scan's keys only know its own uploads): hashed and checked first, with
      // their progress, then asked about once; the ones skipped count as on the map already
      const photos = chosenPlan.flatMap((row) => row.send);
      const checking = { stage: 'checking', checked: 0, total: photos.length, sent: 0, already: 0, full: 0, failed: 0, waitingUntil: null, failures: [], limitError: null };
      setRun((was) => ({ ...was, progress: checking }));
      const found = await setAsideDuplicates({
        mapId,
        files: photos.map((photo) => photo.file),
        signal: controller.signal,
        onProgress: (checked) => setRun((was) => ({ ...was, progress: { ...checking, checked } })),
      });
      const hashOf = new Map(photos.map((photo) => [photo.key, found.hashOf.get(photo.file) ?? null]));
      let skip = null;
      if (found.duplicates.length && !(await duplicates.ask(found.duplicates.length, photos.length))) {
        const repeats = new Set(found.duplicates);
        skip = new Set(photos.filter((photo) => repeats.has(photo.file)).map((photo) => photo.key));
      }
      if (controller.signal.aborted) throw Object.assign(new Error('Stopped.'), { name: 'AbortError' });
      const tripOf = manualTripId
        ? new Map(chosenPlan.flatMap((row) => row.send.map((photo) => [photo.key, manualTripId])))
        : tripOfPhotos(tripPlan, tripChoice, await makeChosenTrips());
      const done = await runScanUpload({
        mapId,
        plan: chosenPlan,
        tripOf,
        uploadRules: map?.uploadRules ?? null,
        skip,
        hashOf,
        signal: controller.signal,
        onProgress: (progress) => setRun((was) => ({ ...was, progress })),
        onSent: noteSent,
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
      // What the map page kept of the map, and its trips' pages: fetched afresh when it opens,
      // stopped or not, so the photos sent show (1 Jan 2027, the browser test run's finding 31)
      forgetMap(mapId, (info?.trips ?? NONE).map((trip) => trip.id));
      // Its photo counts and the scan's photos on it, for another run
      loadMapInfo(mapId);
    }
  };

  // "Upload more": back to choosing a folder, with the last scan's photos and run cleared
  const uploadMore = () => {
    scanStopRef.current?.abort();
    resetPreview();
    setScan({ scanning: false, progress: null, result: null, error: '' });
    setFolderPlaces({});
    setUnplacedDone(false);
    setSaved(null);
    setRun(null);
    advanceTo('photos');
  };

  const runMakeRoom = () => {
    const row = run?.plan ? firstOverCap(run.plan) : null;
    if (row) makeRoom(row);
    else if (!upgrade.fromError(run?.progress?.limitError, { isOwner })) upgrade.open('photosPerCountry', { isOwner });
  };

  const upgradeMap = useMemo(() => upgradeMapOf(map, { isOwner }), [map, isOwner]);

  // Each step's state, for its header. The numbers: the camera tip has its pin, and photos with
  // no location are a step only when there are some
  const photosDone = Boolean(scan.result) && !scan.scanning && Boolean(scan.result.found.length || unplaced.length);
  let stepNumber = 0;
  const steps = {
    photos: (stepNumber += 1),
    unplaced: photosDone && folders.length ? (stepNumber += 1) : null,
    countries: (stepNumber += 1),
    upload: (stepNumber += 1),
  };
  const placedCount = scan.result ? allFound.length - scan.result.found.length : 0;
  const countriesOpenable = photosDone && rows.length > 0;
  const countriesDone = countriesOpenable && uploadsReady;
  const allUploaded = plan.length > 0 && plan.every((row) => !row.send.length && row.already === row.total);
  const uploadOpenable = (uploadsReady && plan.length > 0) || Boolean(run);
  const uploadDone = run?.progress?.stage === 'done' || (!run && allUploaded);
  const headerRef = (key) => (element) => {
    headerRefs.current[key] = element;
  };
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
        onUploadMore: uploadMore,
      }
    : null;

  return (
    <>
      <AppPageHead route={SCAN_PAGE_URL} />
      <UpgradeMapContext.Provider value={upgradeMap}>
        <AppPageShell width='max-w-3xl' mainProps={{ 'aria-labelledby': 'scan-page-heading' }}>
          <PageTitleCard
            page='Scan'
            title='Map your travels from your photos'
            headingId='scan-page-heading'
            subtitle='Choose a folder of photos: each country they were taken in goes on your map, with the day you first went. Your photos stay on your device unless you choose to upload them.'
          />
          {/* One card, one step open at a time (22 Dec 2026, the user's wish: the steps were a
              long column of cards, "especially on phones"); ScanStep */}
          <div className='atlas-card grid min-w-0 content-start overflow-hidden text-atlas-cream' data-atlas-card='' data-scan-steps>
            <ScanStep
              id='tip'
              icon={<FaMapMarkerAlt />}
              title='Before you start'
              open={open === 'tip'}
              done={tipPassed || Boolean(scan.result)}
              locked={uploading}
              lockedNote={WHILE_UPLOADING}
              summary='Check your camera saves the location'
              onToggle={() => toggleStep('tip')}
              headerRef={headerRef('tip')}
            >
              <ScanLocationTip
                onNext={() => {
                  setTipPassed(true);
                  advanceTo('photos');
                }}
              />
            </ScanStep>
            <ScanStep
              id='photos'
              number={steps.photos}
              title='Your photos'
              open={open === 'photos'}
              done={photosDone}
              locked={uploading}
              lockedNote={WHILE_UPLOADING}
              summary={scan.result ? scanSummary(scan.result) : ''}
              onToggle={() => toggleStep('photos')}
              headerRef={headerRef('photos')}
            >
              <ScanPickCard
                scanning={scan.scanning}
                progress={scan.progress}
                result={scan.result}
                error={scan.error}
                onPick={pick}
                onStop={() => scanStopRef.current?.abort()}
              />
            </ScanStep>
            {steps.unplaced ? (
              <ScanStep
                id='unplaced'
                number={steps.unplaced}
                title='Photos with no location'
                open={open === 'unplaced'}
                done={unplacedDone}
                locked={uploading}
                lockedNote={WHILE_UPLOADING}
                summary={unplacedSummary(placedCount, unplaced.length)}
                onToggle={() => toggleStep('unplaced')}
                headerRef={headerRef('unplaced')}
              >
                <ScanUnplacedCard
                  folders={folders}
                  places={folderPlaces}
                  splitUk={splitUk}
                  onChoose={chooseFolderPlace}
                  canGoOn={rows.length > 0}
                  onDone={() => {
                    setUnplacedDone(true);
                    advanceTo('countries');
                  }}
                />
              </ScanStep>
            ) : null}
            <ScanStep
              id='countries'
              number={steps.countries}
              title='The countries in your photos'
              open={open === 'countries' && countriesOpenable}
              done={countriesDone}
              locked={uploading || !countriesOpenable}
              lockedNote={uploading ? WHILE_UPLOADING : photosDone ? 'Give a folder a country first' : afterStep(steps.photos)}
              summary={savedHere ? savedWords(savedHere) : 'All on your map already'}
              onToggle={() => toggleStep('countries')}
              headerRef={headerRef('countries')}
            >
              {maps.options.length ? (
                // While the chosen map's details load (a map just picked too), its dropdown stays
                // and the loading stamp takes the countries' place
                <ScanCountriesCard
                  loading={!map}
                  fresh={fresh}
                  already={already}
                  earlier={earlier}
                  chosen={chosen}
                  onToggle={toggle(setChosen)}
                  mapId={mapId}
                  mapOptions={maps.options}
                  onMap={(id) => {
                    // A map chosen here keeps this step open, whatever it has to add
                    autoOpened.current = false;
                    setMapChoice(id);
                  }}
                  saving={saving}
                  saved={savedHere}
                  error={saveError}
                  onSave={() => colourIn()}
                  onUseDates={() => colourIn({ datesOnly: true })}
                />
              ) : maps.loading ? (
                <div className='grid' data-scan-maps-loading>
                  <PanelEmptyState busy shape='card' icon={<IoMap />} title='Loading your maps…' />
                </div>
              ) : (
                <p>{maps.error || 'You need a map of your own (or one you co-own) to add them to.'}</p>
              )}
            </ScanStep>
            <ScanStep
              id='upload'
              number={steps.upload}
              title='Upload their photos'
              open={open === 'upload' && uploadOpenable}
              done={uploadDone}
              locked={!uploadOpenable}
              lockedNote={afterStep(steps.countries)}
              summary={run?.progress?.stage === 'done' ? uploadSummary(run.progress) : 'Every photo is on your map already'}
              onToggle={() => toggleStep('upload')}
              headerRef={headerRef('upload')}
            >
              {/* The countries' photos, then a run's progress in their place, then its result and
                  what went, with the countries again while some are left to send (to carry on,
                  or once there's room: what's on the map already is never sent twice) */}
              {uploadsReady && plan.length ? (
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
                  progressPart={
                    run ? (
                      <>
                        <ScanUploadProgress {...runProps} />
                        {preview.mapId === mapId ? <ScanSentPreview preview={preview} /> : null}
                      </>
                    ) : null
                  }
                >
                  <ScanAddToTrip mapId={mapId} trips={info?.trips ?? NONE} value={addToTrip} onChange={setAddToTrip} onCreated={noteNewTrip} />
                  {manualTripId ? null : <ScanTripChoices tripPlan={tripPlan} chosen={tripChoice} onToggle={toggleTrip} />}
                </ScanPhotosCard>
              ) : run ? (
                // A run on a map no longer chosen
                <ScanUploadProgress {...runProps} />
              ) : null}
            </ScanStep>
          </div>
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
        <DuplicatePhotosAsk asking={duplicates.asking} />
      </UpgradeMapContext.Provider>
    </>
  );
}

export default ScanPage;
