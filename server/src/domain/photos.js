import { Prisma } from '@prisma/client';
import { prisma } from '../prisma.js';
import { LIVE_MAP, markPhotoPlaceInDB, setFirstVisitsIfEarlierInDB } from './maps.js';
import { withParentPlaces } from '../utils/specialPlaces.js';
import { UK, isUkNation } from '../utils/ukNations.js';
import { POSITION_FIELD, POSITION_STEP, positionBetween, positionFirst } from '../utils/photoOrder.js';
import { checkCountryCap, checkStorageCap, checkVideoCap, countryCapDetails, storageCapDetails } from '../utils/planLimits.js';
import { planOf } from '../utils/constants/plans.js';

// Photos, their stored sizes and landmark matches

const variantKeys = { select: { size: true, width: true, height: true, media: { select: { key: true } } } };

const PHOTO_LIST_SELECT = {
  id: true,
  mapId: true,
  tripId: true,
  countryCode: true,
  kind: true,
  durationS: true,
  // A video's Mux ids and state (views.js signs its playback links; never sent as is)
  streamUid: true,
  streamPlaybackId: true,
  videoState: true,
  caption: true,
  tags: true,
  takenAt: true,
  shotAt: true,
  width: true,
  height: true,
  hidden: true,
  createdAt: true,
  variants: { where: { size: 'THUMB' }, ...variantKeys },
  landmarks: { select: { confirmed: true, landmark: { select: { id: true, name: true } } } },
};

/**
 * The order a list is shown in: a trip's photos in the trip's gallery order, a
 * country's (or the unplaced ones) in that gallery's order, and the whole map's (the
 * hover postcards) newest upload first. `order: 'shot'` is the slideshows' order
 * instead, oldest taken first, for any of them, `order: 'recent'` newest taken first (the
 * photo album's "By date taken") and `order: 'firstAdded'` oldest upload first (the album's sort,
 * "Oldest first" of the newest added); a landmark's photos have no gallery, so
 * they're always in that order (the stamp's own: its earliest photo first). Each ends on
 * the id, so the order is total and pages by cursor.
 */
const listOrder = ({ tripId, countryCode, unplaced, landmarkId, order }) => {
  if (order === 'recent') return [{ shotAt: 'desc' }, { id: 'desc' }];
  // The photo album's sort: oldest upload first (17 Dec 2026, the user's redesign)
  if (order === 'firstAdded') return [{ createdAt: 'asc' }, { id: 'asc' }];
  if (order === 'shot' || landmarkId) return [{ shotAt: 'asc' }, { id: 'asc' }];
  if (tripId) return [{ tripPosition: 'asc' }, { id: 'asc' }];
  if (unplaced || countryCode) return [{ countryPosition: 'asc' }, { id: 'asc' }];
  return [{ createdAt: 'desc' }, { id: 'desc' }];
};

// The slideshows' lists: the DISPLAY copy too (a video's playback link comes from Mux);
// the year recap's highlights too (domain/recaps.js)
export const DISPLAY_LIST_SELECT = {
  ...PHOTO_LIST_SELECT,
  variants: { where: { size: { in: ['THUMB', 'DISPLAY'] } }, ...variantKeys },
};

// The download lists (`best=1`, editors only): the best copy kept too, with its type and
// size, so the browser can fetch and zip it (the ORIGINAL, or an Economy map's PRINT copy)
const BEST_LIST_SELECT = {
  ...PHOTO_LIST_SELECT,
  variants: {
    where: { size: { in: ['THUMB', 'ORIGINAL', 'PRINT'] } },
    select: { size: true, width: true, height: true, media: { select: { key: true, contentType: true, bytes: true } } },
  },
};

const listSelect = ({ withDisplay, withBest }) =>
  withBest ? BEST_LIST_SELECT : withDisplay ? DISPLAY_LIST_SELECT : PHOTO_LIST_SELECT;

