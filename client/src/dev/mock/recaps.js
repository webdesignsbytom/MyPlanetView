// Mock mode only: "Your year in travel" (docs/API.md "Year in travel"), as the server's
// utils/recaps.js and controllers/recaps.js, counted over the store: one calendar year (UTC)
// of a map, or any range up to a year (the year since a birthday; 8 Dec 2026), counting what
// the caller may see (hidden photos and moments for editors only).
import { COUNTRIES } from '@/utils/map/countries';
import { isSpecialPlace } from '@/utils/map/specialPlaces';
import { isRegion } from '@/utils/map/regionPlaces';
import { countedCountryCodes } from '@/utils/map/ukNations';
import { getDb } from './store';
import { atLeast, canSeePhoto, landmarkById, photoListItem, photoUrls } from './views';
import { parseDateOnly } from './days';
import { tripLegsKm } from './tripDistance';
import { DAY_MS } from '@/utils/functions/time';
import { toDateOnly } from '@/utils/functions/dates';

const continentByCode = new Map(COUNTRIES.map((c) => [c.code, c.continent]));
const COUNTED = ['VISITED', 'LIVED'];
const HIGHLIGHTS = 6;
const STAMPS_LISTED = 12;
// The server's RECAP_MOMENTS_LISTED (utils/recaps.js momentListOf)
const MOMENTS_LISTED = 8;
const RANGE_MAX_DAYS = 366;

/** A year from the address: 1900 to next year, else null. */
export function parseRecapYear(value, now = new Date()) {
  const year = /^\d{4}$/.test(String(value ?? '')) ? Number(value) : NaN;
  return Number.isInteger(year) && year >= 1900 && year <= now.getUTCFullYear() + 1 ? year : null;
}

/** Two days from the address (`to` not included), up to a year apart, as the server's parseRecapRange. -> `{ from, to }` or null */
export function parseRecapRange({ from, to } = {}, now = new Date()) {
  const start = typeof from === 'string' && from ? parseDateOnly(from).value : null;
  const end = typeof to === 'string' && to ? parseDateOnly(to).value : null;
  if (!start || !end || end <= start) return null;
  if ((end - start) / DAY_MS > RANGE_MAX_DAYS) return null;
  if (start.getUTCFullYear() < 1900 || end > Date.UTC(now.getUTCFullYear() + 2, 0, 1)) return null;
  return { from: start, to: end };
}

const yearOf = (date) => (date ? new Date(date).getUTCFullYear() : null);
const yearRange = (year) => ({ from: new Date(Date.UTC(year, 0, 1)), to: new Date(Date.UTC(year + 1, 0, 1)) });
const inRange = (date, { from, to }) => Boolean(date) && new Date(date) >= from && new Date(date) < to;

// The trips the range counts: done or under way, touching it; their stops in it
function tripsInRange(trips, stops, range) {
  return trips
    .filter((trip) => trip.status === 'COMPLETED' || trip.status === 'ACTIVE')
    .map((trip) => ({ trip, stops: stops.filter((stop) => stop.tripId === trip.id) }))
    .filter(({ trip, stops: own }) => {
      const start = trip.startDate ? new Date(trip.startDate) : null;
      const end = trip.endDate ? new Date(trip.endDate) : start;
      if (!start && !end) return own.some((stop) => inRange(stop.arriveOn, range));
      return (start ?? end) < range.to && (end ?? start) >= range.from;
    })
    .map(({ trip, stops: own }) => ({ trip, codes: own.filter((stop) => !stop.arriveOn || inRange(stop.arriveOn, range)).map((s) => s.countryCode) }));
}

/** The recap reply for `map` and `year`, as the caller (`role`) may see it (with `years`). */
export function yearRecap(map, role, year) {
  return recapOf(map, role, yearRange(year), year);
}

/** The recap reply for `map` between two days (`range`, `to` not included; `year` null), as the caller may see it. */
export function rangeRecap(map, role, range) {
  return recapOf(map, role, range, null);
}

