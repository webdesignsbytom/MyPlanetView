// The photo scan's step 3 (job 17): uploading the chosen countries' photos, one at a time,
// through the usual upload (utils/photos/uploadPhoto.js: the map's plan decides the copies),
// each with its scan key, so it's never on the map twice. The plan (photoScan.js uploadPlan)
// already left out what the plan's photos per country have no room for; a country the server
// says is full after all (its count moved, or a photo placed elsewhere by its position) is
// skipped from there, and a full storage stops it. A "slow down" (429) waits and goes on.
import { uploadPhoto } from '@/utils/photos/uploadPhoto';
import { makePatient, statusOf, stopped } from '@/utils/import/patiently';

const FIRST_FAILURES_KEPT = 5;
// The server's words for a key already on the map (responses.js photoAlreadyImported)
const ALREADY = /imported already/i;

/**
 * Upload `plan`'s photos (uploadPlan's rows) to `mapId`, each on its trip from `tripOf` (scan key
 * -> trip id; the scan's trips, utils/scan/scanTrips.js), else on none. `onProgress(progress)` after each;
 * `onSent({ code, key, thumb })` after each one uploaded (`thumb` its small copy, for the page's
 * preview of what went: 22 Dec 2026, the user's wish).
 * Photos already on the map by their files (2 Jan 2027, the browser test run's finding 33; the
 * page's check, utils/photos/duplicatePhotos.js): `skip` holds the scan keys of those the person
 * chose to skip, counted as on the map already, and `hashOf` (scan key -> hash) gives each photo's
 * hash for its upload.
 * Resolves the final progress: `{ stage: 'done', sent, total, already, full, failed,
 * failures, limitError }` (`full` counts the plan's left-outs too; `limitError` the last
 * refusal that named a plan's limit, for the upgrade dialog); rejects with an AbortError once
 * `signal` stops it.
 */
export async function runScanUpload({ mapId, plan, tripOf = null, uploadRules = null, skip = null, hashOf = null, signal, onProgress, onSent, upload = uploadPhoto }) {
  const progress = {
    stage: 'photos',
    sent: 0,
    total: plan.reduce((n, row) => n + row.send.length, 0),
    already: 0,
    full: plan.reduce((n, row) => n + row.overCap, 0),
    failed: 0,
    waitingUntil: null,
    failures: [],
    limitError: null,
  };
  const report = () => onProgress?.({ ...progress, failures: [...progress.failures] });
  const fail = (err) => {
    progress.failed += 1;
    if (progress.failures.length < FIRST_FAILURES_KEPT) progress.failures.push(err?.friendlyMessage || err?.message || 'Something went wrong.');
  };
  const patiently = makePatient({
    signal,
    onWait: (until) => {
      progress.waitingUntil = until;
      report();
    },
  });

  report();
  const fullPlaces = new Set();
  let storageFull = false;
  outer: for (const row of plan) {
    for (const photo of row.send) {
      if (signal?.aborted) throw stopped();
      if (skip?.has(photo.key)) {
        progress.already += 1;
        report();
        continue;
      }
      if (storageFull || fullPlaces.has(row.code)) {
        progress.full += 1;
        report();
        continue;
      }
      try {
        const tripId = tripOf?.get(photo.key) ?? null;
        const contentHash = hashOf ? (hashOf.get(photo.key) ?? null) : undefined;
        const done = await patiently(() => upload({ mapId, tripId, file: photo.file, countryCode: row.code, uploadRules, importedFrom: photo.key, contentHash }));
        progress.sent += 1;
        onSent?.({ code: row.code, key: photo.key, thumb: done?.thumb ?? null });
      } catch (err) {
        if (err?.name === 'AbortError') throw err;
        const status = statusOf(err);
        if (status === 409 && ALREADY.test(err.friendlyMessage ?? '')) progress.already += 1;
        else if (status === 409) {
          // The plan's photos for this country, or its storage, are used up
          progress.full += 1;
          if (err.planLimit) progress.limitError = err;
          if (err.planLimit?.limit === 'storage') storageFull = true;
          else fullPlaces.add(row.code);
        } else if (status === 403) {
          // The map is locked (or the email isn't verified): no photo will go
          fail(err);
          break outer;
        } else fail(err);
      }
      report();
    }
  }

  progress.stage = 'done';
  report();
  return { ...progress, failures: [...progress.failures] };
}