// The search's filters (docs/API.md "Photo tags and search"; 15 Dec 2026): a tag, by its spellings
// on the map (`tagSpellings`: none means no photo has it), words in a caption, a moment's kind
// (a hidden moment's photos only for those who see hidden things) and a One Shot's tick. Each an
// entry of the list's AND, which the unplaced photos' rule shares.
const searchConditions = ({ tagSpellings = null, q = null, momentKind = null, oneShot = null, includeHidden }) => [
  ...(tagSpellings ? [tagSpellings.length ? { tags: { hasSome: tagSpellings } } : { id: { in: [] } }] : []),
  ...(q ? [{ caption: { contains: q, mode: 'insensitive' } }] : []),
  ...(momentKind ? [{ moments: { some: { moment: { kind: momentKind, ...(includeHidden ? {} : { hidden: false }) } } } }] : []),
  ...(oneShot ? [{ oneShots: { some: { oneShot: { itemKey: oneShot } } } }] : []),
];

const photoListWhere = ({
  mapId,
  tripId,
  noTrip = false,
  countryCode,
  unplaced,
  landmarkId,
  shotFrom = null,
  shotTo = null,
  tagSpellings = null,
  q = null,
  momentKind = null,
  oneShot = null,
  includeHidden,
}) => ({
  ...photoListPlaceWhere({ mapId, tripId, noTrip, countryCode, unplaced, landmarkId, shotFrom, shotTo, includeHidden }),
  AND: [
    ...(unplaced ? [{ OR: [{ countryCode: null }, { countryCode: UK, map: { is: { splitUk: true } } }] }] : []),
    ...searchConditions({ tagSpellings, q, momentKind, oneShot, includeHidden }),
  ],
});

const photoListPlaceWhere = ({ mapId, tripId, noTrip = false, countryCode, unplaced, landmarkId, shotFrom = null, shotTo = null, includeHidden }) => ({
  ...(mapId ? { mapId } : {}),
  // Shot between two days (a slideshow of a year's photos; `shotTo` not included)
  ...(shotFrom || shotTo ? { shotAt: { ...(shotFrom ? { gte: shotFrom } : {}), ...(shotTo ? { lt: shotTo } : {}) } } : {}),
  ...(tripId ? { tripId } : noTrip ? { tripId: null } : {}),
  // Unplaced: no country, or on a map that splits the UK, in the UK with its nation not
  // chosen yet (utils/ukNations.js)
  // (the rule itself is in photoListWhere's AND, with the search's)
  ...(unplaced ? {} : countryCode ? { countryCode } : {}),
  // A landmark's photos: those confirmed as it, whichever country they're in (a border photo)
  ...(landmarkId ? { landmarks: { some: { landmarkId, confirmed: true } } } : {}),
  // Below editor: nothing hidden, and a video only once Mux has converted it
  ...(includeHidden ? {} : { hidden: false, OR: [{ kind: 'PHOTO' }, { videoState: 'READY' }] }),
});

/**
 * One page of a map's (or trip's) photos, in the gallery's order (listOrder).
 * `cursor` is the last photo id of the previous page. `unplaced` keeps only the photos
 * with no country (no location in the file and none chosen, or a location at sea);
 * `landmarkId` only those confirmed as that landmark; `shotFrom` and `shotTo` (Dates) only
 * those shot between them; `noTrip` only those on no trip; `tagSpellings`, `q`, `momentKind` and
 * `oneShot` the search's (searchConditions).
 * `withDisplay` adds the DISPLAY copy (the slideshows show it, not the thumbnail);
 * `withBest` the best copy kept, with its type and size (the download lists).
 */
export const findPhotosPage = ({
  mapId,
  tripId,
  noTrip = false,
  countryCode,
  unplaced = false,
  landmarkId,
  shotFrom = null,
  shotTo = null,
  tagSpellings = null,
  q = null,
  momentKind = null,
  oneShot = null,
  includeHidden,
  cursor,
  limit,
  order,
  withDisplay = false,
  withBest = false,
}) =>
  prisma.photo.findMany({
    where: photoListWhere({ mapId, tripId, noTrip, countryCode, unplaced, landmarkId, shotFrom, shotTo, tagSpellings, q, momentKind, oneShot, includeHidden }),
    select: listSelect({ withDisplay, withBest }),
    orderBy: listOrder({ tripId, countryCode, unplaced, landmarkId, order }),
    take: limit + 1,
    ...(cursor ? { cursor: { id: cursor }, skip: 1 } : {}),
  });

