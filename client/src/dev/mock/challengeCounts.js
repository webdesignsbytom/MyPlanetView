// Mock mode only: what a friends challenge counts on a map (docs/history/HISTORY.md job 23), the server's
// utils/challengeCounts.js copied (a test compares them), over the mock store's rows read as the
// server's domain/challengeCounts.js reads its tables (rowsFromStore).
import { isSpecialPlace } from '@/utils/map/specialPlaces';
import { countedCountryCodes } from '@/utils/map/ukNations';
import { capitalByKey, capitalCountKey, capitalPlace } from '@/utils/map/capitalRules';
import { ONE_SHOT_BY_KEY } from '@/utils/oneShots/oneShotItems';
import { inWindow, proofPhotoCounts } from '@/utils/challenges/challengeRules';
import { CAPITAL_SUGGESTION_KM, photoSquares } from './capitals';
import { PLACE_POSITIONS, homeOf, tripDays, tripDistanceKm, untrippedKm } from './travelStats';
import { tickPhotoIds } from './handlers/oneShots';
import { landmarkById } from './views';
import { DAY_MS } from '@/utils/functions/time';
import { distanceKm } from '@/utils/functions/distance';

const COUNTED = ['VISITED', 'LIVED'];
const time = (value) => (value == null ? null : new Date(value).getTime());
const earliest = (values) => {
  const times = values.map(time).filter((t) => t !== null);
  return times.length ? new Date(Math.min(...times)) : null;
};
const stopDay = (stop) => stop.arriveOn ?? stop.tripStartDate ?? stop.tripEndDate ?? null;

