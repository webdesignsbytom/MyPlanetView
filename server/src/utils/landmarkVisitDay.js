// The day a landmark ticked "been here" was visited (2 Jan 2027, the user: "start adding dates to
// these landmarks ... so it can count them": the year in travel couldn't count a tick, as it had
// no date). The day they were there, not the day it was ticked, filled as it's ticked from what
// the map already knows, the way "First went" is (utils/firstVisits.js), and only from a strong
// match, else none (an editor can set it by hand). Pure, so tested on its own
// (tests/landmarkVisitDay.test.js); domain/landmarkVisits.js loads the rows.
import { EARTH_RADIUS_M, distanceMeters } from './distance.js';
import { stopDay, visitDay } from './firstVisits.js';

/**
 * Is a trip's stop at the landmark: the stop is the landmark, or its exact spot (an imported
 * step's) is within the landmark's match radius, as a photo's GPS is matched? A stop only in the
 * landmark's country or town is too weak a match to date it.
 */
export function stopAtLandmark(stop, landmark) {
  if (!stop || !landmark) return false;
  if (stop.landmarkId && stop.landmarkId === landmark.id) return true;
  if (typeof stop.latitude !== 'number' || typeof stop.longitude !== 'number') return false;
  if (typeof landmark.latitude !== 'number' || typeof landmark.longitude !== 'number') return false;
  return distanceMeters(stop.latitude, stop.longitude, landmark.latitude, landmark.longitude) <= (landmark.matchRadiusM ?? 500);
}

// Metres in a degree of latitude, on the Earth's mean radius (utils/distance.js)
const METRES_PER_DEGREE = (2 * Math.PI * EARTH_RADIUS_M) / 360;

/**
 * The box round a landmark a stop's exact spot must be in to be near enough (a little wider than
 * its match radius; stopAtLandmark measures it exactly), for the query:
 * `{ minLat, maxLat, minLng, maxLng }`.
 */
export function landmarkBox(landmark) {
  const dLat = ((landmark.matchRadiusM ?? 500) * 1.1) / METRES_PER_DEGREE;
  const dLng = dLat / Math.max(Math.cos((landmark.latitude * Math.PI) / 180), 0.01);
  return { minLat: landmark.latitude - dLat, maxLat: landmark.latitude + dLat, minLng: landmark.longitude - dLng, maxLng: landmark.longitude + dLng };
}

const earliest = (days) => days.filter(Boolean).sort()[0] ?? null;

/**
 * The best day the map has for a tick, as 'YYYY-MM-DD', else null:
 * 1. the earliest day taken of a photo matched to the landmark (a confirmed match or a GPS
 *    suggestion, which is within its radius; `photoTakenAts`, the photos' `takenAt`s: a photo with
 *    no date from its file says nothing of when it was taken);
 * 2. else the earliest of the completed trips' stops at it (stopAtLandmark): the stop's arrival,
 *    else its trip's start (`stops`: `[{ landmarkId, latitude, longitude, arriveOn, trip: { startDate } }]`);
 * 3. else its place's "First went" (`visit`: `{ status, firstVisitedOn }`, always one whole day),
 *    when the place is marked visited. Never a place lived in: the day someone moved there says
 *    nothing of when they saw a landmark.
 * Each day must be one a visit could have (1900 to tomorrow: firstVisits.js visitDay).
 */
export function landmarkVisitDay({ landmark, photoTakenAts = [], stops = [], visit = null }, now = new Date()) {
  const photoDay = earliest(photoTakenAts.map((takenAt) => visitDay(takenAt, now)));
  if (photoDay) return photoDay;
  const stopDayFound = earliest(stops.filter((stop) => stopAtLandmark(stop, landmark)).map((stop) => stopDay(stop, stop.trip, now)));
  if (stopDayFound) return stopDayFound;
  if (visit?.status === 'VISITED') return visitDay(visit.firstVisitedOn, now);
  return null;
}
