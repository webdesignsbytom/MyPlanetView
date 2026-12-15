// The heavy traveller (15 Dec 2026, the user's wish): traveller@gmail.com, a First Class
// account (seed/users.js) whose default map holds a well-filled life of travel from
// data/heavyTraveller.js: 36 trips (three to Vietnam, four to France, two to Japan), about 50
// places, several hundred photos in every country she went to, passport stamps, One Shots,
// moments, a bucket list, saved slideshows, a guess game, postcards, pins, flights, strings,
// capitals and goals. So every album view and slideshow has something to show.
//
// The photos are made as uploads make them (seed/photos.js does it one at a time through
// createPhotoInDB): their files in the private bucket at an upload's keys, a MediaItem each,
// the Photo with its THUMB, DISPLAY and ORIGINAL (a paid map keeps originals), GPS landmark
// suggestions (most confirmed, so stamps) and gallery positions as uploading them in the order
// taken leaves them. Here in batches, as there are hundreds: the rows with createMany, the
// galleries' positions worked out the same way (each newer upload first, POSITION_STEP apart).
// Without STORAGE_PRIVATE_BUCKET the photos are skipped, and so is what holds them.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { prisma } from '../../src/prisma.js';
import { buildPhotoKey, PHOTO_PREFIX, putPrivateObject } from '../../src/services/s3/mediaService.js';
import { mediaKindFromContentType } from '../../src/domain/mediaGeneric.js';
import { matchLandmarks } from '../../src/utils/landmarkMatch.js';
import { countryAtPosition } from '../../src/utils/countryLookup.js';
import { airportByCode, flightDistanceKm } from '../../src/utils/flights.js';
import { autoStringPairs } from '../../src/utils/mapStrings.js';
import { POSITION_STEP } from '../../src/utils/photoOrder.js';
import { generateShareCode } from '../../src/utils/shareCodes.js';
import {
  HEAVY_BUCKET_LIST,
  HEAVY_CAPITALS,
  HEAVY_GOALS,
  HEAVY_GUESS_GAME,
  HEAVY_LOOSE_PHOTOS,
  HEAVY_MOMENTS,
  HEAVY_ONE_SHOTS,
  HEAVY_PINS,
  HEAVY_POSTCARDS,
  HEAVY_SHOWS,
  HEAVY_STATES,
  HEAVY_TICKS,
  HEAVY_TRAVELLER,
  HEAVY_TRIPS,
  HEAVY_VISITS,
} from './data/heavyTraveller.js';
import { day } from './travel.js';

const MEDIA_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../assets/media');
export const HEAVY_PICTURE_DIRS = { postcard: path.join(MEDIA_DIR, 'postcardPhotos'), landmark: path.join(MEDIA_DIR, 'landmarkPhotos') };

const DAY_MS = 24 * 60 * 60 * 1000;
const UPLOAD_AT_ONCE = 8;
const ROWS_AT_ONCE = 500;
const CONTENT_TYPE = 'image/webp';

/** A WebP file's width and height, from its header (VP8, VP8L or VP8X). -> `{ width, height }` or null */
export function webpSize(buffer) {
  if (buffer.length < 30 || buffer.toString('ascii', 0, 4) !== 'RIFF' || buffer.toString('ascii', 8, 12) !== 'WEBP') return null;
  const chunk = buffer.toString('ascii', 12, 16);
  if (chunk === 'VP8X') return { width: 1 + buffer.readUIntLE(24, 3), height: 1 + buffer.readUIntLE(27, 3) };
  if (chunk === 'VP8L') {
    const bits = buffer.readUInt32LE(21);
    return { width: 1 + (bits & 0x3fff), height: 1 + ((bits >> 14) & 0x3fff) };
  }
  if (chunk === 'VP8 ') return { width: buffer.readUInt16LE(26) & 0x3fff, height: buffer.readUInt16LE(28) & 0x3fff };
  return null;
}

