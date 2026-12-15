// The trips beside a country's own map (15 Dec 2026, the user's wish: "when looking at a open
// country ... in the left hand side a little section for my 3 trips ... with the first image
// from each trip and the title"; wide screens only, CountryMapTrips). Pure: the trips come from
// the map's trip list, the pictures from its photo folders (GET …/photo-groups, usePhotoGroups).
import { REGION_PARENT } from './regionPlaces';
import { UK, UK_NATION_CODES } from './ukNations';

/** The places a country's own map holds: the country, its regions, and on the UK's its nations. */
export function placesOnCountryMap(code) {
  const regions = Object.keys(REGION_PARENT).filter((region) => REGION_PARENT[region] === code);
  return new Set([code, ...regions, ...(code === UK ? UK_NATION_CODES : [])]);
}

// Oldest first, by the first day the trip has; one with no dates last
const firstDay = (trip) => trip.startDate || trip.endDate || '9999';
const oldestFirst = (a, b) => firstDay(a.trip).localeCompare(firstDay(b.trip)) || String(a.trip.title).localeCompare(String(b.trip.title));

/**
 * The trips that went to a country, for its own map: each of the map's trips (its own and the
 * group trips added to it) that has a stop there and isn't only planned (`countryCodes`; the
 * planned ones are on the place's ticket, and a share link's trips carry no places), or that has
 * photos there. Oldest first. Each `{ trip, cover }`: the cover its first photo there, as the
 * ticket's trip albums show it (the country's gallery order), else the trip's own cover, else null.
 * `groups`: the photo folders, or null while they load.
 */
export function countryMapTrips(code, trips = [], groups = null) {
  if (!code) return [];
  const places = placesOnCountryMap(code);
  // Each trip's first photo here (the UK's map: the first nation's in the folders' order)
  const covers = new Map();
  const withPhotos = new Set();
  for (const group of groups?.groups ?? []) {
    if (!group.tripId || !places.has(group.countryCode)) continue;
    withPhotos.add(group.tripId);
    if (!covers.has(group.tripId) && group.cover?.thumbUrl) covers.set(group.tripId, group.cover.thumbUrl);
  }
  return trips
    .filter((trip) => withPhotos.has(trip.id) || (trip.status !== 'PLANNED' && (trip.countryCodes ?? []).some((c) => places.has(c))))
    .map((trip) => ({ trip, cover: covers.get(trip.id) ?? trip.coverThumbUrl ?? null }))
    .sort(oldestFirst);
}
