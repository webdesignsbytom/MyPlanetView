// The photo scan's trips (15 Dec 2026, the user's wish: "if the trips are recorded and people
// upload a folder of images after the trip has ended. we could use the meta data and offer them
// to tag stuff under a certain trip and organise them for you"). The photos about to be uploaded
// go on the map's own trips whose days cover them (ticked to start with), and runs of photos
// away from home on no trip are offered as new trips (not ticked: a trip is the person's to
// make). Pure: the page creates the trips and the upload takes each photo's trip.
import { COUNTRY_BY_CODE } from '@/utils/map/countries';
import { groupByTrip, suggestTrips, todayDay } from '@/utils/trips/photoTrips';
import { placeFor } from './photoScan';

const nameOf = (code) => COUNTRY_BY_CODE[code]?.name ?? code;

/** A new trip's name from its places and year: "Vietnam 2015", "Vietnam and Thailand 2020", "Vietnam, Laos and Cambodia 2016". */
export function suggestedTripTitle(places, from) {
  const names = places.map(nameOf);
  const where = names.length <= 1 ? (names[0] ?? 'A trip') : `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
  return `${where} ${String(from).slice(0, 4)}`;
}

/**
 * The scan's trips for `photos` (the photos to upload: uploadPlan's `send`, every chosen country's):
 * `{ existing: [{ key, trip, photos }], suggested: [{ key, title, from, to, places, photos }] }`.
 * `trips` are the map's own (a linked group trip never takes photos); only dated ones cover a
 * day. `home` the map's home, never a trip of its own.
 */
export function scanTripPlan(photos, trips, { splitUk = false, home = null, today = todayDay() } = {}) {
  const dated = (trips || []).filter((trip) => !trip.linked && trip.startDate);
  const placeOf = (photo) => placeFor(photo, splitUk);
  const { groups, none } = groupByTrip(photos, dated, { today, dayOf: (photo) => photo.day, placeOf });
  const suggested = suggestTrips(none, { home, dayOf: (photo) => photo.day, placeOf }).map((run) => ({
    key: `new:${run.from}`,
    title: suggestedTripTitle(run.places, run.from),
    from: run.from,
    to: run.to,
    places: run.places,
    photos: run.items,
  }));
  return { existing: groups.map((group) => ({ key: group.trip.id, trip: group.trip, photos: group.items })), suggested };
}

/** Which choices start ticked: every existing trip's, no new one. */
export const startingTripChoice = (tripPlan) => new Set(tripPlan.existing.map((choice) => choice.key));

/** Each chosen photo's trip id by its scan key, from the trips chosen (`createdIds`: a new trip's key -> its new id). */
export function tripOfPhotos(tripPlan, chosen, createdIds = new Map()) {
  const tripOf = new Map();
  for (const choice of tripPlan.existing) {
    if (chosen.has(choice.key)) for (const photo of choice.photos) tripOf.set(photo.key, choice.trip.id);
  }
  for (const choice of tripPlan.suggested) {
    const id = createdIds.get(choice.key);
    if (chosen.has(choice.key) && id) for (const photo of choice.photos) tripOf.set(photo.key, id);
  }
  return tripOf;
}