function countryItems(measure, rows, window) {
  const counted = (rows.visits ?? []).filter((v) => COUNTED.includes(v.status));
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
    const marked = visit && visit.source === 'MANUAL' && !visit.firstVisitedOn ? visit.createdAt : null;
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

function capitalItems(rows, window) {
  const squares = rows.photoSquares ?? [];
  const near = (capital) =>
    squares.some((s) => distanceKm({ latitude: Number(s.lat), longitude: Number(s.lng) }, { latitude: capital.lat, longitude: capital.lng }) <= CAPITAL_SUGGESTION_KM);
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

function oneShotItems(rows, window, list) {
  return (rows.oneShots ?? []).flatMap((tick) => {
    const shot = ONE_SHOT_BY_KEY.get(tick.itemKey);
    if (!shot || (list && shot.list !== list)) return [];
    const at = new Date(tick.seenOn ?? tick.createdAt);
    if (!inWindow(at, window)) return [];
    return [{ key: tick.itemKey, at, amount: 1, proved: tick.photos > 0, ref: { kind: 'oneShot', itemKey: tick.itemKey, name: shot.name } }];
  });
}

function bucketItems(rows, window) {
  return (rows.bucketTicks ?? []).flatMap((tick) => {
    const at = new Date(tick.happenedOn ?? tick.createdAt);
    if (!inWindow(at, window)) return [];
    return [{ key: tick.bucketItemId, at, amount: 1, proved: tick.photos > 0, ref: { kind: 'bucket', bucketItemId: tick.bucketItemId, name: tick.title } }];
  });
}

const flightItems = (rows, window) =>
  (rows.flights ?? [])
    .filter((flight) => inWindow(flight.flownOn, window))
    .map((flight) => ({ key: flight.id, at: new Date(flight.flownOn), amount: 1, proved: flight.source === 'BOARDING_PASS', ref: null }));

const tripRef = (trip) => ({ kind: 'trip', tripId: trip.id, name: trip.title });

function distanceItems(rows, window, positions) {
  const trips = rows.trips ?? [];
  const home = homeOf({ homeCountryCode: rows.map?.homeCountryCode ?? null, ownerId: rows.map?.ownerId ?? null, travellers: rows.travellers ?? [] });
  const homePoint = home ? (positions.get(home) ?? null) : null;
  const items = trips.flatMap((trip) => {
    const at = trip.endDate ?? trip.startDate ?? null;
    if (window && !inWindow(at, window)) return [];
    const km = tripDistanceKm(trip, positions, homePoint);
    return km > 0 ? [{ key: trip.id, at: at ? new Date(at) : null, amount: km, proved: trip.photos > 0, ref: tripRef(trip) }] : [];
  });
  if (!window) {
    const visited = (rows.visits ?? []).filter((v) => COUNTED.includes(v.status)).map((v) => v.countryCode);
    const km = untrippedKm({ completedTrips: trips, visitedCodes: visited, positions, homeCountryCode: home });
    if (km > 0) items.push({ key: 'untripped', at: null, amount: km, proved: false, ref: null });
  }
  return items;
}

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

const proofCounts = (proof, mapId, window) => proofPhotoCounts(proof.photo, mapId, window);
const proofDay = (proof, window) => new Date(window ? proof.photo.shotAt : proof.createdAt);

const resultItems = (proofs, mapId, window) =>
  proofs
    .filter((proof) => proof.amount && proofCounts(proof, mapId, window))
    .map((proof) => ({ key: proof.id, at: proofDay(proof, window), amount: proof.amount, proved: true, ref: null }));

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

/** The server's challengeItems. */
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

/** The server's unprovedRefs. */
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

// ── The store's rows, read as the server's loader reads its tables ──────────────

const shotOf = (photo) => photo.shotAt ?? photo.takenAt ?? photo.createdAt;

/** A map's rows for `measure`, as the server's loadChallengeRows gives them (null: no such map). */
export function rowsFromStore(db, mapId, window) {
  const map = db.maps.find((m) => m.id === mapId);
  if (!map) return null;
  const photos = db.photos.filter((p) => p.mapId === mapId);
  const firstPhoto = (list) => {
    const first = new Map();
    for (const photo of list) {
      if (!photo.countryCode) continue;
      const at = new Date(shotOf(photo));
      const kept = first.get(photo.countryCode);
      if (!kept || at < kept) first.set(photo.countryCode, at);
    }
    return first;
  };
  const trips = db.trips.filter((t) => t.mapId === mapId && t.status === 'COMPLETED');
  const tripIds = new Set(trips.map((t) => t.id));
  const stops = (db.stops || []).filter((s) => tripIds.has(s.tripId));
  const withPhotos = new Set(photos.map((p) => p.tripId).filter(Boolean));
  const photoMap = new Map(photos.map((p) => [p.id, p]));
  return {
    map: { splitUk: Boolean(map.splitUk), homeCountryCode: map.homeCountryCode ?? null, ownerId: map.ownerId },
    visits: db.visits.filter((v) => v.mapId === mapId),
    firstPhotoByCountry: firstPhoto(photos),
    firstPhotoInWindow: firstPhoto(photos.filter((p) => inWindow(shotOf(p), window))),
    stops: stops.map((s) => {
      const trip = trips.find((t) => t.id === s.tripId);
      return { countryCode: s.countryCode, arriveOn: s.arriveOn ?? null, tripStartDate: trip?.startDate ?? null, tripEndDate: trip?.endDate ?? null };
    }),
    trips: trips.map((t) => ({
      ...t,
      photos: withPhotos.has(t.id) ? 1 : 0,
      countryCodes: stops.filter((s) => s.tripId === t.id).map((s) => s.countryCode),
      stops: stops
        .filter((s) => s.tripId === t.id)
        .map((s) => {
          const landmark = s.landmarkId ? landmarkById(s.landmarkId) : null;
          return { ...s, landmark: landmark ? { latitude: landmark.latitude, longitude: landmark.longitude } : null };
        }),
    })),
    travellers: db.travellers.filter((t) => t.mapId === mapId),
    stamps: db.photoLandmarks
      .filter((pl) => pl.confirmed && photoMap.has(pl.photoId))
      .map((pl) => ({ landmarkId: pl.landmarkId, shotAt: shotOf(photoMap.get(pl.photoId)) })),
    landmarkTicks: (db.landmarkVisits || []).filter((v) => v.mapId === mapId),
    capitalTicks: (db.capitalVisits || []).filter((v) => v.mapId === mapId),
    photoSquares: photoSquares(mapId),
    oneShots: (db.oneShots || [])
      .filter((t) => t.mapId === mapId)
      .map((t) => ({ itemKey: t.itemKey, seenOn: t.seenOn ?? null, createdAt: t.createdAt, photos: tickPhotoIds(t).length })),
    bucketTicks: (db.moments || [])
      .filter((m) => m.mapId === mapId && m.bucketItemId)
      .map((m) => ({ bucketItemId: m.bucketItemId, title: m.title, happenedOn: m.happenedOn ?? null, createdAt: m.createdAt, photos: (m.photoIds || []).length })),
    flights: (db.flights || []).filter((f) => f.mapId === mapId),
  };
}

/** The World Heritage Sites among the landmarks (the mock's landmark list). */
export const unescoIds = (ids) => new Set(ids.filter((id) => landmarkById(id)?.isUnesco));

/** Every place's pin, for distance (the mock's positions). */
export const PLACE_PINS = PLACE_POSITIONS;

/** A landmark's name and place, for the things still without a photo. */
export const landmarkName = (id) => {
  const landmark = landmarkById(id);
  return landmark ? { name: landmark.name, countryCode: landmark.countryCode } : null;
};
