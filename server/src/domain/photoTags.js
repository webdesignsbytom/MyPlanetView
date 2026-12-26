// A map's photo tags and what its search can find (docs/API.md "Photo tags and search"; 15 Dec
// 2026, the user's wish, docs/history/HISTORY.md job 11). Thin queries; the rules are utils/photoSearch.js
// and utils/photoTags.js, the views controllers/photoTags.js. A photo's tags are its own column
// (`Photo.tags`, words as typed, at most PHOTO_TAGS_MAX: CHECK photo_tags); a tag is the same
// tag whatever its capitals, so every comparison here is in lower case.
import { Prisma } from '@prisma/client';
import { prisma } from '../prisma.js';
import { PHOTO_TAGS_MAX } from '../utils/photoTags.js';

// As the photo lists: below editor, nothing hidden and a video only once Stream has converted it
const visibleSql = (includeHidden, alias = Prisma.raw('p')) =>
  includeHidden ? Prisma.empty : Prisma.sql`AND ${alias}."hidden" = false AND (${alias}."kind" = 'PHOTO' OR ${alias}."videoState" = 'READY')`;
const visibleWhere = (includeHidden) => (includeHidden ? {} : { hidden: false, OR: [{ kind: 'PHOTO' }, { videoState: 'READY' }] });

/** Every spelling of every tag on the map's photos the caller may see: `[{ tag, count }]` (utils/photoSearch.js mapTagCounts). */
export const findTagSpellingCounts = (mapId, { includeHidden }) =>
  prisma.$queryRaw`
    SELECT t AS "tag", count(*)::int AS "count"
    FROM "photo" p, unnest(p."tags") AS t
    WHERE p."mapId" = ${mapId} ${visibleSql(includeHidden)}
    GROUP BY t`;

/**
 * The spellings a tag has on a map's (or a trip's) photos ("Sunset", "sunset"), for a list's
 * `tags: { hasSome }`: Postgres compares a list's words with their capitals.
 */
export async function findTagSpellings({ mapId, tripId }, tag) {
  const scope = mapId ? Prisma.sql`p."mapId" = ${mapId}` : Prisma.sql`p."tripId" = ${tripId}`;
  const rows = await prisma.$queryRaw`
    SELECT DISTINCT t AS "tag"
    FROM "photo" p, unnest(p."tags") AS t
    WHERE ${scope} AND lower(t) = lower(${tag})`;
  return rows.map((row) => row.tag);
}

/**
 * What a map's search can find, as the caller sees the map: the countries, landmarks (confirmed
 * matches), trips, years, moments and One Shots its photos are on, each with how many photos,
 * and how many captions hold `q`. Names and words are matched in code (utils/photoSearch.js).
 */
export async function findPhotoSearchFacts(mapId, { includeHidden, q }) {
  const photoVisible = visibleWhere(includeHidden);
  const [tags, countryRows, landmarks, tripRows, years, moments, oneShots, captions] = await Promise.all([
    findTagSpellingCounts(mapId, { includeHidden }),
    prisma.photo.groupBy({ by: ['countryCode'], where: { mapId, countryCode: { not: null }, ...photoVisible }, _count: { _all: true } }),
    prisma.$queryRaw`
      SELECT l."id", l."name", count(DISTINCT p."id")::int AS "count"
      FROM "photo_landmark" pl
      JOIN "photo" p ON p."id" = pl."photoId"
      JOIN "landmark" l ON l."id" = pl."landmarkId"
      WHERE pl."mapId" = ${mapId} AND pl."confirmed" = true ${visibleSql(includeHidden)}
      GROUP BY l."id", l."name"`,
    prisma.photo.groupBy({ by: ['tripId'], where: { mapId, tripId: { not: null }, ...photoVisible }, _count: { _all: true } }),
    prisma.$queryRaw`
      SELECT EXTRACT(YEAR FROM p."shotAt")::int AS "year", count(*)::int AS "count"
      FROM "photo" p
      WHERE p."mapId" = ${mapId} ${visibleSql(includeHidden)}
      GROUP BY 1`,
    // A hidden moment's photos only for those who see hidden things
    prisma.$queryRaw`
      SELECT m."kind", count(DISTINCT p."id")::int AS "count"
      FROM "moment_photo" mp
      JOIN "moment" m ON m."id" = mp."momentId"
      JOIN "photo" p ON p."id" = mp."photoId"
      WHERE m."mapId" = ${mapId} AND p."mapId" = ${mapId} ${includeHidden ? Prisma.empty : Prisma.sql`AND m."hidden" = false`} ${visibleSql(includeHidden)}
      GROUP BY m."kind"`,
    prisma.$queryRaw`
      SELECT o."itemKey" AS "key", count(DISTINCT p."id")::int AS "count"
      FROM "one_shot_photo" op
      JOIN "one_shot" o ON o."id" = op."oneShotId"
      JOIN "photo" p ON p."id" = op."photoId"
      WHERE o."mapId" = ${mapId} AND p."mapId" = ${mapId} ${visibleSql(includeHidden)}
      GROUP BY o."itemKey"`,
    q ? prisma.photo.count({ where: { mapId, caption: { contains: q, mode: 'insensitive' }, ...photoVisible } }) : 0,
  ]);
  const countryCodes = countryRows.map((row) => row.countryCode);
  const tripIds = tripRows.map((row) => row.tripId);
  const [countryNames, tripTitles] = await Promise.all([
    countryCodes.length ? prisma.country.findMany({ where: { code: { in: countryCodes } }, select: { code: true, name: true } }) : [],
    tripIds.length ? prisma.trip.findMany({ where: { id: { in: tripIds }, mapId }, select: { id: true, title: true } }) : [],
  ]);
  const nameOf = new Map(countryNames.map((row) => [row.code, row.name]));
  const titleOf = new Map(tripTitles.map((row) => [row.id, row.title]));
  return {
    tags,
    countries: countryRows.filter((row) => nameOf.has(row.countryCode)).map((row) => ({ code: row.countryCode, name: nameOf.get(row.countryCode), count: row._count._all })),
    landmarks,
    trips: tripRows.filter((row) => titleOf.has(row.tripId)).map((row) => ({ id: row.tripId, title: titleOf.get(row.tripId), count: row._count._all })),
    years: years.filter((row) => row.year !== null),
    moments,
    oneShots,
    captions,
  };
}

