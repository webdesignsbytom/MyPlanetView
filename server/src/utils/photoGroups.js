// The photo album's folders (docs/API.md "Photo folders"; 15 Dec 2026, the user's wish: one
// photo, three ways in: the whole album, its country's folder, its trip's folder, and inside a
// country a folder for each trip there). Pure: domain/photoGroups.js reads, this sorts them.
import { UK } from './ukNations.js';

const NO_TRIP = '';

/**
 * Where a photo's country puts it in the album: on a map that splits the UK, a UK photo whose
 * nation isn't chosen yet is unplaced (null), as the photo lists put it (domain/photos.js).
 */
export const folderCountry = (countryCode, splitUk) => (!countryCode || (countryCode === UK && splitUk) ? null : countryCode);

// By code, the unplaced (null) last
const byCode = (a, b) => (a.countryCode === b.countryCode ? 0 : !a.countryCode ? 1 : !b.countryCode ? -1 : a.countryCode < b.countryCode ? -1 : 1);

const earlier = (a, b) => (!a ? b : !b ? a : a < b ? a : b);
const later = (a, b) => (!a ? b : !b ? a : a > b ? a : b);

function addTo(folders, key, fields, group) {
  const folder = folders.get(key) ?? { ...fields, count: 0, firstShotAt: null, lastShotAt: null, coverId: null };
  folder.count += group.count;
  folder.firstShotAt = earlier(folder.firstShotAt, group.firstShotAt);
  folder.lastShotAt = later(folder.lastShotAt, group.lastShotAt);
  folders.set(key, folder);
  return folder;
}

// The first of two covers by the country gallery's order: position, then id
const firstInGallery = (a, b) =>
  !a ? b : !b ? a : a.countryPosition < b.countryPosition || (a.countryPosition === b.countryPosition && a.id < b.id) ? a : b;

const MONTH = /^\d{4}-\d{2}$/;

/**
 * The months the photos were taken in, newest first: the album's "By date taken", its years and
 * months down the side (17 Dec 2026, the user's redesign). By `shotAt` (taken, else added), as the
 * photo lists' `shotFrom` and `shotTo` keep them. `counts` `[{ month: 'YYYY-MM', count }]` and
 * `covers` `[{ id, month }]` as domain/photoGroups.js reads them -> `[{ month, count, coverId }]`.
 */
export function photoMonths({ counts = [], covers = [] } = {}) {
  const coverOf = new Map(covers.map((cover) => [cover.month, cover.id]));
  return counts
    .filter((row) => MONTH.test(row.month ?? ''))
    .map((row) => ({ month: row.month, count: Number(row.count), coverId: coverOf.get(row.month) ?? null }))
    .sort((a, b) => (a.month < b.month ? 1 : a.month > b.month ? -1 : 0));
}

/**
 * The folders: `{ total, countries, unplaced, trips, noTrip, groups, months }`, each folder
 * `{ count, firstShotAt, lastShotAt, coverId }` (Dates, as read) with its `countryCode`, `tripId`
 * or both (`groups`: a country's trip folders, `tripId` null for its photos on no trip, and
 * `countryCode` null for the unplaced ones). `unplaced` and `noTrip` are null when empty.
 * Covers: a country's (and a group's) first photo in the country's gallery, a trip's first in
 * the trip's. Countries and groups by code, trips by their newest photo first. `months` (photoMonths)
 * the months taken in, newest first, each with its newest photo as its cover.
 */
export function photoFolders({ counts = [], covers = { byGroup: [], byTrip: [] }, months = {}, splitUk = false }) {
  const groups = new Map();
  const countries = new Map();
  const trips = new Map();
  const onNoTrip = new Map();
  let total = 0;

  for (const row of counts) {
    const countryCode = folderCountry(row.countryCode, splitUk);
    const tripId = row.tripId ?? null;
    total += row.count;
    addTo(groups, `${countryCode ?? NO_TRIP}|${tripId ?? NO_TRIP}`, { countryCode, tripId }, row);
    addTo(countries, countryCode ?? NO_TRIP, { countryCode }, row);
    addTo(tripId ? trips : onNoTrip, tripId ?? NO_TRIP, tripId ? { tripId } : {}, row);
  }
  const noTrip = onNoTrip.get(NO_TRIP) ?? null;

  // Each group's cover, and each country's: the first of its groups' covers in the gallery
  const groupCover = new Map();
  const countryCover = new Map();
  for (const cover of covers.byGroup ?? []) {
    const countryCode = folderCountry(cover.countryCode, splitUk);
    const groupKey = `${countryCode ?? NO_TRIP}|${cover.tripId ?? NO_TRIP}`;
    const countryKey = countryCode ?? NO_TRIP;
    const row = { id: cover.id, countryPosition: Number(cover.countryPosition) };
    groupCover.set(groupKey, firstInGallery(groupCover.get(groupKey), row));
    countryCover.set(countryKey, firstInGallery(countryCover.get(countryKey), row));
  }
  for (const [key, folder] of groups) folder.coverId = groupCover.get(key)?.id ?? null;
  for (const [key, folder] of countries) folder.coverId = countryCover.get(key)?.id ?? null;
  for (const cover of covers.byTrip ?? []) {
    const folder = trips.get(cover.tripId);
    if (folder) folder.coverId = cover.id;
  }
  if (noTrip) {
    // The photos on no trip: the first such group's cover, in the album's country order
    const firstGroup = [...groups.values()]
      .filter((group) => !group.tripId && group.coverId)
      .sort(byCode)[0];
    noTrip.coverId = firstGroup?.coverId ?? null;
  }

  const newestFirst = (a, b) => String(b.lastShotAt?.toISOString?.() ?? b.lastShotAt ?? '').localeCompare(String(a.lastShotAt?.toISOString?.() ?? a.lastShotAt ?? ''));
  const unplaced = countries.get(NO_TRIP) ?? null;
  countries.delete(NO_TRIP);
  return {
    total,
    countries: [...countries.values()].sort(byCode),
    unplaced: unplaced && { count: unplaced.count, firstShotAt: unplaced.firstShotAt, lastShotAt: unplaced.lastShotAt, coverId: unplaced.coverId },
    trips: [...trips.values()].sort(newestFirst),
    noTrip,
    groups: [...groups.values()].sort((a, b) => byCode(a, b) || (a.tripId ?? '').localeCompare(b.tripId ?? '')),
    months: photoMonths(months),
  };
}

/** Every cover a set of folders names, once each. */
export function folderCoverIds(folders) {
  const ids = new Set();
  const add = (folder) => folder?.coverId && ids.add(folder.coverId);
  folders.countries.forEach(add);
  folders.trips.forEach(add);
  folders.groups.forEach(add);
  (folders.months ?? []).forEach(add);
  add(folders.unplaced);
  add(folders.noTrip);
  return [...ids];
}
