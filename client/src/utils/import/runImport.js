// Running an import from Polarsteps onto a map (docs/API.md "Importing from Polarsteps"), in
// the browser: what the map has imported already, then the chosen trips (20 a request), then
// each photo through the usual upload (utils/photos/uploadPhoto.js, the map's plan deciding
// the copies), then each step's story as a moment with its photos. Everything carries its
// key, so a second run adds only what's missing. A photo over the plan's photos per country
// is left out and counted; a "slow down" (429) waits as long as the server says and goes on.
import { getImports, importTrips } from '@/api/importsApi';
import { createMoment } from '@/api/travelApi';
import { uploadPhoto } from '@/utils/photos/uploadPhoto';
import { storyPayload, tripPayload } from './polarsteps';
import { makePatient, statusOf, stopped } from './patiently';

const TRIPS_PER_REQUEST = 20;
const FIRST_FAILURES_KEPT = 5;
// The server's words for an item imported before (responses.js photoAlreadyImported, momentAlreadyImported)
const ALREADY = /imported already/i;

/**
 * Run the import. `trips` from readPolarstepsExport (the chosen ones); `uploadRules` the map's
 * (its reply's). `onProgress(progress)` after each step. Resolves the final progress:
 * `{ stage: 'done', trips, tripsNew, photos, photosTotal, already, full, failed, stories,
 * storiesAlready, storiesTotal, failures }`; rejects with an AbortError when `signal` stops it.
 * `stories` counts only the stories this run added and `storiesAlready` those an earlier run
 * brought, as `photos` and `already` do (2 Jan 2027, the browser test run's finding 32: a second
 * run said "Stories: 1 of 1" though the story was there already and nothing was added).
 * `onTripIds(ids)`: the map's trip ids this run adds to, as it learns them (those imported before,
 * then each batch's), so the page can forget their kept lists even after a stop (1 Jan 2027, the
 * browser test run's finding 31: changes away from the map page didn't show there).
 */
export async function runPolarstepsImport({ mapId, trips, withPhotos = true, withStories = true, uploadRules = null, onProgress, onTripIds, signal }) {
  const holders = (trip) => [...trip.steps, trip.loose];
  const progress = {
    stage: 'trips',
    trips: 0,
    tripsTotal: trips.length,
    tripsNew: 0,
    photos: 0,
    photosTotal: withPhotos ? trips.reduce((n, trip) => n + trip.photos, 0) : 0,
    already: 0,
    full: 0,
    failed: 0,
    stories: 0,
    storiesAlready: 0,
    storiesTotal: withStories ? trips.reduce((n, trip) => n + trip.stories, 0) : 0,
    waitingUntil: null,
    failures: [],
  };
  const report = () => onProgress?.({ ...progress, failures: [...progress.failures] });
  const fail = (err) => {
    progress.failed += 1;
    if (progress.failures.length < FIRST_FAILURES_KEPT) progress.failures.push(err?.friendlyMessage || err?.message || 'Something went wrong.');
  };
  // Waits out a 429, as often as it takes
  const patiently = makePatient({
    signal,
    onWait: (until) => {
      progress.waitingUntil = until;
      report();
    },
  });

  report();
  const done = await patiently(() => getImports(mapId));
  const donePhotos = new Set(done.photos ?? []);
  const doneStories = new Set(done.moments ?? []);

  // The trips, with their stops
  const tripIds = new Map((done.trips ?? []).map((trip) => [trip.key, trip.tripId]));
  const tellTripIds = () => onTripIds?.([...new Set(tripIds.values())].filter(Boolean));
  tellTripIds();
  for (let i = 0; i < trips.length; i += TRIPS_PER_REQUEST) {
    const batch = trips.slice(i, i + TRIPS_PER_REQUEST);
    const answer = await patiently(() => importTrips(mapId, batch.map(tripPayload)));
    for (const row of answer.trips ?? []) {
      tripIds.set(row.key, row.tripId);
      if (row.created) progress.tripsNew += 1;
    }
    tellTripIds();
    progress.trips += batch.length;
    report();
  }

  // The photos, a step at a time, remembering each step's for its story
  const savedByStep = new Map();
  if (withPhotos) {
    progress.stage = 'photos';
    report();
    outer: for (const trip of trips) {
      const tripId = tripIds.get(trip.key);
      for (const holder of holders(trip)) {
        for (const photo of holder.photos) {
          if (signal?.aborted) throw stopped();
          if (donePhotos.has(photo.key)) {
            progress.already += 1;
            report();
            continue;
          }
          try {
            const blob = await photo.entry.read();
            const file = new File([blob], photo.name, { type: photo.type });
            const { photo: saved } = await patiently(() =>
              uploadPhoto({
                mapId,
                tripId,
                file,
                countryCode: holder.countryCode ?? undefined,
                uploadRules,
                importedFrom: photo.key,
                fallbackTakenAt: holder.takenAt ?? undefined,
              }),
            );
            progress.photos += 1;
            donePhotos.add(photo.key);
            if (holder.id) savedByStep.set(holder.id, [...(savedByStep.get(holder.id) ?? []), saved.id]);
          } catch (err) {
            if (err?.name === 'AbortError') throw err;
            const status = statusOf(err);
            if (status === 409 && ALREADY.test(err.friendlyMessage ?? '')) progress.already += 1;
            // The plan's photos for this country (or its storage) are used up
            else if (status === 409) progress.full += 1;
            // The map is locked: no photo will go, so stop trying
            else if (status === 403) {
              fail(err);
              break outer;
            } else fail(err);
          }
          report();
        }
      }
    }
  }

  // Each step's story, as a moment with its photos
  if (withStories) {
    progress.stage = 'stories';
    report();
    for (const trip of trips) {
      const tripId = tripIds.get(trip.key);
      for (const step of trip.steps) {
        if (!step.text || !step.countryCode) continue;
        const body = storyPayload(step, { tripId, photoIds: savedByStep.get(step.id) ?? [] });
        if (doneStories.has(body.importedFrom)) {
          progress.storiesAlready += 1;
          report();
          continue;
        }
        try {
          await patiently(() => createMoment(mapId, body));
          progress.stories += 1;
        } catch (err) {
          if (err?.name === 'AbortError') throw err;
          // Brought by another run meanwhile (the server's momentAlreadyImported)
          if (statusOf(err) === 409) progress.storiesAlready += 1;
          else fail(err);
        }
        report();
      }
    }
  }

  progress.stage = 'done';
  report();
  return { ...progress };
}