/**
 * Every id a list holds, in no particular order (a shuffled slideshow shuffles them and
 * pages through the shuffled list: `findPhotosByIds`). Ids only, so even a 20,000-photo
 * map is one small index read.
 */
export const findPhotoIdsForList = async (filters) =>
  (await prisma.photo.findMany({ where: photoListWhere(filters), select: { id: true } })).map((p) => p.id);

/**
 * How many photos a list holds, as its pages show them (the photo viewer's "6 of 37"; 17 Dec
 * 2026, the user's wish: it said "6 of 12+" while its pages were loading): one count over the
 * list's own filters.
 */
export const countPhotosForList = (filters) => prisma.photo.count({ where: photoListWhere(filters) });

/** Some photos as list items, in the order of `ids` (the shuffled slideshow's pages). */
export const findPhotosByIds = async (ids, { withDisplay = false, withBest = false } = {}) => {
  const rows = await prisma.photo.findMany({
    where: { id: { in: ids } },
    select: listSelect({ withDisplay, withBest }),
  });
  const byId = new Map(rows.map((row) => [row.id, row]));
  return ids.map((id) => byId.get(id)).filter(Boolean);
};

/**
 * The first `limit + 1` photos of each of `countryCodes` on a map, in a country list's order
 * (countryPosition, then id: listOrder's), and each country's total: one numbered query on the
 * `[mapId, countryCode, countryPosition, id]` index, then the rows by id. For the map page's
 * country lists (controllers/countryLists.js), which took a query or two per country (31 Dec
 * 2026, the audit's SPD-1). The filter is photoListWhere's for one country's list: below editor
 * (`includeHidden` false) nothing hidden, and a video only once Mux has converted it. Keep the
 * two in step: tests/integration/countryLists.test.js checks the pages match each country's own.
 * -> Map of code -> `{ rows, total }`, rows in order (a country with no photos isn't in it)
 */
export async function findCountryPhotoPages({ mapId, countryCodes, includeHidden, limit, withDisplay = false }) {
  if (!countryCodes.length) return new Map();
  const ranked = await prisma.$queryRaw`
    SELECT "id", "countryCode", "total"::int AS "total" FROM (
      SELECT "id", "countryCode",
        ROW_NUMBER() OVER (PARTITION BY "countryCode" ORDER BY "countryPosition", "id") AS "rank",
        COUNT(*) OVER (PARTITION BY "countryCode") AS "total"
      FROM "photo"
      WHERE "mapId" = ${mapId} AND "countryCode" = ANY(${countryCodes}::char(2)[])
        AND (${includeHidden} OR (NOT "hidden" AND ("kind" = 'PHOTO' OR "videoState" = 'READY')))
    ) AS "ranked"
    WHERE "rank" <= ${limit + 1}
    ORDER BY "countryCode", "rank"`;
  if (!ranked.length) return new Map();
  const rows = new Map((await findPhotosByIds(ranked.map((r) => r.id), { withDisplay })).map((row) => [row.id, row]));
  const pages = new Map();
  for (const { id, countryCode, total } of ranked) {
    if (!pages.has(countryCode)) pages.set(countryCode, { rows: [], total });
    // Gone since the first query (deleted a moment ago): left out, as a page read later would
    if (rows.has(id)) pages.get(countryCode).rows.push(rows.get(id));
  }
  return pages;
}

// Gallery order (utils/photoOrder.js). A photo's galleries: its country's on its map
// (the unplaced photos, with no country, are one gallery), and its trip's.

const galleryWhere = (gallery, { mapId, countryCode, tripId }) =>
  gallery === 'trip' ? { tripId } : { mapId, countryCode: countryCode ?? null };

const galleryOrder = (field) => [{ [field]: 'asc' }, { id: 'asc' }];

/** The position for a photo going first in a gallery (leaving `exceptId` out). */
async function firstPosition(tx, gallery, scope, exceptId) {
  const field = POSITION_FIELD[gallery];
  const first = await tx.photo.findFirst({
    where: { ...galleryWhere(gallery, scope), ...(exceptId ? { id: { not: exceptId } } : {}) },
    orderBy: galleryOrder(field),
    select: { [field]: true },
  });
  return positionFirst(first ? first[field] : null);
}

