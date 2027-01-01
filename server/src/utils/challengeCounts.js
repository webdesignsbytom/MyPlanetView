// What a friends challenge counts on a map (docs/API.md "Friends challenges"; docs/history/HISTORY.md job
// 23): each measure turns the map's rows (domain/challengeCounts.js loadChallengeRows) into
// items, `{ key, at, amount, proved, ref }`: `at` the item's own day (for the dates and the race
// to a target; null when it has none), `amount` 1 or km, `proved` when a photo backs it (or a
// boarding pass, a flight), `ref` what to open on the map to add one. Pure.
//
// The rules (the user's decisions, 20 Dec 2026): scores come from the map's own data wherever
// they can; hand ticks count, unless the challenge counts only what has a photo; in a challenge
// with dates an item counts when its own day falls in them, never the day it was ticked on for
// what has a better day (a photo's, a trip's, the "First went" day).
import { COUNTED_VISIT_STATUSES } from './travelValidation.js';
import { isSpecialPlace } from './specialPlaces.js';
import { countedCountryCodes } from './ukNations.js';
import { inWindow, proofPhotoCounts } from './challenges.js';
import { CAPITAL_SUGGESTION_KM, capitalByKey, capitalCountKey, capitalPlace } from './capitals.js';
import { ONE_SHOT_BY_KEY } from './constants/oneShots.js';
import { homeOf, tripDays } from './travelStats.js';
import { travelJourneys } from './tripDistance.js';
import { DAY_MS } from './time.js';
import { distanceMeters } from './distance.js';

const time = (value) => (value == null ? null : new Date(value).getTime());
const earliest = (values) => {
  const times = values.map(time).filter((t) => t !== null);
  return times.length ? new Date(Math.min(...times)) : null;
};

// A completed trip's stop's day: its own, else the trip's
const stopDay = (stop) => stop.arriveOn ?? stop.tripStartDate ?? stop.tripEndDate ?? null;

/** Countries been to: COUNTRIES (in the dates, or all time) and NEW_COUNTRIES (first been to in the dates). */
function countryItems(measure, rows, window) {
  const counted = (rows.visits ?? []).filter((v) => COUNTED_VISIT_STATUSES.includes(v.status));
  const visitOf = new Map(counted.map((v) => [v.countryCode, v]));
  const codes = countedCountryCodes(
    counted.map((v) => v.countryCode).filter((code) => !isSpecialPlace(code)),
    Boolean(rows.map?.splitUk),
  );
  const stopsOf = new Map();
  for (const stop of rows.stops ?? []) {
    const day = stopDay(stop);
    if (day) stopsOf.set(stop.countryCode, [...(stopsOf.get(stop.countryCode) ?? []), day]);
  }
  const firstPhoto = rows.firstPhotoByCountry ?? new Map();
  const firstPhotoInDates = rows.firstPhotoInWindow ?? new Map();
  return codes.flatMap((code) => {
    const visit = visitOf.get(code);
    // Marked by hand with no "First went" day: the day it was marked, only when that's all it has.
    // A photo or a completed trip's stop dates it better (2 Jan 2027, the browser test run's
    // finding 22: Slovenia, ticked in 2027 and on a trip in September 2024, counted in a 2027
    // challenge from the day it was ticked)
    const dated = firstPhoto.has(code) || stopsOf.has(code);
    const marked = visit && visit.source === 'MANUAL' && !visit.firstVisitedOn && !dated ? visit.createdAt : null;
    const days = [firstPhoto.get(code), ...(stopsOf.get(code) ?? []), visit?.firstVisitedOn, marked];
    const ref = { kind: 'country', code };
    if (!window) return [{ key: code, at: earliest(days), amount: 1, proved: firstPhoto.has(code), ref }];
    if (measure === 'NEW_COUNTRIES') {
      const first = earliest(days);
      return inWindow(first, window) ? [{ key: code, at: first, amount: 1, proved: firstPhotoInDates.has(code), ref }] : [];
    }
    const inDates = earliest([firstPhotoInDates.get(code), ...days.slice(1)].filter((day) => day && inWindow(day, window)));
    return inDates ? [{ key: code, at: inDates, amount: 1, proved: firstPhotoInDates.has(code), ref }] : [];
  });
}

/** Landmarks stamped, a photo's stamp or a "been here" tick (WORLD_HERITAGE: the sites only). */
function landmarkItems(measure, rows, window, unesco) {
  const shots = new Map();
  for (const stamp of rows.stamps ?? []) {
    if (!inWindow(stamp.shotAt, window)) continue;
    const kept = shots.get(stamp.landmarkId);
    if (!kept || new Date(stamp.shotAt) < kept) shots.set(stamp.landmarkId, new Date(stamp.shotAt));
  }
  const ticks = new Map((rows.landmarkTicks ?? []).filter((t) => inWindow(t.createdAt, window)).map((t) => [t.landmarkId, new Date(t.createdAt)]));
  const ids = new Set([...shots.keys(), ...ticks.keys()]);
  return [...ids]
    .filter((id) => measure !== 'WORLD_HERITAGE' || unesco.has(id))
    .map((id) => ({ key: id, at: earliest([shots.get(id), ticks.get(id)]), amount: 1, proved: shots.has(id), ref: { kind: 'landmark', landmarkId: id } }));
}