// A landmark's pictures: its postcard photo for the display copy and the original (else its
// photo in the landmark list), and its landmark-list photo for the thumbnail. Read once each.
async function picturesFinder(dirs) {
  const landmarkFiles = await fs.readdir(dirs.landmark);
  const postcardFiles = new Set(await fs.readdir(dirs.postcard));
  const cache = new Map();
  const read = async (file) => {
    const body = await fs.readFile(file);
    const size = webpSize(body);
    if (!size) throw new Error(`Not a WebP picture: ${file}`);
    return { body, ...size };
  };
  return async (slug) => {
    if (!cache.has(slug)) {
      const listed = landmarkFiles
        .map((name) => name.match(new RegExp(`^${slug}-(\\d+)\\.webp$`)))
        .filter(Boolean)
        .sort((a, b) => Number(b[1]) - Number(a[1]))[0];
      const postcard = postcardFiles.has(`${slug}-1200.webp`) ? path.join(dirs.postcard, `${slug}-1200.webp`) : null;
      if (!listed && !postcard) throw new Error(`data/heavyTraveller.js: no picture for ${slug} in assets/media/`);
      const thumb = await read(listed ? path.join(dirs.landmark, listed[0]) : postcard);
      const display = postcard ? await read(postcard) : thumb;
      cache.set(slug, { thumb, display });
    }
    return cache.get(slug);
  };
}

// A small seeded random number, so every seed makes the same history
function seededRandom(seed) {
  let state = seed >>> 0;
  return () => {
    state = (state * 1664525 + 1013904223) >>> 0;
    return state / 2 ** 32;
  };
}

// The days from `from` to `to` (inclusive), as dates at midnight UTC
function daysBetween(from, to) {
  const out = [];
  for (let at = day(from).getTime(); at <= day(to ?? from).getTime(); at += DAY_MS) out.push(at);
  return out.length ? out : [day(from).getTime()];
}

/**
 * Every photo the history makes, in the order taken: `{ slug, look, trip, stop, landmark,
 * countryCode, placeName, takenAt, gps, unconfirmed, hidden, caption, uploadAt }`. `landmark`
 * is set for photos with a position (taken at it), `look` the picture of one with none.
 */
export function plannedPhotos({ trips = HEAVY_TRIPS, loose = HEAVY_LOOSE_PHOTOS } = {}) {
  const random = seededRandom(1988);
  const photos = [];
  for (const trip of trips) {
    if (trip.status === 'PLANNED') continue;
    const tripPhotos = [];
    for (const [stopIndex, stop] of trip.stops.entries()) {
      const per = stop.per ?? trip.per ?? 4;
      const days = daysBetween(stop.arriveOn, stop.leaveOn);
      const shoot = (landmark) => {
        for (let i = 0; i < per; i += 1) {
          tripPhotos.push({ landmark, slug: landmark, stopIndex, countryCode: stop.countryCode, day: days[i % days.length], unconfirmed: Boolean(stop.unconfirmed && landmark === stop.landmark), caption: i === 0 ? stop.placeName ?? null : null });
        }
      };
      if (stop.landmark && !stop.tick) shoot(stop.landmark);
      for (const sight of stop.sights ?? []) shoot(sight);
      const look = stop.look ?? stop.landmark ?? stop.sights?.[0];
      const looseCount = stop.loose ?? (stop.landmark || stop.sights ? 1 : 0);
      for (let i = 0; i < looseCount; i += 1) {
        tripPhotos.push({ look, slug: look, stopIndex, countryCode: stop.countryCode, day: days[(i + 1) % days.length], caption: i === 0 ? stop.placeName ?? null : null });
      }
    }
    // Hours through each day, in the order the stop's photos come
    const byDay = new Map();
    for (const photo of tripPhotos) byDay.set(photo.day, (byDay.get(photo.day) ?? 0) + 1);
    const seen = new Map();
    const taken = tripPhotos.map((photo) => {
      const n = seen.get(photo.day) ?? 0;
      seen.set(photo.day, n + 1);
      const minutes = 8 * 60 + Math.round(((n + random()) / byDay.get(photo.day)) * 11 * 60);
      return { ...photo, trip: trip.key, takenAt: new Date(photo.day + minutes * 60 * 1000) };
    });
    taken.sort((a, b) => a.takenAt - b.takenAt);
    if (trip.hidden) {
      const last = taken.findLast((p) => p.look);
      if (last) last.hidden = true;
    }
    // Uploaded the day after the trip ended, in the order taken (the active trip's as it goes)
    const uploaded = trip.status === 'ACTIVE' ? null : day(trip.endDate).getTime() + DAY_MS + 18 * 60 * 60 * 1000;
    taken.forEach((photo, i) => {
      photo.uploadAt = new Date((uploaded ?? photo.takenAt.getTime() + 60 * 60 * 1000) + i * 1000);
    });
    photos.push(...taken);
  }
  for (const set of loose) {
    const days = daysBetween(set.on, set.on);
    for (let i = 0; i < set.count; i += 1) {
      const takenAt = new Date(days[0] + Math.floor(i / 3) * DAY_MS + (10 * 60 + i * 47 + Math.round(random() * 30)) * 60 * 1000);
      const slug = set.landmark ?? set.look;
      photos.push({
        landmark: set.landmark ?? null,
        look: set.landmark ? null : set.look,
        slug,
        trip: null,
        countryCode: set.countryCode,
        takenAt,
        uploadAt: new Date(takenAt.getTime() + 2 * DAY_MS),
        caption: i === 0 ? (set.caption ?? set.placeName ?? null) : null,
      });
    }
  }
  return photos.sort((a, b) => a.takenAt - b.takenAt);
}