// Renumber a gallery POSITION_STEP apart, keeping its order (when two neighbours have
// no room left between them). One statement per gallery kind: a column name can't be
// a query parameter.
function renumberGallery(tx, gallery, { mapId, countryCode, tripId }) {
  if (gallery === 'trip') {
    return tx.$executeRaw`
      UPDATE "photo" AS p SET "tripPosition" = ranked.rank * ${POSITION_STEP}
      FROM (
        SELECT "id", ROW_NUMBER() OVER (ORDER BY "tripPosition", "id") AS rank
        FROM "photo" WHERE "tripId" = ${tripId}
      ) AS ranked
      WHERE p."id" = ranked."id"`;
  }
  const country = countryCode ? Prisma.sql`"countryCode" = ${countryCode}` : Prisma.sql`"countryCode" IS NULL`;
  return tx.$executeRaw`
    UPDATE "photo" AS p SET "countryPosition" = ranked.rank * ${POSITION_STEP}
    FROM (
      SELECT "id", ROW_NUMBER() OVER (ORDER BY "countryPosition", "id") AS rank
      FROM "photo" WHERE "mapId" = ${mapId} AND ${country}
    ) AS ranked
    WHERE p."id" = ranked."id"`;
}

/**
 * Move a photo within one of its galleries: straight after `afterId`, or first when
 * it's null. Only the photo's own position changes (halfway to its new neighbours),
 * unless they have no room left between them: then the gallery is renumbered first.
 * One transaction. `photo` is `{ id, mapId, countryCode, tripId }`.
 * -> `{ moved: true }`, or `{ targetGone: true }` when `afterId` isn't in that gallery.
 */
export const movePhotoInDB = ({ photo, gallery, afterId }) =>
  prisma.$transaction(async (tx) => {
    const field = POSITION_FIELD[gallery];
    const others = { ...galleryWhere(gallery, photo), id: { not: photo.id } };

    const neighbours = async () => {
      const before = afterId
        ? await tx.photo.findFirst({ where: { AND: [others, { id: afterId }] }, select: { id: true, [field]: true } })
        : null;
      if (afterId && !before) return null;
      // The photo that now follows it: the first one after `before` in the gallery's order
      const next = await tx.photo.findFirst({
        where: before
          ? { AND: [others, { OR: [{ [field]: { gt: before[field] } }, { [field]: before[field], id: { gt: before.id } }] }] }
          : others,
        orderBy: galleryOrder(field),
        select: { [field]: true },
      });
      return { before: before ? before[field] : null, after: next ? next[field] : null };
    };

    let around = await neighbours();
    if (!around) return { targetGone: true };
    let position = positionBetween(around.before, around.after);
    if (position === null) {
      await renumberGallery(tx, gallery, photo);
      around = await neighbours();
      position = positionBetween(around.before, around.after);
    }
    await tx.photo.update({ where: { id: photo.id }, data: { [field]: position } });
    return { moved: true };
  });

/**
 * Enough to decide the caller's role on a photo: the photo, its map's owner, and the
 * caller's own map and trip memberships, read side by side (one round trip, not a
 * nested read three levels deep). Memberships are read only when there's a user: a
 * filter with `userId: undefined` means no filter, and an anonymous caller would get
 * the first member's role.
 * -> `{ id, mapId, tripId, countryCode, takenAt, hidden, map: { ownerId, members }, trip: { members } | null }`, or null
 */
export const findPhotoAccess = async (photoId, userId) => {
  const ofPhoto = { photos: { some: { id: photoId } } };
  const [photo, map, mapMember, tripMember] = await Promise.all([
    prisma.photo.findUnique({
      where: { id: photoId },
      select: { id: true, mapId: true, tripId: true, countryCode: true, takenAt: true, hidden: true, kind: true, streamUid: true, videoState: true },
    }),
    prisma.travelMap.findFirst({ where: { ...ofPhoto, ...LIVE_MAP }, select: { ownerId: true, splitUk: true } }),
    userId ? prisma.mapMember.findFirst({ where: { userId, map: ofPhoto }, select: { role: true } }) : null,
    userId ? prisma.tripMember.findFirst({ where: { userId, trip: ofPhoto }, select: { role: true } }) : null,
  ]);
  if (!photo || !map) return null;
  return {
    ...photo,
    map: { ...map, members: mapMember ? [mapMember] : [] },
    trip: photo.tripId ? { members: tripMember ? [tripMember] : [] } : null,
  };
};

