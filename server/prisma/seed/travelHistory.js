// A map's history of travel, made into rows (and photo files) as the site would have them:
// trips with their stops and people, places, flights, landmarks ticked, capitals, states,
// strings, goals, photos (files in the private bucket at an upload's keys, a MediaItem each,
// THUMB, DISPLAY and ORIGINAL, GPS landmark suggestions, gallery positions as uploads leave
// them), trip covers, Life's One Shots, moments, a bucket list, pins, saved slideshows, a guess
// game and postcards. Taken out of seed/heavyTraveller.js (20 Dec 2026), so the heavy traveller
// (Maya) and the showcase account (Hannah, seed/showcase.js) are made by the same code.
//
// A history (seed/data/heavyTraveller.js describes the shape, and data/showcase.js adds to it):
// `{ trips, loosePhotos, visits, ticks, capitals, oneShots, moments, bucketList, shows,
//    guessGame, postcards, pins, states, goals, strings?, photoTags? }`. What the showcase adds:
// - a stop's `shots`: photos chosen one by one, each a picture (a landmark's slug, or
//   `people/<name>`, a photo from the showcase's own folder) and where it was taken: a string
//   'slug' (at that landmark), 'people/x' (no position), 'people/x@slug' or 'slug@' (no
//   position), or `{ picture, at, caption, tags }`; a stop with shots has only those, unless
//   it gives `per` or `loose` too;
// - `who` on a trip, moment or One Shot: the travellers (keys of `travellerIds`), else all;
// - `strings: { visited: [[a, b]], planned: [[a, b]] }`: the strings written out, else made
//   from the trips and places (autoStringPairs);
// - `photoTags: [[picturePrefix, ['tag']]]`: tags for every photo whose picture starts so;
// - a trip's `companions` (the people who came along who aren't on the map), and a postcard's
//   `frontFont`, `messageFont` and `frontLines` (each the site's default when left out).
// On a map with `splitUk`, a UK photo's place is its nation (from its position, else its stop's).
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
import { POSTCARD_DEFAULT_FRONT_FONT, POSTCARD_DEFAULT_MESSAGE_FONT } from '../../src/utils/postcards.js';
import { generateShareCode } from '../../src/utils/shareCodes.js';
import { isUkNation, ukNationAt, UK } from '../../src/utils/ukNations.js';
import { day } from './travel.js';
import { DAY_MS, HOUR_MS, MINUTE_MS } from '../../src/utils/time.js';
import { toDateOnly } from '../../src/utils/dates.js';

const MEDIA_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../assets/media');
/** The repo's pictures: the postcards' photos and the landmark list's. */
export const MEDIA_PICTURE_DIRS = { postcard: path.join(MEDIA_DIR, 'postcardPhotos'), landmark: path.join(MEDIA_DIR, 'landmarkPhotos') };

const UPLOAD_AT_ONCE = 8;
const ROWS_AT_ONCE = 500;
const CONTENT_TYPE = 'image/webp';
const PEOPLE = 'people/';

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

/** Whether a picture is one of the showcase's own photos of people (`people/<name>`). */
export const isPeoplePicture = (picture) => typeof picture === 'string' && picture.startsWith(PEOPLE);

// An upload's thumbnail: its longest side 400 pixels (the browser's THUMB_EDGE in
// client/src/utils/photos/makePhotoCopies.js), never enlarged, WebP at the browser's quality
const THUMB_EDGE = 400;
const THUMB_QUALITY = 75;

/**
 * A picture's thumbnail, made from the picture itself as an upload's is: the same picture and
 * shape, only smaller. -> `{ body, width, height }`. Sharp loads on the first one (a dev tool:
 * only the seeds make thumbnails on the server).
 */
export async function thumbnailOf(picture) {
  const { default: sharp } = await import('sharp');
  const { data, info } = await sharp(picture.body)
    .resize({ width: THUMB_EDGE, height: THUMB_EDGE, fit: 'inside', withoutEnlargement: true })
    .webp({ quality: THUMB_QUALITY })
    .toBuffer({ resolveWithObject: true });
  return { body: data, width: info.width, height: info.height };
}

