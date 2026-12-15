import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
// Api
import { createStop, createTrip, getMap, getMapTrips, quickFillVisits } from '@/api/travelApi';
import { getScannedPhotos } from '@/api/importsApi';
// Constants
import { SCAN_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useCountableMaps from '@/hooks/useCountableMaps';
import useMustVerifyEmail from '@/hooks/useMustVerifyEmail';
import useUpgradeDialog, { UpgradeMapContext, upgradeMapOf } from '@/hooks/useUpgradeDialog';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import PageTitleCard from '@/components/common/PageTitleCard';
import ScanPickCard from '@/components/scan/ScanPickCard';
import ScanCountriesCard from '@/components/scan/ScanCountriesCard';
import ScanPhotosCard from '@/components/scan/ScanPhotosCard';
import ScanUploadCard from '@/components/scan/ScanUploadCard';
import ScanTripChoices from '@/components/scan/ScanTripChoices';
// Utils
import { firstVisitsOf, scanCountries, scanPhotos, uploadPlan } from '@/utils/scan/photoScan';
import { runScanUpload } from '@/utils/scan/runScanUpload';
import { scanTripPlan, startingTripChoice, tripOfPhotos } from '@/utils/scan/scanTrips';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { trackCountriesMarked, trackPhotosUploaded } from '@/utils/analytics/siteActions';

const NOTHING_FOUND = 'None of these photos say where they were taken, so there’s nothing to colour in. Photos sent through a chat app or saved from the web often lose it.';
const NO_PHOTOS = 'There are no JPEG or HEIC photos in that folder.';

// The photo scan from a folder (job 17, 10 Dec 2026, the user's priority; docs/API.md "The
// photo scan"). Step 1 reads a folder's photos on this device (utils/scan/photoScan.js), only
// their dates and places; step 2 colours the countries in on a map you own or co-own, each
// with its first visit; step 3 uploads the chosen countries' photos under the map's plan,
// where a free map meets its photos per country and the upgrade dialog. `?map=<id>` picks the
// map (the country list's and the welcome page's links). Leaving while it uploads asks first.
// Before uploading, the photos go on the map's trips their dates fall in, and runs of photos away
// from home can be made new trips (15 Dec 2026, the user's wish; utils/scan/scanTrips.js).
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
  const [chosen, setChosen] = useState(() => new Set());
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(null);
  const [saveError, setSaveError] = useState('');
  const [uploadChoice, setUploadChoice] = useState(() => new Set());
  const [run, setRun] = useState(null);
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

  // The countries found, as this map keeps places (a UK photo in its nation on a map that splits it)
  const rows = useMemo(() => (scan.result ? scanCountries(scan.result.found, { splitUk }) : []), [scan.result, splitUk]);
  useEffect(() => setChosen(new Set(rows.map((row) => row.code))), [rows]);
  const visitsByCode = useMemo(() => Object.fromEntries((map?.visits ?? []).map((visit) => [visit.countryCode, visit.status])), [map]);
  // What colouring in did, on the map it did it on
  const savedHere = saved?.mapId === mapId ? saved : null;

  const plan = useMemo(() => {
    if (!savedHere || !scan.result || !info) return [];
    return uploadPlan(scan.result.found, {
      codes: savedHere.codes,
      splitUk,
      keysOnMap: info.keys,
      photoCounts: map?.photoCounts ?? null,
      cap: map?.uploadRules?.photosPerCountry ?? null,
    });
  }, [savedHere, scan.result, info, splitUk, map]);

  // The scan's trips for the photos about to go (every chosen country's)
  const tripPlan = useMemo(() => {
    const photos = plan.filter((row) => uploadChoice.has(row.code)).flatMap((row) => row.send);
    return scanTripPlan(photos, info?.trips ?? [], { splitUk, home: map?.stats?.homeCountryCode ?? map?.homeCountryCode ?? null });
  }, [plan, uploadChoice, info, splitUk, map]);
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
    setSaved(null);
    setRun(null);
    try {
      const result = await scanPhotos(files, { signal: controller.signal, onProgress: (progress) => setScan((was) => ({ ...was, progress })) });
      const error = result.found.length ? '' : result.total ? NOTHING_FOUND : NO_PHOTOS;
      setScan({ scanning: false, progress: null, result, error });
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
      setSaved({ mapId, added, dated, codes: picked.map((row) => row.code) });
      setUploadChoice(new Set(picked.map((row) => row.code)));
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
    const chosenPlan = plan.filter((row) => uploadChoice.has(row.code) && row.send.length);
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
  const showCountries = Boolean(scan.result?.found.length) && !scan.scanning;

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
          {showCountries ? (
            maps.options.length ? (
              map ? (
                <ScanCountriesCard
                  rows={rows}
                  chosen={chosen}
                  onToggle={toggle(setChosen)}
                  onAll={(all) => setChosen(all ? new Set(rows.map((row) => row.code)) : new Set())}
                  mapId={mapId}
                  mapOptions={maps.options}
                  onMap={setMapChoice}
                  visitsByCode={visitsByCode}
                  saving={saving}
                  saved={savedHere}
                  error={saveError}
                  onSave={colourIn}
                />
              ) : (
                <p className='ticket-edge bg-paper-cream px-6 py-4'>Loading your map…</p>
              )
            ) : (
              <p className='ticket-edge bg-paper-cream px-6 py-4'>
                {maps.loading ? 'Loading your maps…' : maps.error || 'You need a map of your own (or one you co-own) to colour in.'}
              </p>
            )
          ) : null}
          {run ? (
            <ScanUploadCard
              progress={run.progress}
              mapId={run.mapId}
              error={run.error}
              stoppedEarly={run.stopped}
              isOwner={isOwner}
              canMakeRoom={upgrade.available}
              onMakeRoom={runMakeRoom}
              onStop={() => uploadStopRef.current?.abort()}
            />
          ) : null}
          {/* Again after a run, to carry on or upload more once there's room: what's on the map
              already is counted, never sent twice */}
          {savedHere && plan.length && !uploading ? (
            <ScanPhotosCard
              plan={plan}
              chosen={uploadChoice}
              onToggle={toggle(setUploadChoice)}
              onAll={(all) => setUploadChoice(all ? new Set(plan.map((row) => row.code)) : new Set())}
              isOwner={isOwner}
              keepsPrintCopy={map?.uploadRules?.keepsOriginals === false}
              mustVerify={mustVerify}
              mapLocked={Boolean(map?.uploadRules?.locked)}
              canMakeRoom={upgrade.available}
              onMakeRoom={makeRoom}
              onStart={startUpload}
            >
              <ScanTripChoices tripPlan={tripPlan} chosen={tripChoice} onToggle={toggleTrip} />
            </ScanPhotosCard>
          ) : null}
        </AppPageShell>
      </UpgradeMapContext.Provider>
    </>
  );
}

export default ScanPage;