export const findPhotoDetail = (photoId) =>
  prisma.photo.findUnique({
    where: { id: photoId },
    select: {
      ...PHOTO_LIST_SELECT,
      latitude: true,
      longitude: true,
      uploaderId: true,
      variants: variantKeys,
      landmarks: {
        select: { confirmed: true, source: true, distanceM: true, landmark: { select: { id: true, name: true } } },
      },
    },
  });

export const findPhotoById = (photoId) =>
  prisma.photo.findUnique({ where: { id: photoId }, select: { id: true } });

/**
 * Which of `hashes` (utils/contentHash.js) are on a live map's photos, or only on one trip's with
 * `tripId` (a trip-only editor's check). The index on (mapId, contentHash) serves it; a deleted
 * photo's row is gone, and a map in the bin has none (2 Jan 2027, finding 33). -> the hashes found,
 * each once
 */
export async function findPhotoHashesOnMap({ mapId, tripId = null, hashes }) {
  if (!hashes.length) return [];
  const rows = await prisma.photo.findMany({
    where: { mapId, ...(tripId ? { tripId } : {}), contentHash: { in: hashes }, map: LIVE_MAP },
    select: { contentHash: true },
  });
  return [...new Set(rows.map((row) => row.contentHash))];
}

/** The MediaItem rows for an upload's keys (to check owner, resource and age). */
export const findMediaItemsByKeys = (keys) =>
  prisma.mediaItem.findMany({
    where: { key: { in: keys } },
    select: { id: true, key: true, resource: true, ownerId: true, bytes: true, createdAt: true },
  });

// The plan's limits on a map's photos (utils/planLimits.js)

/**
 * Photos (or, with `kind: 'VIDEO'`, videos) per country on a map, hidden ones included:
 * `{ [countryCode]: n }` (one groupBy on the map's country index). Each has its own cap.
 */
export const countPhotosByCountry = async (mapId, { kind = 'PHOTO' } = {}) => {
  const rows = await prisma.photo.groupBy({
    by: ['countryCode'],
    where: { mapId, countryCode: { not: null }, kind },
    _count: { _all: true },
  });
  return Object.fromEntries(rows.map((row) => [row.countryCode, row._count._all]));
};

/** A map's photos (or videos) in one country, hidden ones and everyone's uploads included. */
export const countPhotosInCountry = (mapId, countryCode, db = prisma, kind = 'PHOTO') =>
  db.photo.count({ where: { mapId, countryCode, kind } });

/** The bytes of every file of every photo on a map, and of every video (kept in Mux). */
export const sumStoredPhotoBytes = async (mapId, db = prisma) => {
  const [row] = await db.$queryRaw`
    SELECT (
      COALESCE((
        SELECT SUM(m."bytes")
        FROM "photo" AS p
        JOIN "photo_variant" AS v ON v."photoId" = p."id"
        JOIN "media_item" AS m ON m."id" = v."mediaId"
        WHERE p."mapId" = ${mapId}
      ), 0)
      + COALESCE((SELECT SUM("videoBytes") FROM "photo" WHERE "mapId" = ${mapId}), 0)
    )::float8 AS "bytes"`;
  return Number(row?.bytes ?? 0);
};

/**
 * The plan's caps, checked inside a photo write's transaction. The map's row is locked
 * first (FOR NO KEY UPDATE: two saves to one map queue up, so neither counts without the
 * other's photo; other writes' foreign-key checks aren't blocked). `limits` is
 * `{ planId, countryName }` (the owner's plan; the name of `countryCode`).
 * -> null, or `{ message, details }`: the 409 message and its `limitDetails`
 */
