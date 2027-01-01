import { prisma } from '../prisma.js';

// The passport (docs/API.md, "Passport"): stamps are confirmed landmark matches, read
// through their own mapId (index [mapId, landmarkId]), never through every photo, and
// (23 Nov 2026, the user's decision: "both methods should get a stamp") landmarks ticked
// "been here" with no photo.

/**
 * Each stamped landmark on a map, with its earliest confirmed photo (by when it was
 * taken), how many confirmed photos it has, and when it was first confirmed. Below
 * editor, hidden photos neither count nor show. A landmark ticked "been here" with no such
 * photo is a stamp too, with no photo (`photoId` null, `photoCount` 0), dated the day they were
 * there when the tick has one (2 Jan 2027, `beenOn`: as a photo's stamp is dated when it was
 * taken), else the day it was ticked. -> `[{ landmarkId, photoId, shotAt, photoCount, confirmedAt }]`
 */
export const findStamps = (mapId, { includeHidden }) =>
  prisma.$queryRaw`
    WITH photo_stamps AS (
      SELECT DISTINCT ON (pl."landmarkId")
        pl."landmarkId",
        p."id" AS "photoId",
        p."shotAt",
        COUNT(*) OVER (PARTITION BY pl."landmarkId")::int AS "photoCount",
        MIN(pl."confirmedAt") OVER (PARTITION BY pl."landmarkId") AS "confirmedAt"
      FROM "photo_landmark" AS pl
      JOIN "photo" AS p ON p."id" = pl."photoId"
      WHERE pl."mapId" = ${mapId} AND pl."confirmed" AND p."kind" = 'PHOTO' AND (${includeHidden} OR NOT p."hidden")
      ORDER BY pl."landmarkId", p."shotAt", p."id"
    )
    SELECT * FROM photo_stamps
    UNION ALL
    SELECT lv."landmarkId", NULL::text AS "photoId", COALESCE(lv."beenOn"::timestamp, lv."createdAt") AS "shotAt", 0 AS "photoCount", lv."createdAt" AS "confirmedAt"
    FROM "landmark_visit" AS lv
    WHERE lv."mapId" = ${mapId}
      AND lv."landmarkId" NOT IN (SELECT "landmarkId" FROM photo_stamps)`;

/** The photos picked for a map's stamps: `[{ landmarkId, photoId, hidden }]`. */
export const findLandmarkCovers = async (mapId) =>
  (
    await prisma.landmarkCover.findMany({
      where: { mapId },
      select: { landmarkId: true, photoId: true, photo: { select: { hidden: true } } },
    })
  ).map((cover) => ({ landmarkId: cover.landmarkId, photoId: cover.photoId, hidden: cover.photo.hidden }));

/** Each country's earliest photo on a map (when it was taken): Map code -> Date. */
export const findFirstPhotoByCountry = async (mapId, { includeHidden }) => {
  const rows = await prisma.photo.groupBy({
    by: ['countryCode'],
    where: {
      mapId,
      countryCode: { not: null },
      ...(includeHidden ? {} : { hidden: false }),
    },
    _min: { shotAt: true },
  });
  return new Map(rows.map((row) => [row.countryCode, row._min.shotAt]));
};

/** A map's visits, for the passport's pages: `[{ countryCode, status, firstVisitedOn, createdAt }]`. */
export const findVisitsForPassport = (mapId) =>
  prisma.countryVisit.findMany({
    where: { mapId },
    select: { countryCode: true, status: true, firstVisitedOn: true, createdAt: true },
  });

/** The landmarks of some countries, by name. */
export const findLandmarksInCountries = (countryCodes) =>
  countryCodes.length
    ? prisma.landmark.findMany({
        where: { countryCode: { in: countryCodes } },
        select: { id: true, name: true, countryCode: true, isUnesco: true, latitude: true, longitude: true },
        orderBy: { name: 'asc' },
      })
    : [];