/**
 * Capital cities ticked, backed by a photo within CAPITAL_SUGGESTION_KM of it. A place counts once
 * (capitalCountKey, 26 Dec 2026, the user's rule): on its first capital ticked in the window, and
 * proved when a photo backs any of its capitals ticked.
 */
function capitalItems(rows, window) {
  const squares = rows.photoSquares ?? [];
  const near = (capital) =>
    squares.some((square) => distanceMeters(Number(square.lat), Number(square.lng), capital.lat, capital.lng) / 1000 <= CAPITAL_SUGGESTION_KM);
  const byPlace = new Map();
  for (const tick of rows.capitalTicks ?? []) {
    const capital = capitalByKey(tick.capitalKey);
    if (!capital || !inWindow(tick.createdAt, window)) continue;
    const at = new Date(tick.createdAt);
    const kept = byPlace.get(capitalCountKey(capital));
    if (kept) {
      kept.proved = kept.proved || near(capital);
      if (at < kept.at) kept.at = at;
      continue;
    }
    const ref = { kind: 'capital', capitalKey: capital.key, code: capitalPlace(capital, Boolean(rows.map?.splitUk)), name: capital.name };
    byPlace.set(capitalCountKey(capital), { key: capital.key, at, amount: 1, proved: near(capital), ref });
  }
  return [...byPlace.values()];
}

/** Life's One Shots ticked (one list, or all): their "seen" day, else the day ticked. */
function oneShotItems(rows, window, list) {
  return (rows.oneShots ?? []).flatMap((tick) => {
    const shot = ONE_SHOT_BY_KEY.get(tick.itemKey);
    if (!shot || (list && shot.list !== list)) return [];
    const at = new Date(tick.seenOn ?? tick.createdAt);
    if (!inWindow(at, window)) return [];
    return [{ key: tick.itemKey, at, amount: 1, proved: tick.photos > 0, ref: { kind: 'oneShot', itemKey: tick.itemKey, name: shot.name } }];
  });
}

/** Things ticked off the map's own bucket list: the day done, else the day ticked. */
function bucketItems(rows, window) {
  return (rows.bucketTicks ?? []).flatMap((tick) => {
    const at = new Date(tick.happenedOn ?? tick.createdAt);
    if (!inWindow(at, window)) return [];
    return [{ key: tick.bucketItemId, at, amount: 1, proved: tick.photos > 0, ref: { kind: 'bucket', bucketItemId: tick.bucketItemId, name: tick.title } }];
  });
}

/** Flights in the log, on the day flown; a boarding pass backs one. */
const flightItems = (rows, window) =>
  (rows.flights ?? [])
    .filter((flight) => inWindow(flight.flownOn, window))
    .map((flight) => ({ key: flight.id, at: new Date(flight.flownOn), amount: 1, proved: flight.source === 'BOARDING_PASS', ref: null }));

const tripRef = (trip) => ({ kind: 'trip', tripId: trip.id, name: trip.title });

/**
 * The distance travelled, as every page counts it (utils/tripDistance.js; 2 Jan 2027, the user:
 * "all stats should match and be correct"): each completed trip's legs that weren't flown, one
 * item a trip on its last leg's day in the dates, backed by its photos; each flight on its day,
 * backed by a boarding pass; and home and back to each place no trip or flight reached, on the day
 * it was first visited (all time only when it has none).
 */
function distanceItems(rows, window, positions) {
  const trips = new Map((rows.trips ?? []).map((trip) => [trip.id, trip]));
  const flights = new Map((rows.flights ?? []).map((flight) => [flight.id, flight]));
  const homeCountryCode = homeOf({ homeCountryCode: rows.map?.homeCountryCode ?? null, ownerId: rows.map?.ownerId ?? null, travellers: rows.travellers ?? [] });
  const visits = (rows.visits ?? []).filter((v) => COUNTED_VISIT_STATUSES.includes(v.status));
  const parts = travelJourneys({ trips: [...trips.values()], flights: [...flights.values()], visits, positions, homeCountryCode });
  const items = new Map();
  for (const part of parts) {
    const at = part.day ? new Date(`${part.day}T00:00:00.000Z`) : null;
    if (!part.km || (window && !inWindow(at, window))) continue;
    if (part.kind === 'leg') {
      const trip = trips.get(part.tripId);
      const kept = items.get(part.tripId);
      if (kept) {
        kept.amount += part.km;
        if (at && (!kept.at || at > kept.at)) kept.at = at;
      } else items.set(part.tripId, { key: part.tripId, at, amount: part.km, proved: trip?.photos > 0, ref: trip ? tripRef(trip) : null });
    } else if (part.kind === 'flight') {
      items.set(part.key, { key: part.key, at, amount: part.km, proved: flights.get(part.key)?.source === 'BOARDING_PASS', ref: null });
    } else items.set(part.key, { key: part.key, at, amount: part.km, proved: false, ref: null });
  }
  return [...items.values()];
}