async function photoLimitProblem(tx, { mapId, countryCode, addingBytes = 0, limits }) {
  await tx.$queryRaw`SELECT 1 FROM "travel_map" WHERE "id" = ${mapId} FOR NO KEY UPDATE`;
  // Photos and videos each have their own cap per country; the ones with no country are
  // one more gallery under the same cap
  const kind = limits.kind ?? 'PHOTO';
  const count = await countPhotosInCountry(mapId, countryCode ?? null, tx, kind);
  const check = kind === 'VIDEO' ? checkVideoCap : checkCountryCap;
  const full = check({ count, planId: limits.planId, countryName: countryCode ? limits.countryName : null });
  if (full) return { message: full, details: countryCapDetails({ count, planId: limits.planId, kind }) };
  if (addingBytes > 0 && planOf(limits.planId).limits.storageCapBytes !== null) {
    const storedBytes = await sumStoredPhotoBytes(mapId, tx);
    const message = checkStorageCap({ storedBytes, addingBytes, planId: limits.planId });
    if (message) return { message, details: storageCapDetails({ storedBytes, planId: limits.planId }) };
  }
  return null;
}

/**
 * Save a confirmed photo: sizes recorded on its MediaItems, the Photo and its
 * PhotoVariants (first in its country's gallery and its trip's), the country marked
 * visited (with `firstVisitDay`, the day it was taken, its first visit where that's earlier;
 * utils/photoDay.js), GPS landmark suggestions. One transaction. With `limits` (`{ planId,
 * countryName }`), the plan's caps are checked first in the same transaction, and a
 * photo over them isn't saved. -> `{ id, newPlace }` (`newPlace` its place when the photo made
 * it visited, else null), or `{ id: null, refused: message, limit }` (`limit`: its limitDetails,
 * for the 409's reply)
 */
export const createPhotoInDB = ({ photo, variants, landmarkMatches, limits = null, firstVisitDay = null }) =>
  prisma.$transaction(async (tx) => {
    // The map's UK split as it is now, its row locked: if the split was turned off since this
    // photo was placed, a nation's photo goes to the UK remembering its nation, as turning it
    // off does (setMapSplitUk takes the same lock; 19 Nov 2026, the audit)
    const [map] = await tx.$queryRaw`SELECT "splitUk" FROM "travel_map" WHERE "id" = ${photo.mapId} FOR NO KEY UPDATE`;
    if (map && !map.splitUk && isUkNation(photo.countryCode)) photo = { ...photo, countryCode: UK, ukNation: photo.countryCode };
    if (limits) {
      // A video has no files here (it's in Mux): its own size counts instead
      const addingBytes = variants.reduce((sum, v) => sum + (Number(v.bytes) || 0), 0) + (Number(photo.videoBytes) || 0);
      const problem = await photoLimitProblem(tx, { mapId: photo.mapId, countryCode: photo.countryCode, addingBytes, limits });
      if (problem) return { id: null, refused: problem.message, limit: problem.details };
    }
    for (const v of variants) {
      await tx.mediaItem.update({ where: { id: v.mediaId }, data: { bytes: v.bytes, contentType: v.contentType } });
    }
    // shotAt is always takenAt ?? createdAt (the slideshows' order)
    const now = new Date();
    await tx.photo.create({
      data: {
        ...photo,
        createdAt: now,
        shotAt: photo.takenAt ?? now,
        countryPosition: await firstPosition(tx, 'country', photo),
        tripPosition: photo.tripId ? await firstPosition(tx, 'trip', photo) : 0,
        variants: {
          create: variants.map((v) => ({ size: v.size, mediaId: v.mediaId, width: v.width, height: v.height })),
        },
        landmarks: {
          // A video never has a position, so never a GPS suggestion
          create: landmarkMatches.map((m) => ({
            landmarkId: m.landmarkId,
            mapId: photo.mapId,
            source: 'GPS',
            distanceM: m.distanceM,
            confirmed: false,
          })),
        },
      },
    });
    const newPlace = photo.countryCode ? await markPhotoPlaceInDB(tx, photo.mapId, photo.countryCode, firstVisitDay) : false;
    return { id: photo.id, newPlace: newPlace ? photo.countryCode : null };
  });

/**
 * Change a photo. A new country counts as visited on its map (as at upload), and a
 * photo that lands in another gallery (a new country, no country, or a new trip) goes
 * first there, as a new upload does. One transaction, so the photo never moves without
 * its visit. With `limits` (`{ planId, countryName }` of the new country), a move into a
 * country that's full on the map is refused before anything changes. With `firstVisitDay` (the
 * day it was taken, given when its country or date changes; utils/photoDay.js), its country's
 * first visit becomes that day where it's earlier.
 * -> `{ id, mapId, newPlace }` (`newPlace` as createPhotoInDB's), or `{ refused: message, limit }`
 * (`limit`: its limitDetails)
 */