/** Some landmarks by id (stamps whose landmark is in a country with no visit). */
export const findLandmarksByIds = (ids) =>
  ids.length
    ? prisma.landmark.findMany({
        where: { id: { in: ids } },
        select: { id: true, name: true, countryCode: true, isUnesco: true, latitude: true, longitude: true },
      })
    : [];

/**
 * The travellers on the passport's photo pages, with the account each is linked to (which
 * puts the owner and co-owners first: utils/travellerPassport.js passportTravellerOrder;
 * never sent on).
 */
// A passport photo that's one of the map's photos, with its DISPLAY file's key (a traveller's
// and a pet's: domain/pets.js)
export const PORTRAIT_PHOTO_SELECT = {
  select: {
    id: true,
    kind: true,
    hidden: true,
    width: true,
    height: true,
    variants: { where: { size: 'DISPLAY' }, select: { media: { select: { key: true } } } },
  },
};

// A traveller as their passport page shows them (25 Nov 2026): the passport photo with its
// crop and its DISPLAY file's key, the account's own picture (`user.image`) when there's none,
// the signature, and when they joined the map (the passport's "date of issue")
const PASSPORT_TRAVELLER_SELECT = {
  id: true,
  name: true,
  lastName: true,
  nationalityCode: true,
  birthCountryCode: true,
  favouriteCountryCode: true,
  // Their own home (11 Dec 2026), the passport's Home
  homeCountryCode: true,
  birthDate: true,
  userId: true,
  createdAt: true,
  portraitFocusX: true,
  portraitFocusY: true,
  portraitZoom: true,
  signature: true,
  portraitPhoto: PORTRAIT_PHOTO_SELECT,
  // A picture uploaded for it alone (11 Dec 2026)
  portraitPicture: { select: { key: true } },
  user: { select: { image: true } },
};

export const findPassportTravellers = (mapId) =>
  prisma.traveller.findMany({
    where: { mapId },
    select: PASSPORT_TRAVELLER_SELECT,
    orderBy: [{ position: 'asc' }, { createdAt: 'asc' }],
  });

/** The accounts of a map's co-owners (with the owner, the passport's first pages). */
export const findCoOwnerUserIds = async (mapId) =>
  (await prisma.mapMember.findMany({ where: { mapId, role: 'CO_OWNER' }, select: { userId: true } })).map((member) => member.userId);

/** One of the map's travellers as their passport page shows them, or null. */
export const findPassportTraveller = (mapId, travellerId) =>
  prisma.traveller.findFirst({ where: { id: travellerId, mapId }, select: PASSPORT_TRAVELLER_SELECT });

/** The trips each of the map's travellers was on (their status and start), for "Travelling since". */
export const findTravellerTrips = (mapId) =>
  prisma.tripTraveller.findMany({
    where: { trip: { mapId } },
    select: { travellerId: true, trip: { select: { status: true, startDate: true } } },
  });

/** A photo of the map's that could be a passport photo (it's checked by the caller). */
export const findPortraitCandidate = (mapId, photoId) =>
  prisma.photo.findFirst({ where: { id: photoId, mapId }, select: { id: true, kind: true, hidden: true } });

/**
 * A traveller's passport photo and signature changed (only what `data` has), in one
 * transaction. `picture` (`{ mediaId, bytes, contentType }`): an uploaded picture checked in the
 * bucket, its row's size and type set as it's used. -> `{ oldKey }`: the uploaded picture it
 * no longer uses, for the caller to delete (null when none, or the same)
 */
export const updateTravellerPassportInDB = (travellerId, data, { picture = null } = {}) =>
  prisma.$transaction(async (tx) => {
    const before = await tx.traveller.findUnique({ where: { id: travellerId }, select: { portraitPicture: { select: { id: true, key: true } } } });
    if (picture) await tx.mediaItem.update({ where: { id: picture.mediaId }, data: { bytes: picture.bytes, contentType: picture.contentType } });
    const after = await tx.traveller.update({ where: { id: travellerId }, data, select: { portraitPictureId: true } });
    const old = before?.portraitPicture;
    return { oldKey: old && old.id !== after.portraitPictureId ? old.key : null };
  });