function recapOf(map, role, range, year) {
  const db = getDb();
  const editor = atLeast(role, 'EDITOR');
  const photos = db.photos.filter((p) => p.mapId === map.id && canSeePhoto(p, role));
  const yearPhotos = photos.filter((p) => inRange(p.shotAt ?? p.takenAt ?? p.createdAt, range));
  const visits = db.visits.filter((v) => v.mapId === map.id && v.firstVisitedOn && COUNTED.includes(v.status));
  const ownTrips = db.trips.filter((t) => t.mapId === map.id);
  const trips = tripsInRange(ownTrips, db.stops, range);
  const moments = db.moments.filter((m) => m.mapId === map.id && (editor || !m.hidden));
  const yearMoments = moments.filter((m) => inRange(m.happenedOn, range));

  const firstVisits = visits.filter((v) => inRange(v.firstVisitedOn, range)).map((v) => v.countryCode);
  // The flight log's and Life's One Shots' share of the range, as the server's flightsOf (22 Dec 2026)
  const yearFlights = (db.flights ?? []).filter((f) => f.mapId === map.id && inRange(f.flownOn, range));
  const oneShots = (db.oneShots ?? []).filter((shot) => shot.mapId === map.id && inRange(shot.seenOn, range)).length;
  const places = [
    ...new Set([
      ...yearPhotos.map((p) => p.countryCode).filter(Boolean),
      ...trips.flatMap((t) => t.codes),
      ...yearMoments.map((m) => m.countryCode).filter(Boolean),
      ...firstVisits,
    ]),
  ].sort();
  const countries = countedCountryCodes(places.filter((code) => !isSpecialPlace(code)), map.splitUk);
  const continents = new Set(places.filter((code) => !isRegion(code)).map((code) => continentByCode.get(code)).filter(Boolean));

  // The day each place was first reached in the range, as the server's buildRecap `firstReached`
  const firstOn = new Map();
  const reached = (code, date) => {
    if (!code || !date) return;
    const day = new Date(date);
    if (Number.isNaN(day.getTime()) || day >= range.to) return;
    const on = day < range.from ? range.from : day;
    if (!firstOn.has(code) || on < firstOn.get(code)) firstOn.set(code, on);
  };
  for (const photo of yearPhotos) reached(photo.countryCode, photo.shotAt ?? photo.takenAt ?? photo.createdAt);
  for (const { trip } of trips) {
    for (const stop of db.stops.filter((s) => s.tripId === trip.id)) {
      if (!stop.arriveOn || inRange(stop.arriveOn, range)) reached(stop.countryCode, stop.arriveOn ?? trip.startDate ?? range.from);
    }
  }
  for (const moment of yearMoments) reached(moment.countryCode, moment.happenedOn);
  for (const visit of visits) if (inRange(visit.firstVisitedOn, range)) reached(visit.countryCode, visit.firstVisitedOn);

  const stills = yearPhotos.filter((p) => (p.kind || 'PHOTO') === 'PHOTO');
  const byCountry = new Map();
  for (const photo of stills) if (photo.countryCode) byCountry.set(photo.countryCode, (byCountry.get(photo.countryCode) ?? 0) + 1);
  const top = [...byCountry].map(([countryCode, n]) => ({ countryCode, photos: n })).sort((a, b) => b.photos - a.photos || a.countryCode.localeCompare(b.countryCode));
  const shotAt = (p) => new Date(p.shotAt ?? p.takenAt ?? p.createdAt).getTime();
  const highlights = top.slice(0, HIGHLIGHTS).map(({ countryCode }) => {
    const first = stills.filter((p) => p.countryCode === countryCode).sort((a, b) => shotAt(a) - shotAt(b) || a.id.localeCompare(b.id))[0];
    return { ...photoListItem(first, role), displayUrl: photoUrls(first).display };
  });

  const stamped = new Map();
  const yearIds = new Set(yearPhotos.map((p) => p.id));
  for (const pl of db.photoLandmarks) {
    if (!pl.confirmed || !yearIds.has(pl.photoId) || stamped.has(pl.landmarkId)) continue;
    const landmark = landmarkById(pl.landmarkId);
    if (landmark) stamped.set(pl.landmarkId, { id: landmark.id, name: landmark.name, countryCode: landmark.countryCode });
  }
  const stampList = [...stamped.values()].sort((a, b) => a.name.localeCompare(b.name));

  const years = new Set([
    ...photos.map((p) => yearOf(p.shotAt ?? p.takenAt ?? p.createdAt)),
    ...visits.map((v) => yearOf(v.firstVisitedOn)),
    ...ownTrips.filter((t) => t.status !== 'PLANNED').flatMap((t) => [yearOf(t.startDate), yearOf(t.endDate)]),
    ...moments.map((m) => yearOf(m.happenedOn)),
  ]);

  return {
    year,
    from: toDateOnly(range.from),
    to: toDateOnly(range.to),
    places,
    countries: countries.length,
    newCountries: countedCountryCodes(firstVisits.filter((code) => !isSpecialPlace(code)), map.splitUk).sort(),
    specialPlaces: places.filter(isSpecialPlace).length,
    continents: continents.size,
    photos: stills.length,
    videos: yearPhotos.length - stills.length,
    topCountries: top.slice(0, 3),
    moments: yearMoments.length,
    trips: trips.map(({ trip, codes }) => ({ id: trip.id, title: trip.title, status: trip.status, startDate: trip.startDate ?? null, endDate: trip.endDate ?? null, countryCodes: [...new Set(codes)] })),
    firstReached: places.filter((code) => firstOn.has(code)).map((code) => ({ countryCode: code, on: toDateOnly(firstOn.get(code)) })),
    // The year's reply alone lists every year the map has anything in
    ...(year ? { years: [...years].filter(Boolean).sort((a, b) => b - a) } : {}),
    stamps: { count: stampList.length, landmarks: stampList.slice(0, STAMPS_LISTED) },
    flights: {
      count: yearFlights.length,
      distanceKm: yearFlights.reduce((sum, f) => sum + (f.distanceKm || 0), 0),
      airports: new Set(yearFlights.flatMap((f) => [f.from, f.to])).size,
      airlines: new Set(yearFlights.map((f) => f.carrier).filter(Boolean)).size,
    },
    oneShots,
    // The km between the range's trips' stops the flight log doesn't hold, as the server's
    tripDistanceKm: tripLegsKm({
      trips: trips.map(({ trip }) => ({ ...trip, stops: db.stops.filter((stop) => stop.tripId === trip.id) })),
      flights: yearFlights.map((f) => ({ tripId: f.tripId, flownOn: f.flownOn, fromAirport: f.from, toAirport: f.to })),
      range,
      landmarkPositions: new Map(
        db.stops
          .filter((stop) => stop.landmarkId && trips.some(({ trip }) => trip.id === stop.tripId))
          .map((stop) => [stop.landmarkId, landmarkById(stop.landmarkId)])
          .filter(([, landmark]) => landmark),
      ),
    }),
    // The moments listed, by date then title, as the server's momentListOf (22 Dec 2026)
    momentList: [...yearMoments]
      .sort((a, b) => String(a.happenedOn ?? '').localeCompare(String(b.happenedOn ?? '')) || String(a.title).localeCompare(String(b.title)))
      .slice(0, MOMENTS_LISTED)
      .map((m) => ({
        id: m.id,
        kind: m.kind,
        title: m.title,
        happenedOn: m.happenedOn ? String(m.happenedOn).slice(0, 10) : null,
        datePrecision: m.datePrecision ?? null,
        countryCode: m.countryCode,
      })),
    highlights,
  };
}