export const updatePhotoInDB = (photoId, data, { limits = null, firstVisitDay = null } = {}) => {
  const select = { id: true, mapId: true };
  const galleryMayChange = data.countryCode !== undefined || data.tripId !== undefined;
  // shotAt follows takenAt; a date taken away falls back to the upload time
  if (data.takenAt) data = { ...data, shotAt: data.takenAt };
  if (!galleryMayChange && data.takenAt !== null && !firstVisitDay) return prisma.photo.update({ where: { id: photoId }, data, select });
  return prisma.$transaction(async (tx) => {
    const current = await tx.photo.findUnique({
      where: { id: photoId },
      select: { mapId: true, countryCode: true, tripId: true, createdAt: true },
    });
    if (data.takenAt === null) data = { ...data, shotAt: current.createdAt };
    if (!galleryMayChange) {
      const photo = await tx.photo.update({ where: { id: photoId }, data, select });
      // A new date on a photo in a country dates its visit (never later)
      if (firstVisitDay && current.countryCode) {
        await setFirstVisitsIfEarlierInDB(current.mapId, new Map(withParentPlaces([current.countryCode]).map((code) => [code, firstVisitDay])), tx);
      }
      return photo;
    }
    // Into another country, or out of every country (the ones with no country have a cap too)
    if (limits && data.countryCode !== undefined && data.countryCode !== current.countryCode) {
      const problem = await photoLimitProblem(tx, { mapId: current.mapId, countryCode: data.countryCode, limits });
      if (problem) return { refused: problem.message, limit: problem.details };
    }
    const { createdAt: _createdAt, ...currentGallery } = current;
    const next = { ...currentGallery, ...data };
    const positions = {};
    if (data.countryCode !== undefined && data.countryCode !== current.countryCode) {
      positions.countryPosition = await firstPosition(tx, 'country', next, photoId);
    }
    if (data.tripId && data.tripId !== current.tripId) {
      positions.tripPosition = await firstPosition(tx, 'trip', next, photoId);
    }
    const photo = await tx.photo.update({ where: { id: photoId }, data: { ...data, ...positions }, select });
    // A new country counts as visited (as at upload); a new date on a photo that stays in its country
    // dates that one's visit, never marking it again (a visit taken off by hand stays off)
    const newPlace = data.countryCode ? await markPhotoPlaceInDB(tx, photo.mapId, data.countryCode, firstVisitDay) : false;
    if (data.countryCode === undefined && firstVisitDay && current.countryCode) {
      await setFirstVisitsIfEarlierInDB(current.mapId, new Map(withParentPlaces([current.countryCode]).map((code) => [code, firstVisitDay])), tx);
    }
    // A trip's cover is one of its own photos: moving the cover off the trip clears it
    if (data.tripId !== undefined && current.tripId && data.tripId !== current.tripId) {
      await tx.trip.updateMany({ where: { id: current.tripId, coverPhotoId: photoId }, data: { coverPhotoId: null } });
    }
    return { ...photo, newPlace: newPlace ? data.countryCode : null };
  });
};

export const deletePhotoInDB = (photoId) => prisma.photo.delete({ where: { id: photoId } });

// The stored files of some photos, in one query (a relation filter, not nested reads)
const photoFileKeys = async (photoWhere) =>
  (
    await prisma.mediaItem.findMany({ where: { photoVariant: { photo: photoWhere } }, select: { key: true } })
  ).map((item) => item.key);

export const findPhotoFileKeys = (photoId) => photoFileKeys({ id: photoId });

/** Every stored file of every photo a user uploaded, on any map (account deletion). */
export const findUploadedPhotoFiles = (userId) => photoFileKeys({ uploaderId: userId });

/** Every stored file of every photo on a map, or on several (read before deleting them). */
export const findMapPhotoKeys = (mapIds) => photoFileKeys({ mapId: Array.isArray(mapIds) ? { in: mapIds } : mapIds });

/** Every photo a user uploaded, on any map (account deletion; their files go after). */
export const deletePhotosByUploader = (userId) => prisma.photo.deleteMany({ where: { uploaderId: userId } });