/** Days away on completed trips: a day each, a day two trips share once, backed by a trip's photos. */
function dayItems(rows, window) {
  const days = new Map();
  for (const trip of rows.trips ?? []) {
    const range = tripDays(trip);
    if (!range) continue;
    for (let day = range[0]; day <= range[1]; day += 1) {
      const at = new Date(day * DAY_MS);
      if (!inWindow(at, window)) continue;
      const kept = days.get(day);
      if (!kept || (!kept.proved && trip.photos > 0)) days.set(day, { key: String(day), at, amount: 1, proved: trip.photos > 0, ref: tripRef(trip) });
    }
  }
  return [...days.values()];
}

// A proof counts while its photo is a photo on the map that counts, not hidden, and (with
// dates) taken in them
const proofCounts = (proof, mapId, window) => proofPhotoCounts(proof.photo, mapId, window);

// A proof's day: when its photo was taken with dates, else when it was added (the race)
const proofDay = (proof, window) => new Date(window ? proof.photo.shotAt : proof.createdAt);

/** OWN_RESULTS: each result someone added, its number. */
const resultItems = (proofs, mapId, window) =>
  proofs
    .filter((proof) => proof.amount && proofCounts(proof, mapId, window))
    .map((proof) => ({ key: proof.id, at: proofDay(proof, window), amount: proof.amount, proved: true, ref: null }));

/** CHECKLIST: each thing done, by a photo linked to it, or a One Shot thing ticked on the map with a photo. */
function checklistItems(proofs, mapId, window, rows, things) {
  const doneAt = new Map();
  for (const proof of proofs) {
    if (!proof.itemId || !proofCounts(proof, mapId, window)) continue;
    doneAt.set(proof.itemId, proofDay(proof, window));
  }
  const shots = new Map((rows.oneShots ?? []).filter((tick) => tick.photos > 0).map((tick) => [tick.itemKey, new Date(tick.seenOn ?? tick.createdAt)]));
  return things.flatMap((thing) => {
    let at = doneAt.get(thing.id) ?? null;
    if (!at && thing.oneShotKey && shots.has(thing.oneShotKey) && inWindow(shots.get(thing.oneShotKey), window)) at = shots.get(thing.oneShotKey);
    return at ? [{ key: thing.id, at, amount: 1, proved: true, ref: { kind: 'item', itemId: thing.id } }] : [];
  });
}

/**
 * One person's items for a challenge, from their counting map's rows. `context`: `{ window,
 * positions, unesco, proofs (theirs), things (a list's), mapId }`. With `photosOnly`, only
 * what a photo backs.
 */
export function challengeItems(challenge, rows, context) {
  const { window = null, positions = new Map(), unesco = new Set(), proofs = [], things = [], mapId = null } = context;
  let items;
  switch (challenge.measure) {
    case 'COUNTRIES':
    case 'NEW_COUNTRIES':
      items = countryItems(challenge.measure, rows, window);
      break;
    case 'LANDMARKS':
    case 'WORLD_HERITAGE':
      items = landmarkItems(challenge.measure, rows, window, unesco);
      break;
    case 'CAPITALS':
      items = capitalItems(rows, window);
      break;
    case 'ONE_SHOTS':
      items = oneShotItems(rows, window, challenge.oneShotList ?? null);
      break;
    case 'BUCKET_LIST':
      items = bucketItems(rows, window);
      break;
    case 'FLIGHTS':
      items = flightItems(rows, window);
      break;
    case 'DISTANCE':
      items = distanceItems(rows, window, positions);
      break;
    case 'DAYS_AWAY':
      items = dayItems(rows, window);
      break;
    case 'OWN_RESULTS':
      items = resultItems(proofs, mapId, window);
      break;
    case 'CHECKLIST':
      items = checklistItems(proofs, mapId, window, rows, things);
      break;
    default:
      items = [];
  }
  return challenge.photosOnly ? items.filter((item) => item.proved) : items;
}

/**
 * What still has no photo, to ask for one (each opening its place on the map): each thing
 * once, at most `max`. Flights never (a boarding pass can't be added after). -> `{ total, refs }`
 */
export function unprovedRefs(items, max = 20) {
  const seen = new Map();
  for (const item of items) {
    if (item.proved || !item.ref) continue;
    const ref = item.ref;
    const key = `${ref.kind}:${ref.code ?? ref.landmarkId ?? ref.capitalKey ?? ref.itemKey ?? ref.bucketItemId ?? ref.tripId ?? ref.itemId}`;
    if (!seen.has(key)) seen.set(key, ref);
  }
  return { total: seen.size, refs: [...seen.values()].slice(0, max) };
}