// A picture's files: a landmark's postcard photo for the display copy and the original (else
// its photo in the landmark list), and that same picture made small for the thumbnail
// (thumbnailOf); a photo of people, its own two (`dirs.people`: <name>-thumb.webp and
// <name>-display.webp, made by images/src/tools/showcase-photos.mjs). Read once each.
// A landmark with its own place picture (`dirs.places`, the showcase's: <slug>-thumb.webp and
// <slug>-display.webp, made by the same tool; 26 Dec 2026) has that in place of its Commons one.
// The thumbnail was the landmark list's photo until 21 Dec 2026 (the user's report: photos
// "keep seeming to try to resize after loading … blurry or cropped or load a smaller version
// over the top"): a different crop and shape from the postcard photo, so the viewers showed
// one picture round the other.
export async function picturesFinder(dirs) {
  const landmarkFiles = await fs.readdir(dirs.landmark);
  const postcardFiles = new Set(await fs.readdir(dirs.postcard));
  const placeFiles = new Set(dirs.places ? await fs.readdir(dirs.places).catch(() => []) : []);
  const cache = new Map();
  const read = async (file) => {
    const body = await fs.readFile(file);
    const size = webpSize(body);
    if (!size) throw new Error(`Not a WebP picture: ${file}`);
    return { body, ...size };
  };
  const people = async (name) => {
    if (!dirs.people) throw new Error(`A photo of people (${name}) and no folder of them: give the showcase's photos folder`);
    return { thumb: await read(path.join(dirs.people, `${name}-thumb.webp`)), display: await read(path.join(dirs.people, `${name}-display.webp`)) };
  };
  return async (slug) => {
    if (!cache.has(slug)) {
      if (isPeoplePicture(slug)) {
        cache.set(slug, await people(slug.slice(PEOPLE.length)));
        return cache.get(slug);
      }
      if (placeFiles.has(`${slug}-display.webp`) && placeFiles.has(`${slug}-thumb.webp`)) {
        cache.set(slug, { thumb: await read(path.join(dirs.places, `${slug}-thumb.webp`)), display: await read(path.join(dirs.places, `${slug}-display.webp`)) });
        return cache.get(slug);
      }
      const listed = landmarkFiles
        .map((name) => name.match(new RegExp(`^${slug}-(\\d+)\\.webp$`)))
        .filter(Boolean)
        .sort((a, b) => Number(b[1]) - Number(a[1]))[0];
      const postcard = postcardFiles.has(`${slug}-1200.webp`) ? path.join(dirs.postcard, `${slug}-1200.webp`) : null;
      if (!listed && !postcard) throw new Error(`No picture for ${slug} in assets/media/`);
      const display = await read(postcard ?? path.join(dirs.landmark, listed[0]));
      cache.set(slug, { thumb: await thumbnailOf(display), display });
    }
    return cache.get(slug);
  };
}

// A small seeded random number, so every seed makes the same history
export function seededRandom(seed) {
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
 * A chosen photo, from a stop's `shots`: -> `{ picture, at, caption, tags }` (`at` the landmark
 * it was taken at, or null for none).
 */
export function readShot(shot) {
  if (typeof shot !== 'string') {
    const at = shot.at === undefined ? (isPeoplePicture(shot.picture) ? null : shot.picture) : shot.at;
    return { picture: shot.picture, at: at || null, caption: shot.caption ?? null, tags: shot.tags ?? null };
  }
  const [picture, at] = shot.split('@');
  if (at !== undefined) return { picture, at: at || null, caption: null, tags: null };
  return { picture, at: isPeoplePicture(picture) ? null : picture, caption: null, tags: null };
}

/**
 * Every photo a history makes, in the order taken: `{ slug, look, trip, stop, landmark,
 * countryCode, placeName, takenAt, gps, unconfirmed, hidden, caption, tags, uploadAt }`.
 * `landmark` is set for photos with a position (taken at it), `look` the picture of one with
 * none; `slug` is the picture either way. `seed` keeps every run the same.
 */