/** How many photos a user uploaded to maps they don't own (GET /users/leaving-options). */
export const countPhotosOnOtherMaps = (userId) =>
  prisma.photo.count({ where: { uploaderId: userId, map: { ownerId: { not: userId } } } });

/**
 * Account deletion, leaving photos behind: every photo a user uploaded to a map they
 * don't own (only the maps in `mapIds`, when given) becomes that map's owner's (the
 * uploader's row cascades to their photos otherwise). One updateMany per map, in one
 * transaction. -> `{ count }`
 */
export const reassignUploadsToMapOwners = async (userId, mapIds) => {
  if (Array.isArray(mapIds) && !mapIds.length) return { count: 0 };
  const maps = await prisma.travelMap.findMany({
    where: {
      ownerId: { not: userId },
      photos: { some: { uploaderId: userId } },
      ...(Array.isArray(mapIds) ? { id: { in: mapIds } } : {}),
    },
    select: { id: true, ownerId: true },
  });
  if (!maps.length) return { count: 0 };
  const results = await prisma.$transaction(
    maps.map((m) => prisma.photo.updateMany({ where: { mapId: m.id, uploaderId: userId }, data: { uploaderId: m.ownerId } }))
  );
  return { count: results.reduce((sum, r) => sum + r.count, 0) };
};

// Landmark matches

/**
 * Match a photo to a landmark by hand (confirmed at once). An existing GPS suggestion
 * is confirmed instead; one already confirmed keeps its date. `photo` is `{ id, mapId }`.
 */
export const upsertPhotoLandmarkInDB = (photo, landmarkId) =>
  prisma.$transaction(async (tx) => {
    const key = { photoId_landmarkId: { photoId: photo.id, landmarkId } };
    const existing = await tx.photoLandmark.findUnique({ where: key, select: { confirmed: true } });
    if (!existing) {
      return tx.photoLandmark.create({
        data: { photoId: photo.id, landmarkId, mapId: photo.mapId, source: 'MANUAL', confirmed: true, confirmedAt: new Date() },
      });
    }
    if (existing.confirmed) return existing;
    return tx.photoLandmark.update({ where: key, data: { confirmed: true, confirmedAt: new Date() } });
  });

/** Confirm a GPS suggestion (stamping the passport). -> `{ count }`: 0 when there's no such match. */
export const confirmPhotoLandmarkInDB = async (photoId, landmarkId) => {
  const confirmed = await prisma.photoLandmark.updateMany({
    where: { photoId, landmarkId, confirmed: false },
    data: { confirmed: true, confirmedAt: new Date() },
  });
  if (confirmed.count) return confirmed;
  // Already confirmed is fine; no match at all is a 404
  return { count: await prisma.photoLandmark.count({ where: { photoId, landmarkId } }) };
};

export const deletePhotoLandmarkInDB = (photoId, landmarkId) =>
  prisma.photoLandmark.deleteMany({ where: { photoId, landmarkId } });

// Videos in Mux

/** A video's state or length, from a Mux notice (`streamUid` is its Mux id). -> `{ count }` */
export const updateVideoByStreamUid = (streamUid, data) => prisma.photo.updateMany({ where: { streamUid }, data });

// The Mux ids of some videos, read before their rows go so the videos can be deleted in Mux after
const streamUidsOf = async (photoWhere) =>
  (await prisma.photo.findMany({ where: { ...photoWhere, streamUid: { not: null } }, select: { streamUid: true } })).map((p) => p.streamUid);

/** Every video's Mux id on a map, or on several (a map deleted for good, an account's maps). */
export const findMapStreamUids = (mapIds) => streamUidsOf({ mapId: Array.isArray(mapIds) ? { in: mapIds } : mapIds });

/** Every video's Mux id a user uploaded, on any map (account deletion, their uploads going too). */
export const findUploadedStreamUids = (userId) => streamUidsOf({ uploaderId: userId });

/** Which of these Mux video ids a row points at (the daily clean-up deletes the rest). */
export const findStreamUidsIn = async (uids) =>
  new Set(
    (await prisma.photo.findMany({ where: { streamUid: { in: uids } }, select: { streamUid: true } })).map((p) => p.streamUid)
  );
