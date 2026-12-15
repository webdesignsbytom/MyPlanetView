// What you saw on a trip (docs/API.md "Seen on a trip"; 15 Dec 2026, the user's wish: "the 2015
// trip i went to somewhere and saw a monument and a bear. so those get filled in the albums for
// monuments and the one shots, but i also see them in my 2015 folder"). Nothing is stored: a
// landmark is the trip's when one of the trip's photos stamps it, or it's ticked "been here" and
// is one of the trip's stops; a One Shot when one of its photos is on the trip, or it was seen
// on a day of the trip in one of the trip's places. Pure: domain/tripSeen.js reads.
import { toDateOnly } from './travelValidation.js';

/**
 * The trip's days as `{ from, to }` (YYYY-MM-DD, `to` included), or null with no start. With no
 * end, the start day alone, or up to `today` while the trip is ACTIVE.
 */
export function tripDays(trip, today) {
  const from = toDateOnly(trip.startDate);
  if (!from) return null;
  const end = toDateOnly(trip.endDate);
  if (end) return { from, to: end < from ? from : end };
  return { from, to: trip.status === 'ACTIVE' && today > from ? today : from };
}

/**
 * The landmarks seen: `[{ landmark, how, photoIds }]`, those stamped by the trip's photos first
 * (`how: 'photo'`, `photoIds` earliest shot first), then the stops' ticked ones (`how: 'tick'`).
 * `matches` are the trip's photos' confirmed matches, `{ landmark, photoId, shotAt }`.
 */
export function seenLandmarks({ matches = [], stopLandmarkIds = [], tickedIds = [], landmarksById = new Map() }) {
  const byLandmark = new Map();
  const sorted = [...matches].sort((a, b) => new Date(a.shotAt) - new Date(b.shotAt) || String(a.photoId).localeCompare(String(b.photoId)));
  for (const match of sorted) {
    const seen = byLandmark.get(match.landmark.id) ?? { landmark: match.landmark, how: 'photo', photoIds: [] };
    if (!seen.photoIds.includes(match.photoId)) seen.photoIds.push(match.photoId);
    byLandmark.set(match.landmark.id, seen);
  }
  const ticked = new Set(tickedIds);
  for (const id of new Set(stopLandmarkIds)) {
    if (byLandmark.has(id) || !ticked.has(id) || !landmarksById.has(id)) continue;
    byLandmark.set(id, { landmark: landmarksById.get(id), how: 'tick', photoIds: [] });
  }
  return [...byLandmark.values()];
}

/**
 * Whether a One Shot was seen on the trip: one of its photos is on it (`tripPhotoIds`), or it's
 * dated to a day (never just a month or year) of the trip, in one of the trip's places or with
 * no place given.
 */
export function oneShotOnTrip(shot, { days, places, tripPhotoIds }) {
  if ((shot.photoIds ?? []).some((id) => tripPhotoIds.has(id))) return true;
  if (!days || shot.datePrecision !== 'DAY') return false;
  const on = toDateOnly(shot.seenOn);
  if (!on || on < days.from || on > days.to) return false;
  return !shot.countryCode || places.has(shot.countryCode);
}