// A position near a landmark: within a quarter of its match radius (at most 400 m)
function nearLandmark(landmark, random) {
  const reach = Math.min(400, landmark.matchRadiusM / 4) * random();
  const angle = random() * 2 * Math.PI;
  const dLat = (reach * Math.cos(angle)) / 111320;
  const dLng = (reach * Math.sin(angle)) / (111320 * Math.max(0.05, Math.cos((landmark.latitude * Math.PI) / 180)));
  return { latitude: Number((landmark.latitude + dLat).toFixed(6)), longitude: Number((landmark.longitude + dLng).toFixed(6)) };
}

// Run `work` over `items`, `limit` at a time
async function inBatches(items, limit, work) {
  let next = 0;
  const runners = Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (next < items.length) {
      const index = next;
      next += 1;
      await work(items[index], index);
    }
  });
  await Promise.all(runners);
}

async function createManyInChunks(model, rows) {
  for (let i = 0; i < rows.length; i += ROWS_AT_ONCE) await model.createMany({ data: rows.slice(i, i + ROWS_AT_ONCE) });
}

// Gallery positions as uploads leave them: each newer upload first, POSITION_STEP apart
function galleryPositions(photos, galleryOf) {
  const galleries = new Map();
  for (const photo of photos) {
    const key = galleryOf(photo);
    if (key === undefined) continue;
    if (!galleries.has(key)) galleries.set(key, []);
    galleries.get(key).push(photo);
  }
  const positions = new Map();
  for (const members of galleries.values()) {
    members.sort((a, b) => b.uploadAt - a.uploadAt || (a.id < b.id ? 1 : -1));
    members.forEach((photo, rank) => positions.set(photo.id, rank * POSITION_STEP));
  }
  return positions;
}

/** The slugs of every landmark the history names, its photos' too. -> a Set */
export function heavyLandmarkSlugs(photos = plannedPhotos()) {
  return new Set(
    [
      ...HEAVY_TRIPS.flatMap((t) => t.stops.flatMap((s) => [s.landmark, ...(s.sights ?? [])])),
      ...HEAVY_TICKS.map((t) => t.landmark),
      ...HEAVY_BUCKET_LIST.map((b) => b.landmark),
      ...HEAVY_MOMENTS.map((m) => m.landmark),
      ...HEAVY_POSTCARDS.map((p) => p.landmark),
      ...HEAVY_GUESS_GAME.landmarks,
      ...photos.map((p) => p.landmark),
    ].filter(Boolean),
  );
}

/**
 * The heavy traveller's map: `email` owns it (its default map). `pictureDirs` is where the
 * pictures are (assets/media/ by default). -> counts of what was made, `photos: 0` when the
 * photos were skipped.
 */