/**
 * Adds a tag to some of a map's photos: each one that hasn't it already (whatever its
 * capitals) and has room (PHOTO_TAGS_MAX). -> `{ tagged, already, full, missing }`.
 */
export async function addTagToPhotosInDB({ mapId, tag, photoIds }) {
  const rows = await prisma.photo.findMany({ where: { mapId, id: { in: photoIds } }, select: { id: true, tags: true } });
  const key = tag.toLowerCase();
  const already = rows.filter((row) => row.tags.some((t) => t.toLowerCase() === key));
  const full = rows.filter((row) => !already.includes(row) && row.tags.length >= PHOTO_TAGS_MAX);
  const toTag = rows.filter((row) => !already.includes(row) && !full.includes(row)).map((row) => row.id);
  // The same checks again in the one statement, so a photo tagged meanwhile is never tagged twice or past the most
  const tagged = toTag.length
    ? await prisma.$executeRaw`
        UPDATE "photo" SET "tags" = array_append("tags", ${tag})
        WHERE "mapId" = ${mapId} AND "id" = ANY(${toTag})
          AND cardinality("tags") < ${PHOTO_TAGS_MAX}
          AND NOT EXISTS (SELECT 1 FROM unnest("tags") AS t WHERE lower(t) = lower(${tag}))`
    : 0;
  return { tagged, already: already.length, full: full.length + (toTag.length - tagged), missing: photoIds.length - rows.length };
}

/**
 * Renames a tag on every photo of a map that has it (any capitals): each keeps its place in the
 * photo's tags, and a photo that already had the new name keeps just the first. -> photos changed.
 */
export const renameTagInDB = ({ mapId, from, to }) =>
  prisma.$executeRaw`
    UPDATE "photo" p SET "tags" = (
      SELECT coalesce(array_agg(d.t ORDER BY d.i), ARRAY[]::text[])
      FROM (
        SELECT DISTINCT ON (lower(s.t)) s.t, s.i
        FROM (
          SELECT CASE WHEN lower(u.x) = lower(${from}) THEN ${to} ELSE u.x END AS t, u.i
          FROM unnest(p."tags") WITH ORDINALITY AS u(x, i)
        ) s
        ORDER BY lower(s.t), s.i
      ) d
    )
    WHERE p."mapId" = ${mapId} AND EXISTS (SELECT 1 FROM unnest(p."tags") AS t WHERE lower(t) = lower(${from}))`;

/** Takes a tag off every photo of a map that has it (any capitals). -> photos changed. */
export const removeTagInDB = ({ mapId, tag }) =>
  prisma.$executeRaw`
    UPDATE "photo" p SET "tags" = ARRAY(
      SELECT u.x FROM unnest(p."tags") WITH ORDINALITY AS u(x, i) WHERE lower(u.x) <> lower(${tag}) ORDER BY u.i
    )
    WHERE p."mapId" = ${mapId} AND EXISTS (SELECT 1 FROM unnest(p."tags") AS t WHERE lower(t) = lower(${tag}))`;