export function plannedHistoryPhotos({ trips, loose = [], seed = 1988 }) {
  const random = seededRandom(seed);
  const photos = [];
  for (const trip of trips) {
    if (trip.status === 'PLANNED') continue;
    const tripPhotos = [];
    for (const [stopIndex, stop] of trip.stops.entries()) {
      // A stop with photos chosen one by one has only those, unless it asks for more
      const per = stop.per ?? (stop.shots ? 0 : (trip.per ?? 4));
      const days = daysBetween(stop.arriveOn, stop.leaveOn);
      const shoot = (landmark) => {
        for (let i = 0; i < per; i += 1) {
          tripPhotos.push({ landmark, slug: landmark, stopIndex, countryCode: stop.countryCode, day: days[i % days.length], unconfirmed: Boolean(stop.unconfirmed && landmark === stop.landmark), caption: i === 0 ? stop.placeName ?? null : null });
        }
      };
      if (stop.landmark && !stop.tick) shoot(stop.landmark);
      for (const sight of stop.sights ?? []) shoot(sight);
      const look = stop.look ?? stop.landmark ?? stop.sights?.[0];
      const looseCount = stop.loose ?? (!stop.shots && (stop.landmark || stop.sights) ? 1 : 0);
      for (let i = 0; i < looseCount; i += 1) {
        tripPhotos.push({ look, slug: look, stopIndex, countryCode: stop.countryCode, day: days[(i + 1) % days.length], caption: i === 0 ? stop.placeName ?? null : null });
      }
      // Photos chosen one by one, through the stop's days in the order written
      for (const [i, raw] of (stop.shots ?? []).entries()) {
        const shot = readShot(raw);
        tripPhotos.push({
          landmark: shot.at,
          look: shot.at ? null : shot.picture,
          slug: shot.picture,
          stopIndex,
          countryCode: stop.countryCode,
          day: days[Math.floor((i * days.length) / stop.shots.length)],
          caption: shot.caption,
          tags: shot.tags,
        });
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
      return { ...photo, trip: trip.key, takenAt: new Date(photo.day + minutes * MINUTE_MS) };
    });
    taken.sort((a, b) => a.takenAt - b.takenAt);
    if (trip.hidden) {
      const last = taken.findLast((p) => p.look);
      if (last) last.hidden = true;
    }
    // Uploaded the day after the trip ended, in the order taken (the active trip's as it goes)
    const uploaded = trip.status === 'ACTIVE' ? null : day(trip.endDate).getTime() + DAY_MS + 18 * HOUR_MS;
    taken.forEach((photo, i) => {
      photo.uploadAt = new Date((uploaded ?? photo.takenAt.getTime() + HOUR_MS) + i * 1000);
    });
    photos.push(...taken);
  }
  for (const set of loose) {
    const days = daysBetween(set.on, set.on);
    for (let i = 0; i < set.count; i += 1) {
      const takenAt = new Date(days[0] + Math.floor(i / 3) * DAY_MS + (10 * 60 + i * 47 + Math.round(random() * 30)) * MINUTE_MS);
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
        tags: set.tags ?? null,
      });
    }
  }
  return photos.sort((a, b) => a.takenAt - b.takenAt);
}

/** The slugs of every landmark a history names, the places its photos were taken at too. -> a Set */
export function historyLandmarkSlugs(history, photos = plannedHistoryPhotos({ trips: history.trips, loose: history.loosePhotos })) {
  return new Set(
    [
      ...history.trips.flatMap((t) => t.stops.flatMap((s) => [s.landmark, ...(s.sights ?? []), ...(s.shots ?? []).map((shot) => readShot(shot).at)])),
      ...(history.ticks ?? []).map((t) => t.landmark),
      ...(history.bucketList ?? []).map((b) => b.landmark),
      ...(history.moments ?? []).map((m) => m.landmark),
      ...(history.postcards ?? []).map((p) => p.landmark),
      ...(history.guessGame?.landmarks ?? []),
      ...photos.map((p) => p.landmark),
    ].filter(Boolean),
  );
}