export async function seedHeavyTraveller({ email = HEAVY_TRAVELLER.email, pictureDirs = HEAVY_PICTURE_DIRS } = {}) {
  const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
  const map = await prisma.travelMap.findFirstOrThrow({
    where: { ownerId: user.id, isDefault: true },
    select: { id: true, travellers: { select: { id: true }, orderBy: { position: 'asc' } } },
  });
  const mapId = map.id;
  const me = map.travellers[0].id;
  const random = seededRandom(312);

  // The map and its traveller
  const { name, lastName, birthDate, birthCountryCode, nationalityCode, homeCountryCode, favouriteCountryCode } = HEAVY_TRAVELLER.traveller;
  await prisma.travelMap.update({
    where: { id: mapId },
    data: { name: HEAVY_TRAVELLER.mapName, groupType: 'SOLO', splitUk: false, homeCountryCode: 'GB', linkAccess: 'ANYONE_WITH_LINK' },
  });
  await prisma.traveller.update({
    where: { id: me },
    data: { name, lastName, birthDate: day(birthDate), birthCountryCode, nationalityCode, homeCountryCode, favouriteCountryCode },
  });

  // Every landmark the history names, read once
  const photos = plannedPhotos();
  const slugs = heavyLandmarkSlugs(photos);
  const landmarkRows = await prisma.landmark.findMany({ select: { id: true, slug: true, name: true, latitude: true, longitude: true, matchRadiusM: true, countryCode: true } });
  const landmarks = new Map(landmarkRows.map((row) => [row.slug, row]));
  const missing = [...slugs].filter((slug) => !landmarks.has(slug));
  if (missing.length) throw new Error(`data/heavyTraveller.js names landmarks the seed has no row for: ${missing.join(', ')}`);
  const landmarkId = (slug) => (slug ? landmarks.get(slug).id : null);

  // Trips, with their stops and Maya on each
  const tripIds = {};
  for (const trip of HEAVY_TRIPS) {
    const made = await prisma.trip.create({
      data: {
        mapId,
        createdById: user.id,
        title: trip.title,
        description: trip.description ?? null,
        status: trip.status,
        startDate: day(trip.startDate),
        endDate: day(trip.endDate),
        linkAccess: trip.link ? 'ANYONE_WITH_LINK' : 'RESTRICTED',
        shareCode: generateShareCode(),
        travellers: { create: [{ travellerId: me }] },
        stops: {
          create: trip.stops.map((stop, position) => ({
            position,
            countryCode: stop.countryCode,
            landmarkId: landmarkId(stop.landmark),
            placeName: stop.placeName ?? null,
            arriveOn: day(stop.arriveOn),
            leaveOn: day(stop.leaveOn),
          })),
        },
      },
      select: { id: true },
    });
    tripIds[trip.key] = made.id;
  }

  // The places: each trip's (completed) and each photo's country from its first day, then the
  // ones written out (lived in, visited with no photo, wanted), which win
  const visits = new Map();
  const markVisit = (countryCode, on, source) => {
    if (!countryCode) return;
    const at = day(on);
    const known = visits.get(countryCode);
    if (!known) visits.set(countryCode, { countryCode, status: 'VISITED', source, firstVisitedOn: at, notes: null });
    else if (at < known.firstVisitedOn) known.firstVisitedOn = at;
  };
  for (const trip of HEAVY_TRIPS.filter((t) => t.status === 'COMPLETED')) {
    for (const stop of trip.stops) markVisit(stop.countryCode, stop.arriveOn ?? trip.startDate, 'TRIP');
  }
  for (const photo of photos) markVisit(photo.countryCode, photo.takenAt.toISOString().slice(0, 10), 'PHOTO');
  for (const visit of HEAVY_VISITS) {
    visits.set(visit.countryCode, {
      countryCode: visit.countryCode,
      status: visit.status,
      source: 'MANUAL',
      firstVisitedOn: day(visit.firstVisitedOn),
      notes: visit.notes ?? null,
    });
  }
  // Marked when first visited (the strings' order), the wishes as the seed runs
  await prisma.countryVisit.createMany({
    data: [...visits.values()].map((v) => ({ mapId, ...v, createdAt: v.firstVisitedOn ?? new Date() })),
  });

  // Flights
  const flights = HEAVY_TRIPS.flatMap((trip) =>
    (trip.flights ?? []).map(([from, to, on, carrier, flightNumber], i) => ({
      mapId,
      tripId: tripIds[trip.key],
      fromAirport: from,
      toAirport: to,
      flownOn: day(on),
      carrier,
      flightNumber: flightNumber.replace(/^[A-Z0-9]{2}/, ''),
      distanceKm: flightDistanceKm(airportByCode(from), airportByCode(to)),
      source: i % 3 === 0 ? 'BOARDING_PASS' : 'MANUAL',
      createdById: user.id,
    })),
  );
  await prisma.flight.createMany({ data: flights });

  // Landmarks ticked "been here": the trips' ticked stops and the rest
  const ticks = [
    ...HEAVY_TRIPS.flatMap((trip) => trip.stops.filter((s) => s.tick).map((s) => ({ landmark: s.landmark, on: s.arriveOn }))),
    ...HEAVY_TICKS,
  ];
  await prisma.landmarkVisit.createMany({
    data: ticks.map((t) => ({ mapId, landmarkId: landmarkId(t.landmark), createdById: user.id, createdAt: new Date(`${t.on}T12:00:00.000Z`) })),
    skipDuplicates: true,
  });

  // Capitals, US states and the like, strings, goals
  const capitals = JSON.parse(await fs.readFile(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../src/data/capitals.json'), 'utf8'));
  const capitalKeys = HEAVY_CAPITALS.map((name) => {
    const capital = capitals.find((c) => c.name === name);
    if (!capital) throw new Error(`data/heavyTraveller.js: no capital called ${name}`);
    return capital.key;
  });
  await prisma.capitalVisit.createMany({ data: capitalKeys.map((capitalKey) => ({ mapId, capitalKey, createdById: user.id })) });
  await prisma.subdivisionVisit.createMany({
    data: Object.entries(HEAVY_STATES).flatMap(([countryCode, codes]) => codes.map((subdivisionCode) => ({ mapId, subdivisionCode, countryCode, status: 'VISITED' }))),
  });
  const tripsForStrings = HEAVY_TRIPS.map((t) => ({ status: t.status, startDate: day(t.startDate), countryCodes: t.stops.map((s) => s.countryCode) }));
  const visitRows = [...visits.values()].map((v) => ({ ...v, createdAt: v.firstVisitedOn ?? new Date() }));
  const strings = ['VISITED', 'PLANNED'].flatMap((kind) =>
    autoStringPairs({ trips: tripsForStrings, visits: visitRows, splitUk: false, kind }).map(([fromCode, toCode]) => ({ mapId, kind, fromCode, toCode, createdById: user.id })),
  );
  await prisma.mapString.createMany({ data: strings, skipDuplicates: true });
  await prisma.goal.createMany({
    data: HEAVY_GOALS.map((g) => ({
      mapId,
      kind: g.kind,
      title: g.title ?? null,
      target: g.target ?? null,
      countryCodes: g.countryCodes ?? [],
      region: g.region ?? null,
      deadline: day(g.deadline),
      createdById: user.id,
    })),
  });

  // The photos
  let made = [];
  if (process.env.STORAGE_PRIVATE_BUCKET) {
    made = await seedPhotos({ mapId, userId: user.id, photos, landmarks, tripIds, pictureDirs, random });
  } else {
    console.log('⏭️  The heavy traveller’s photos skipped: STORAGE_PRIVATE_BUCKET isn’t set, so there is nowhere to put them');
  }

  // Picks from the photos made: `landmark` (taken at it) or `look` (no position, that picture),
  // on a trip or anywhere, the first `count` in the order taken
  const pick = ({ landmark, look, trip, count = 1 } = {}) =>
    made
      .filter((p) => !p.hidden)
      .filter((p) => (landmark ? p.landmark === landmark : true) && (look ? p.look === look : true))
      .filter((p) => (trip ? p.trip === trip : true))
      .slice(0, count)
      .map((p) => p.id);

  // Trip covers: the cover landmark's first photo, else the trip's first
  let covers = 0;
  for (const trip of HEAVY_TRIPS) {
    const own = made.filter((p) => p.trip === trip.key && !p.hidden);
    const cover = (trip.cover && own.find((p) => p.landmark === trip.cover)) || own.find((p) => p.landmark) || own[0];
    if (!cover) continue;
    await prisma.trip.update({ where: { id: tripIds[trip.key] }, data: { coverPhotoId: cover.id } });
    covers += 1;
  }

  // Life's One Shots, with Maya and their photos
  for (const shot of HEAVY_ONE_SHOTS) {
    const photoIds = shot.photos ? pick({ ...shot.photos, trip: shot.trip }) : [];
    await prisma.oneShot.create({
      data: {
        mapId,
        itemKey: shot.itemKey,
        seenOn: day(shot.seenOn),
        datePrecision: shot.seenOn ? (shot.datePrecision ?? 'DAY') : null,
        countryCode: shot.countryCode,
        notes: shot.notes ?? null,
        source: 'MANUAL',
        createdById: user.id,
        travellers: { create: [{ travellerId: me }] },
        photos: { create: photoIds.map((photoId, position) => ({ photoId, position })) },
      },
    });
  }

  // The timeline
  const momentData = (m) => ({
    mapId,
    createdById: user.id,
    kind: m.kind,
    title: m.title,
    text: m.text ?? null,
    happenedOn: day(m.happenedOn),
    datePrecision: m.happenedOn ? (m.datePrecision ?? 'DAY') : null,
    countryCode: m.countryCode,
    landmarkId: landmarkId(m.landmark),
    placeName: m.placeName ?? null,
    latitude: m.spot?.latitude ?? null,
    longitude: m.spot?.longitude ?? null,
    spotShared: m.spot?.shared ?? false,
    tripId: m.trip ? tripIds[m.trip] : null,
    hidden: m.hidden ?? false,
    travellers: { create: [{ travellerId: me }] },
    peopleMet: m.peopleMet ?? [],
    photos: { create: (m.photos ? pick(m.photos) : []).map((photoId, position) => ({ photoId, position })) },
  });
  for (const m of HEAVY_MOMENTS) await prisma.moment.create({ data: momentData(m) });

  // The bucket list, the ticked ones ticked off as moments of their own
  for (const [position, item] of HEAVY_BUCKET_LIST.entries()) {
    const bucket = await prisma.bucketItem.create({
      data: { mapId, title: item.title, notes: item.notes ?? null, countryCode: item.countryCode ?? null, landmarkId: landmarkId(item.landmark), position, createdById: user.id },
      select: { id: true },
    });
    if (!item.tick) continue;
    await prisma.moment.create({
      data: {
        ...momentData({ ...item.tick, kind: 'BUCKET_LIST', title: item.title, countryCode: item.countryCode, landmark: item.landmark }),
        bucketItemId: bucket.id,
      },
    });
  }

  // Pins on the country maps, their visits holding photos of that trip with no position
  for (const pin of HEAVY_PINS) {
    await prisma.mapPin.create({
      data: {
        mapId,
        countryCode: pin.countryCode,
        name: pin.name,
        notes: pin.notes ?? null,
        latitude: pin.latitude,
        longitude: pin.longitude,
        hidden: pin.hidden,
        createdById: user.id,
        visits: {
          create: pin.visits.map((visit) => ({
            visitedOn: day(visit.visitedOn),
            datePrecision: 'DAY',
            notes: visit.notes ?? null,
            photos: {
              create: (visit.photos
                ? made.filter((p) => p.trip === visit.photos.trip && p.look && p.countryCode === pin.countryCode && !p.hidden).slice(0, visit.photos.count).map((p) => p.id)
                : []
              ).map((photoId, position) => ({ photoId, position })),
            },
          })),
        },
      },
    });
  }

  // Saved slideshows and the guess game (only with photos to show)
  let shows = 0;
  let games = 0;
  if (made.length) {
    const visible = made.filter((p) => !p.hidden);
    for (const show of HEAVY_SHOWS) {
      const { country, trip, landmark, every } = show.from;
      let chosen = visible.filter((p) => (country ? p.countryCode === country : true) && (trip ? p.trip === trip : true) && (landmark ? p.landmark === landmark : true));
      if (every) chosen = chosen.filter((_, i) => i % every === 0);
      if (show.order === 'chosen') chosen = [...chosen].reverse();
      chosen = chosen.slice(0, show.max ?? 500);
      await prisma.photoShow.create({ data: { mapId, code: generateShareCode(), title: show.title, photoIds: chosen.map((p) => p.id), seconds: show.seconds, createdById: user.id } });
      shows += 1;
    }
    const gamePhotos = HEAVY_GUESS_GAME.landmarks.map((slug) => visible.find((p) => p.landmark === slug)?.id).filter(Boolean);
    if (gamePhotos.length >= 3) {
      await prisma.guessGame.create({ data: { mapId, code: generateShareCode(), title: HEAVY_GUESS_GAME.title, photoIds: gamePhotos, createdById: user.id } });
      games = 1;
    }
  }

  // Postcards she sent (hers, not the map's)
  await prisma.postcard.createMany({
    data: HEAVY_POSTCARDS.map((card) => ({
      code: generateShareCode(),
      senderId: user.id,
      kind: card.kind,
      countryCode: card.countryCode,
      landmarkId: landmarkId(card.landmark),
      style: card.style,
      message: card.message,
      toName: card.toName,
      fromName: card.fromName,
      createdAt: new Date(`${card.sentOn}T18:00:00.000Z`),
    })),
  });

  const counts = {
    trips: HEAVY_TRIPS.length,
    places: visits.size,
    photos: made.length,
    flights: flights.length,
    oneShots: HEAVY_ONE_SHOTS.length,
    moments: HEAVY_MOMENTS.length,
    bucketItems: HEAVY_BUCKET_LIST.length,
    shows,
    games,
    covers,
  };
  console.log(
    `✅ Seeded the heavy traveller on ${email}'s map: ${counts.trips} trips, ${counts.places} places, ${counts.photos} photos, ${counts.flights} flights, ${counts.oneShots} One Shots, ${counts.moments} moments, ${counts.shows} slideshows`,
  );
  return counts;
}

// The photos' files and rows. -> the photos made, each with its `id`, in the order taken
async function seedPhotos({ mapId, userId, photos, landmarks, tripIds, pictureDirs, random }) {
  const pictures = await picturesFinder(pictureDirs);
  const candidates = [...landmarks.values()];
  const now = Date.now();
  const made = photos.map((photo) => {
    const landmark = photo.landmark ? landmarks.get(photo.landmark) : null;
    const position = landmark ? nearLandmark(landmark, random) : null;
    // As an upload: the GPS position decides, the chosen country when there's none (at sea)
    const countryCode = (position ? countryAtPosition(position.latitude, position.longitude) : null) ?? photo.countryCode ?? null;
    return { ...photo, id: crypto.randomUUID(), position, countryCode, uploadAt: new Date(Math.min(photo.uploadAt.getTime(), now)) };
  });

  // The files first, then the rows: a row never points at a file that isn't there
  const media = [];
  const variants = [];
  await inBatches(made, UPLOAD_AT_ONCE, async (photo) => {
    const { thumb, display } = await pictures(photo.slug);
    const files = { THUMB: thumb, DISPLAY: display, ORIGINAL: display };
    for (const [size, file] of Object.entries(files)) {
      const key = buildPhotoKey({ mapId, photoId: photo.id, size, contentType: CONTENT_TYPE });
      await putPrivateObject({ key, body: file.body, contentType: CONTENT_TYPE });
      const mediaId = crypto.randomUUID();
      media.push({ id: mediaId, key, resource: 'photo', kind: mediaKindFromContentType(CONTENT_TYPE), visibility: 'PRIVATE', contentType: CONTENT_TYPE, bytes: file.body.length, ownerId: userId, createdAt: photo.uploadAt });
      variants.push({ photoId: photo.id, size, mediaId, width: file.width, height: file.height });
    }
    photo.width = display.width;
    photo.height = display.height;
  });

  const countryPositions = galleryPositions(made, (p) => p.countryCode ?? '');
  const tripPositions = galleryPositions(made, (p) => (p.trip ? p.trip : undefined));
  await createManyInChunks(prisma.mediaItem, media);
  await createManyInChunks(
    prisma.photo,
    made.map((photo) => ({
      id: photo.id,
      mapId,
      uploaderId: userId,
      tripId: photo.trip ? tripIds[photo.trip] : null,
      countryCode: photo.countryCode,
      caption: photo.caption ?? null,
      takenAt: photo.takenAt,
      shotAt: photo.takenAt,
      latitude: photo.position?.latitude ?? null,
      longitude: photo.position?.longitude ?? null,
      width: photo.width,
      height: photo.height,
      hidden: photo.hidden ?? false,
      countryPosition: countryPositions.get(photo.id),
      tripPosition: tripPositions.get(photo.id) ?? 0,
      createdAt: photo.uploadAt,
    })),
  );
  await createManyInChunks(prisma.photoVariant, variants);

  // GPS suggestions, the photo's own landmark confirmed (a passport stamp), but for the ones
  // left to confirm: a landmark marked so, and one photo in seven
  const matches = [];
  made.forEach((photo, i) => {
    if (!photo.position) return;
    const found = matchLandmarks(photo.position, candidates);
    const own = found.find((m) => m.landmarkId === landmarks.get(photo.landmark).id) ?? found[0];
    const confirm = own && !photo.unconfirmed && i % 7 !== 3;
    for (const m of found) {
      const confirmed = confirm && m === own;
      matches.push({ photoId: photo.id, landmarkId: m.landmarkId, mapId, source: 'GPS', distanceM: m.distanceM, confirmed, confirmedAt: confirmed ? photo.uploadAt : null, createdAt: photo.uploadAt });
    }
  });
  await createManyInChunks(prisma.photoLandmark, matches);

  console.log(`✅ The heavy traveller's ${made.length} photos (THUMB, DISPLAY, ORIGINAL; files in the private bucket under ${PHOTO_PREFIX}${mapId}/)`);
  return made;
}