/** An upload of a passport photo, by its key (checked by the caller), and whether a traveller or a pet already uses it. */
export const findPortraitUpload = (key) =>
  prisma.mediaItem.findUnique({
    where: { key },
    select: {
      id: true,
      key: true,
      resource: true,
      ownerId: true,
      createdAt: true,
      usedAsPortrait: { select: { id: true } },
      usedAsPetPortrait: { select: { id: true } },
    },
  });

/** Whether a traveller has a passport photo to place again: `{ portraitPhotoId, portraitPictureId }`. */
export const findTravellerPortrait = (travellerId) =>
  prisma.traveller.findUnique({ where: { id: travellerId }, select: { portraitPhotoId: true, portraitPictureId: true } });

/** The uploaded passport photos' files of a map's travellers and pets, or of several maps' (read before deleting them). */
export const findMapPortraitPictureKeys = async (mapIds) => {
  const onMaps = { mapId: Array.isArray(mapIds) ? { in: mapIds } : mapIds };
  const items = await prisma.mediaItem.findMany({
    where: { OR: [{ usedAsPortrait: onMaps }, { usedAsPetPortrait: onMaps }] },
    select: { key: true },
  });
  return items.map((item) => item.key);
};

/** One traveller's uploaded passport photo's file, or null (read before deleting the traveller). */
export const findTravellerPortraitKey = async (travellerId) =>
  (await prisma.traveller.findUnique({ where: { id: travellerId }, select: { portraitPicture: { select: { key: true } } } }))?.portraitPicture?.key ?? null;

/** A confirmed match of this photo to this landmark, on this map (a cover must be one). */
export const findConfirmedMatch = (mapId, photoId, landmarkId) =>
  prisma.photoLandmark.findFirst({ where: { mapId, photoId, landmarkId, confirmed: true }, select: { photoId: true } });

export const upsertLandmarkCover = (mapId, landmarkId, photoId) =>
  prisma.landmarkCover.upsert({
    where: { mapId_landmarkId: { mapId, landmarkId } },
    create: { mapId, landmarkId, photoId },
    update: { photoId },
    select: { landmarkId: true, photoId: true },
  });

export const deleteLandmarkCover = (mapId, landmarkId) =>
  prisma.landmarkCover.deleteMany({ where: { mapId, landmarkId } });

/** The passport's cover: the map's name, kind and owner. */
export const findPassportMap = (mapId) =>
  prisma.travelMap.findUnique({
    where: { id: mapId },
    select: { id: true, name: true, groupType: true, homeCountryCode: true, passportColour: true, passportLettering: true, scrapbookDesign: true, ownerId: true, owner: { select: { name: true } } },
  });

/** Each photo's thumbnail key: Map photoId -> key. */
export const findThumbKeys = async (photoIds) => {
  if (!photoIds.length) return new Map();
  const rows = await prisma.photoVariant.findMany({
    where: { photoId: { in: photoIds }, size: 'THUMB' },
    select: { photoId: true, media: { select: { key: true } } },
  });
  return new Map(rows.map((row) => [row.photoId, row.media.key]));
};

/**
 * The map's moments at some landmarks (the passport's stamps), oldest first, undated last:
 * `[{ id, title, kind, happenedOn, datePrecision, landmarkId }]`. Hidden ones only with
 * `includeHidden` (the owner and editors).
 */
export const findLandmarkMoments = (mapId, landmarkIds, { includeHidden }) =>
  landmarkIds.length
    ? prisma.moment.findMany({
        where: { mapId, landmarkId: { in: landmarkIds }, ...(includeHidden ? {} : { hidden: false }) },
        select: { id: true, title: true, kind: true, happenedOn: true, datePrecision: true, landmarkId: true },
        orderBy: [{ happenedOn: { sort: 'asc', nulls: 'last' } }, { id: 'asc' }],
      })
    : [];