/** The photos of people a history uses (their names, without `people/`). -> a Set */
export function historyPeoplePictures(history) {
  const photos = plannedHistoryPhotos({ trips: history.trips, loose: history.loosePhotos });
  return new Set(photos.map((p) => p.slug).filter(isPeoplePicture).map((slug) => slug.slice(PEOPLE.length)));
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

// A photo's tags: its own, else the history's for its picture (the first rule it starts with)
const tagsOf = (photo, rules = []) => photo.tags ?? rules.find(([prefix]) => photo.slug?.startsWith(prefix))?.[1] ?? [];

// Strings sorted as the table keeps them (fromCode before toCode)
const stringRow = (mapId, kind, [a, b], createdById) => {
  const [fromCode, toCode] = [a, b].sort();
  return { mapId, kind, fromCode, toCode, createdById };
};

/**
 * The planned photos whose picture `keepPicture` keeps (the showcase's demo map, 26 Dec 2026),
 * and a tick "been here" for each landmark the rest leave with no photo, on the day its first
 * was taken, so the passport keeps it. -> `{ photos, ticks }`
 */
export function keptHistoryPhotos(planned, keepPicture) {
  const photos = planned.filter((p) => keepPicture(p.slug));
  const keptAt = new Set(photos.map((p) => p.landmark).filter(Boolean));
  const ticks = new Map();
  for (const p of planned) {
    if (p.landmark && !keptAt.has(p.landmark) && !ticks.has(p.landmark)) ticks.set(p.landmark, { landmark: p.landmark, on: p.takenAt.toISOString().slice(0, 10) });
  }
  return { photos, ticks: [...ticks.values()] };
}

/**
 * Makes `history` into rows on the map `mapId`, by `userId`. `travellerIds` maps the history's
 * people (keys) to the map's travellers, the first the map's own person; trips, moments and
 * One Shots without `who` have them all. `pictureDirs` is where the pictures are (`people` for
 * the showcase's photos of people, `places` for its own pictures of landmarks). `keepPicture`,
 * when given, keeps only the photos whose picture it says yes to (keptHistoryPhotos). `seeds`
 * keep every run the same. `label` names the history in the messages. `bestCopy` is the photos' best
 * copy: ORIGINAL, or PRINT on an Economy map (which keeps no original). -> counts of what was
 * made (`photos: 0` when the photos were skipped), and `made`: the photos, each with its `id`,
 * in the order taken, and `gameLandmarks`: the guess game's rounds, those of its landmarks with a photo.
 */
export async function seedTravelHistory({
  history,
  mapId,
  userId,
  travellerIds,
  splitUk = false,
  pictureDirs = MEDIA_PICTURE_DIRS,
  keepPicture = null,
  seeds = { photos: 1988, positions: 312 },
  label = 'the history',
  bestCopy = 'ORIGINAL',
}) {
  const random = seededRandom(seeds.positions);
  const everyone = Object.values(travellerIds);
  const peopleOf = (who) => (who ? who.map((key) => travellerIds[key]) : everyone).map((travellerId) => ({ travellerId }));
  const trips = history.trips;

  // Every landmark the history names, read once
  const planned = plannedHistoryPhotos({ trips, loose: history.loosePhotos, seed: seeds.photos });
  const { photos, ticks: leftOutTicks } = keepPicture ? keptHistoryPhotos(planned, keepPicture) : { photos: planned, ticks: [] };
  const slugs = historyLandmarkSlugs(history, photos);
  const landmarkRows = await prisma.landmark.findMany({ select: { id: true, slug: true, name: true, latitude: true, longitude: true, matchRadiusM: true, countryCode: true } });
  const landmarks = new Map(landmarkRows.map((row) => [row.slug, row]));
  const missing = [...slugs].filter((slug) => !landmarks.has(slug));
  if (missing.length) throw new Error(`${label} names landmarks the database has no row for: ${missing.join(', ')}`);
  const landmarkId = (slug) => (slug ? landmarks.get(slug).id : null);

  // Trips, with their stops and people
  const tripIds = {};
  for (const trip of trips) {
    const made = await prisma.trip.create({
      data: {
        mapId,
        createdById: userId,
        title: trip.title,
        description: trip.description ?? null,
        status: trip.status,
        startDate: day(trip.startDate),
        endDate: day(trip.endDate),
        linkAccess: trip.link ? 'ANYONE_WITH_LINK' : 'RESTRICTED',
        shareCode: generateShareCode(),
        companions: trip.companions ?? [],
        travellers: { create: peopleOf(trip.who) },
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
  for (const trip of trips.filter((t) => t.status === 'COMPLETED')) {
    for (const stop of trip.stops) markVisit(stop.countryCode, stop.arriveOn ?? trip.startDate, 'TRIP');
  }
  for (const photo of photos) markVisit(photo.countryCode, toDateOnly(photo.takenAt), 'PHOTO');
  for (const visit of history.visits ?? []) {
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
  const flights = trips.flatMap((trip) =>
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
      createdById: userId,
    })),
  );
  await prisma.flight.createMany({ data: flights });

  // Landmarks ticked "been here": the trips' ticked stops, the rest, and those whose photos
  // were left out
  const ticks = [
    ...trips.flatMap((trip) => trip.stops.filter((s) => s.tick).map((s) => ({ landmark: s.landmark, on: s.arriveOn }))),
    ...(history.ticks ?? []),
    ...leftOutTicks,
  ];
  await prisma.landmarkVisit.createMany({
    data: ticks.map((t) => ({ mapId, landmarkId: landmarkId(t.landmark), createdById: userId, createdAt: new Date(`${t.on}T12:00:00.000Z`) })),
    skipDuplicates: true,
  });

  // Capitals, US states and the like, strings, goals
  const capitals = JSON.parse(await fs.readFile(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../src/data/capitals.json'), 'utf8'));
  const capitalKeys = (history.capitals ?? []).map((name) => {
    const capital = capitals.find((c) => c.name === name);
    if (!capital) throw new Error(`${label}: no capital called ${name}`);
    return capital.key;
  });
  await prisma.capitalVisit.createMany({ data: capitalKeys.map((capitalKey) => ({ mapId, capitalKey, createdById: userId })) });
  await prisma.subdivisionVisit.createMany({
    data: Object.entries(history.states ?? {}).flatMap(([countryCode, codes]) => codes.map((subdivisionCode) => ({ mapId, subdivisionCode, countryCode, status: 'VISITED' }))),
  });
  let strings;
  if (history.strings) {
    strings = [
      ...(history.strings.visited ?? []).map((pair) => stringRow(mapId, 'VISITED', pair, userId)),
      ...(history.strings.planned ?? []).map((pair) => stringRow(mapId, 'PLANNED', pair, userId)),
    ];
  } else {
    const tripsForStrings = trips.map((t) => ({ status: t.status, startDate: day(t.startDate), countryCodes: t.stops.map((s) => s.countryCode) }));
    const visitRows = [...visits.values()].map((v) => ({ ...v, createdAt: v.firstVisitedOn ?? new Date() }));
    strings = ['VISITED', 'PLANNED'].flatMap((kind) =>
      autoStringPairs({ trips: tripsForStrings, visits: visitRows, splitUk, kind }).map(([fromCode, toCode]) => ({ mapId, kind, fromCode, toCode, createdById: userId })),
    );
  }
  await prisma.mapString.createMany({ data: strings, skipDuplicates: true });
  await prisma.goal.createMany({
    data: (history.goals ?? []).map((g) => ({
      mapId,
      kind: g.kind,
      title: g.title ?? null,
      target: g.target ?? null,
      countryCodes: g.countryCodes ?? [],
      region: g.region ?? null,
      deadline: day(g.deadline),
      createdById: userId,
    })),
  });

  // The photos
  let made = [];
  if (process.env.STORAGE_PRIVATE_BUCKET) {
    made = await seedPhotos({ mapId, userId, photos, landmarks, tripIds, pictureDirs, random, splitUk, photoTags: history.photoTags, label, bestCopy });
  } else {
    console.log(`⏭️  ${label}: the photos skipped, as STORAGE_PRIVATE_BUCKET isn’t set, so there is nowhere to put them`);
  }

  // Picks from the photos made: `landmark` (taken at it), `look` (no position, that picture) or
  // `picture` (either), on a trip or anywhere, the first `count` in the order taken
  const pick = ({ landmark, look, picture, trip, count = 1 } = {}) =>
    made
      .filter((p) => !p.hidden)
      .filter((p) => (landmark ? p.landmark === landmark : true) && (look ? p.look === look : true) && (picture ? p.slug === picture : true))
      .filter((p) => (trip ? p.trip === trip : true))
      .slice(0, count)
      .map((p) => p.id);
  // Several picks in a row, each once
  const pickAll = (picks) => [...new Set([picks].flat().flatMap((p) => pick(p)))];

  // Trip covers: the cover (a landmark or a picture) first photo, else the trip's first
  let covers = 0;
  for (const trip of trips) {
    const own = made.filter((p) => p.trip === trip.key && !p.hidden);
    const cover = (trip.cover && own.find((p) => p.landmark === trip.cover || p.slug === trip.cover)) || own.find((p) => p.landmark) || own[0];
    if (!cover) continue;
    await prisma.trip.update({ where: { id: tripIds[trip.key] }, data: { coverPhotoId: cover.id } });
    covers += 1;
  }

  // Life's One Shots, with their people and photos
  for (const shot of history.oneShots ?? []) {
    const photoIds = shot.photos ? pickAll([shot.photos].flat().map((p) => ({ trip: shot.trip, ...p }))) : [];
    await prisma.oneShot.create({
      data: {
        mapId,
        itemKey: shot.itemKey,
        seenOn: day(shot.seenOn),
        datePrecision: shot.seenOn ? (shot.datePrecision ?? 'DAY') : null,
        countryCode: shot.countryCode,
        notes: shot.notes ?? null,
        source: 'MANUAL',
        createdById: userId,
        travellers: { create: peopleOf(shot.who) },
        photos: { create: photoIds.map((photoId, position) => ({ photoId, position })) },
      },
    });
  }

  // The timeline
  const momentData = (m) => ({
    mapId,
    createdById: userId,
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
    travellers: { create: peopleOf(m.who) },
    peopleMet: m.peopleMet ?? [],
    photos: { create: (m.photos ? pickAll(m.photos) : []).map((photoId, position) => ({ photoId, position })) },
  });
  for (const m of history.moments ?? []) await prisma.moment.create({ data: momentData(m) });

  // The bucket list, the ticked ones ticked off as moments of their own
  for (const [position, item] of (history.bucketList ?? []).entries()) {
    const bucket = await prisma.bucketItem.create({
      data: { mapId, title: item.title, notes: item.notes ?? null, countryCode: item.countryCode ?? null, landmarkId: landmarkId(item.landmark), position, createdById: userId },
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
  for (const pin of history.pins ?? []) {
    await prisma.mapPin.create({
      data: {
        mapId,
        countryCode: pin.countryCode,
        name: pin.name,
        notes: pin.notes ?? null,
        latitude: pin.latitude,
        longitude: pin.longitude,
        hidden: pin.hidden,
        createdById: userId,
        visits: {
          create: pin.visits.map((visit) => ({
            visitedOn: day(visit.visitedOn),
            datePrecision: 'DAY',
            notes: visit.notes ?? null,
            photos: {
              create: (visit.photos
                ? visit.photos.pictures
                  ? pickAll(visit.photos.pictures.map((picture) => ({ picture, trip: visit.photos.trip })))
                  : made.filter((p) => p.trip === visit.photos.trip && p.look && p.countryCode === pin.countryCode && !p.hidden).slice(0, visit.photos.count).map((p) => p.id)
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
  let gameId = null;
  let gameLandmarks = [];
  if (made.length) {
    const visible = made.filter((p) => !p.hidden);
    for (const show of history.shows ?? []) {
      const { country, trip, landmark, every } = show.from;
      let chosen = visible.filter((p) => (country ? p.countryCode === country : true) && (trip ? p.trip === trip : true) && (landmark ? p.landmark === landmark : true));
      if (every) chosen = chosen.filter((_, i) => i % every === 0);
      if (show.order === 'chosen') chosen = [...chosen].reverse();
      chosen = chosen.slice(0, show.max ?? 500);
      await prisma.photoShow.create({ data: { mapId, code: generateShareCode(), title: show.title, photoIds: chosen.map((p) => p.id), seconds: show.seconds, createdById: userId } });
      shows += 1;
    }
    const game = history.guessGame;
    // Its rounds: the landmarks with a photo to show (a map keeping only some pictures may lack
    // one), its fill-ins taking the place of those that do, as far as they go
    const shown = (slug) => visible.some((p) => p.landmark === slug);
    gameLandmarks = (game?.landmarks ?? []).filter(shown);
    for (const slug of game?.fillIns ?? []) if (gameLandmarks.length < game.landmarks.length && shown(slug) && !gameLandmarks.includes(slug)) gameLandmarks.push(slug);
    const gamePhotos = gameLandmarks.map((slug) => visible.find((p) => p.landmark === slug).id);
    if (gamePhotos.length >= 3) {
      const created = await prisma.guessGame.create({ data: { mapId, code: game.code ?? generateShareCode(), title: game.title, photoIds: gamePhotos, createdById: userId }, select: { id: true } });
      gameId = created.id;
      games = 1;
    }
  }

  // Postcards sent (the sender's, not the map's)
  await prisma.postcard.createMany({
    data: (history.postcards ?? []).map((card) => ({
      code: generateShareCode(),
      senderId: userId,
      kind: card.kind,
      countryCode: card.countryCode,
      landmarkId: landmarkId(card.landmark),
      style: card.style,
      frontFont: card.frontFont ?? POSTCARD_DEFAULT_FRONT_FONT,
      messageFont: card.messageFont ?? POSTCARD_DEFAULT_MESSAGE_FONT,
      frontLines: card.frontLines ?? [],
      message: card.message,
      toName: card.toName,
      fromName: card.fromName,
      createdAt: new Date(`${card.sentOn}T18:00:00.000Z`),
    })),
  });

  return {
    trips: trips.length,
    places: visits.size,
    photos: made.length,
    flights: flights.length,
    oneShots: (history.oneShots ?? []).length,
    moments: (history.moments ?? []).length,
    bucketItems: (history.bucketList ?? []).length,
    shows,
    games,
    covers,
    gameId,
    gameLandmarks,
    tripIds,
    made,
  };
}

// The photos' files and rows. -> the photos made, each with its `id`, in the order taken
async function seedPhotos({ mapId, userId, photos, landmarks, tripIds, pictureDirs, random, splitUk, photoTags, label, bestCopy = 'ORIGINAL' }) {
  const pictures = await picturesFinder(pictureDirs);
  const candidates = [...landmarks.values()];
  const now = Date.now();
  const made = photos.map((photo) => {
    const landmark = photo.landmark ? landmarks.get(photo.landmark) : null;
    const position = landmark ? nearLandmark(landmark, random) : null;
    // As an upload: the GPS position decides, the chosen country when there's none (at sea);
    // on a map split into the UK's nations, a UK position its nation
    let countryCode = (position ? countryAtPosition(position.latitude, position.longitude) : null) ?? photo.countryCode ?? null;
    if (splitUk && countryCode === UK) {
      countryCode = (position ? ukNationAt(position.latitude, position.longitude) : null) ?? (isUkNation(photo.countryCode) ? photo.countryCode : UK);
    }
    return { ...photo, id: crypto.randomUUID(), position, countryCode, uploadAt: new Date(Math.min(photo.uploadAt.getTime(), now)) };
  });

  // The files first, then the rows: a row never points at a file that isn't there
  const media = [];
  const variants = [];
  await inBatches(made, UPLOAD_AT_ONCE, async (photo) => {
    const { thumb, display } = await pictures(photo.slug);
    const files = { THUMB: thumb, DISPLAY: display, [bestCopy]: display };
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
      tags: tagsOf(photo, photoTags),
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

  console.log(`✅ ${label}: ${made.length} photos (THUMB, DISPLAY, ${bestCopy}; files in the private bucket under ${PHOTO_PREFIX}${mapId}/)`);
  return made;
}
