// Photos: upload (presign, then confirm), list, open, change, delete, landmark matches
import { parseImportKey } from '../utils/imports.js';
import { parsePhotoTags } from '../utils/photoTags.js';
import { parsePhotoSearchFilters } from '../utils/photoSearch.js';
import { findTagSpellings } from '../domain/photoTags.js';
import crypto from 'node:crypto';
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createPhotoEvent } from '../event/travelUtils.js';
import { clampInt, sanitizeText } from '../utils/sanitize.js';
import { isTextValue, namesAnyField } from '../utils/changeBody.js';
import { canEdit, canSeePhoto, canView, mapRoleFor } from '../utils/access.js';
import { parseContentHash, parseContentHashes } from '../utils/contentHash.js';
import {
  CAPTION_MAX,
  PHOTO_SIZES,
  isPixelSize,
  isUuid,
  parseDateOnly,
  parseDateTime,
  parsePosition,
} from '../utils/travelValidation.js';
import { photoDay } from '../utils/photoDay.js';
import { countryAtPosition } from '../utils/countryLookup.js';
import { UK, placeOnMap, ukNationAt } from '../utils/ukNations.js';
import { boundingBox, matchLandmarks } from '../utils/landmarkMatch.js';
import { PHOTO_CONTENT_TYPES, PHOTO_MAX_BYTES, PHOTO_SAVE_WINDOW_MINUTES } from '../utils/constants/mediaConstants.js';
import {
  assertPhotoUploadsUnderCap,
  buildPhotoKey,
  deleteStoredObjects,
  headPrivateObject,
  photoKeyFolder,
  presignPhotoUpload,
} from '../services/s3/mediaService.js';
import { findLandmarkById, findLandmarksInBox } from '../domain/places.js';
import { loadMapPlan } from '../services/travel/plans.js';
import { LOCKED_MAP_MESSAGE, VIDEO_MESSAGES, checkCountryCap, checkPhotoSizesForPlan, countryCapDetails } from '../utils/planLimits.js';
import {
  confirmPhotoLandmarkInDB,
  countPhotosInCountry,
  createPhotoInDB,
  deletePhotoInDB,
  deletePhotoLandmarkInDB,
  findMediaItemsByKeys,
  findPhotoById,
  findPhotoDetail,
  findPhotoFileKeys,
  findPhotoHashesOnMap,
  findPhotoIdsForList,
  countPhotosForList,
  findCountryPhotoPages,
  findPhotosByIds,
  findPhotosPage,
  movePhotoInDB,
  updatePhotoInDB,
  upsertPhotoLandmarkInDB,
} from '../domain/photos.js';
import { PHOTO_GALLERIES } from '../utils/photoOrder.js';
import { deleteStreamVideoQuietly, refreshVideoState } from '../services/stream/videos.js';
import { pageAfter, parseShuffleSeed, shuffled } from '../utils/shuffle.js';
import { findTripAccess } from '../domain/trips.js';
import {
  badRequest,
  conflict,
  denyUnless,
  forbidden,
  handler,
  loadMap,
  loadPhoto,
  loadTrip,
  loadUploadTarget,
  notFound,
} from './helpers/travel.js';
import { countryNameOf, isKnownCountry, parseOptionalCountry } from './helpers/countries.js';
import { photoDetailView, photoListItem, visiblePhotos } from './helpers/views.js';
import { findBucketItemsOfPhoto } from '../domain/bucketList.js';
import { MINUTE_MS } from '../utils/time.js';

const D = DOMAINS.photos;
const REQUIRED_SIZES = ['THUMB', 'DISPLAY'];
const PAGE_DEFAULT = 30;
const PAGE_MAX = 60;
// The download lists (`best=1`) page further: signing is local, and a big map is many pages
const BEST_PAGE_MAX = 200;

const hasRequiredSizes = (sizes) => REQUIRED_SIZES.every((s) => sizes.includes(s));
const distinct = (list) => new Set(list).size === list.length;

// What the plan rules need about a country, for the photo writes (domain/photos.js)
const photoLimits = async (planId, countryCode, kind = 'PHOTO') => ({
  planId,
  kind,
  countryName: countryCode ? await countryNameOf(countryCode) : null,
});

// This upload takes photos only; videos go to Mux (controllers/videos.js)
const PHOTO_KINDS = ['PHOTO'];

/** -> `{ kind: 'PHOTO', durationS: null }`, or `{ status, message }` for anything else */
function parseUploadKind(body) {
  const kind = body.kind ?? 'PHOTO';
  // Videos upload to Mux instead (controllers/videos.js)
  if (kind === 'VIDEO') return { status: 400, message: VIDEO_MESSAGES.useVideoUpload };
  if (!PHOTO_KINDS.includes(kind)) return { status: 400, message: EVENT_MESSAGES.photoUploadInvalid };
  return { kind, durationS: null };
}

// Upload, step 1: presigned PUTs into the private bucket. The map's owner's plan decides:
// a locked map takes no photos (403); Economy sends a PRINT copy and no ORIGINAL, the
// paid plans an ORIGINAL (optional) and no PRINT (400); with a `countryCode` hint, a
// country that's full on the map is refused before anything is uploaded (409).

export const presignPhotoHandler = handler(D, 'Presign photo', async (req, res) => {
  const body = req.body || {};
  const tripId = body.tripId || null;
  if (tripId && !isUuid(tripId)) return notFound(req, res, D, EVENT_MESSAGES.tripNotFound);
  const { map, role } = await loadUploadTarget(req, req.params.mapId, tripId);
  if (denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound)) return undefined;
  const mapPlan = await loadMapPlan(map.id);
  if (!mapPlan) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  if (mapPlan.locked) return forbidden(req, res, D, LOCKED_MAP_MESSAGE);

  const upload = parseUploadKind(body);
  if (upload.status) return sendMessageResponse(res, upload.status, upload.message);
  const { kind } = upload;

  const files = Array.isArray(body.files) ? body.files : [];
  const sizes = files.map((f) => f?.size);
  if (!files.length || files.length > PHOTO_SIZES.length || !distinct(sizes)) {
    return badRequest(req, res, D, EVENT_MESSAGES.photoUploadInvalid);
  }
  if (!hasRequiredSizes(sizes)) return badRequest(req, res, D, EVENT_MESSAGES.photoSizesRequired);
  for (const file of files) {
    if (!PHOTO_SIZES.includes(file.size)) return badRequest(req, res, D, EVENT_MESSAGES.photoUploadInvalid);
    if (!PHOTO_CONTENT_TYPES[file.size].includes(file.contentType)) {
      return badRequest(req, res, D, EVENT_MESSAGES.photoTypeInvalid);
    }
    // The declared size is signed into the upload URL, so the PUT must be exactly this big
    if (!Number.isSafeInteger(file.bytes) || file.bytes <= 0) {
      return badRequest(req, res, D, EVENT_MESSAGES.photoUploadInvalid);
    }
    if (file.bytes > PHOTO_MAX_BYTES[file.size]) return sendMessageResponse(res, 413, EVENT_MESSAGES.photoTooLarge);
  }
  const sizeProblem = checkPhotoSizesForPlan(sizes, mapPlan.plan);
  if (sizeProblem) return badRequest(req, res, D, sizeProblem);

  // The country the uploader expects (confirm checks again with the final one)
  const hint = await parseOptionalCountry(body.countryCode);
  if (!hint.ok) return badRequest(req, res, D, EVENT_MESSAGES.countryNotFound);
  if (hint.value) {
    // As the map keeps it: a UK nation is the UK on a map that doesn't split it
    const place = placeOnMap(hint.value, map.splitUk);
    const count = await countPhotosInCountry(map.id, place, undefined, kind);
    const full = checkCountryCap({ count, ...(await photoLimits(mapPlan.plan, place, kind)) });
    if (full) return conflict(req, res, D, full, countryCapDetails({ count, planId: mapPlan.plan, kind }));
  }

  // At most UNCONFIRMED_UPLOAD_LIMIT.photo files presigned and never saved, per user (429)
  await assertPhotoUploadsUnderCap(req.user.id, files.length);

  const photoId = crypto.randomUUID();
  const uploads = [];
  for (const file of files) {
    const key = buildPhotoKey({ mapId: map.id, photoId, size: file.size, contentType: file.contentType });
    const { url, expiresIn } = await presignPhotoUpload({
      key,
      contentType: file.contentType,
      bytes: file.bytes,
      userId: req.user.id,
    });
    uploads.push({
      size: file.size,
      key,
      url,
      method: 'PUT',
      headers: { 'Content-Type': file.contentType },
      bytes: file.bytes,
      expiresIn,
    });
  }
  return sendDataResponse(res, 200, { photoId, uploads });
});

// Before an upload (2 Jan 2027, the browser test run's finding 33: the scan uploaded photos that
// were on the map already): which of the chosen files' hashes (utils/contentHash.js) are on the
// map, so the uploader can set those aside and ask once. Whoever can add photos here may ask: a map
// editor about the whole map, a trip-only editor (`tripId`) about that trip's photos alone. Only the
// hashes sent come back, never the map's own, so a viewer (403) or a stranger (404) learns nothing.
// Part of adding photos, so the route wants a verified email first (as the presign); it writes
// nothing, so no event is logged for it.
export const findPhotoDuplicatesHandler = handler(D, 'Check photo duplicates', async (req, res) => {
  const body = req.body || {};
  const tripId = body.tripId || null;
  if (tripId && !isUuid(tripId)) return notFound(req, res, D, EVENT_MESSAGES.tripNotFound);
  const { map, role } = await loadUploadTarget(req, req.params.mapId, tripId);
  if (denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound)) return undefined;

  const parsed = parseContentHashes(body.hashes);
  if (parsed.error) return badRequest(req, res, D, EVENT_MESSAGES[parsed.error]);
  const wholeMap = canEdit(mapRoleFor(map, req.user.id, map.members?.[0]));
  const hashes = await findPhotoHashesOnMap({ mapId: map.id, tripId: wholeMap ? null : tripId, hashes: parsed.hashes });
  return sendDataResponse(res, 200, { hashes });
});

// Upload, step 3: check what arrived in R2, then save the photo

/**
 * Checks every uploaded file; returns `{ variants }` or `{ status, message }`. A photo
 * must be saved within PHOTO_SAVE_WINDOW_MINUTES of its presign: after an hour the
 * daily clean-up may delete its files, so it never deletes a photo being saved.
 */
async function checkUploadedFiles({ mapId, photoId, variants, userId }) {
  const folder = photoKeyFolder({ mapId, photoId });
  const keys = variants.map((v) => v.key);
  const items = await findMediaItemsByKeys(keys);
  const itemByKey = new Map(items.map((item) => [item.key, item]));
  const presignedSince = Date.now() - PHOTO_SAVE_WINDOW_MINUTES * MINUTE_MS;

  const checked = [];
  for (const variant of variants) {
    const item = itemByKey.get(variant.key);
    const keyFits =
      typeof variant.key === 'string' && variant.key.startsWith(`${folder}${String(variant.size).toLowerCase()}-`);
    if (!keyFits || !item || item.resource !== 'photo' || item.ownerId !== userId) {
      return { status: 400, message: EVENT_MESSAGES.photoUploadInvalid };
    }
    if (new Date(item.createdAt).getTime() < presignedSince) {
      return { status: 400, message: EVENT_MESSAGES.photoUploadExpired };
    }
    const stored = await headPrivateObject(variant.key);
    if (!stored) return { status: 400, message: EVENT_MESSAGES.photoUploadInvalid };
    if (stored.bytes > PHOTO_MAX_BYTES[variant.size]) return { status: 413, message: EVENT_MESSAGES.photoTooLarge };
    if (!PHOTO_CONTENT_TYPES[variant.size].includes(stored.contentType)) {
      return { status: 400, message: EVENT_MESSAGES.photoTypeInvalid };
    }
    checked.push({
      size: variant.size,
      mediaId: item.id,
      bytes: stored.bytes,
      contentType: stored.contentType,
      width: variant.width,
      height: variant.height,
    });
  }
  return { variants: checked };
}

/** The keys of one photo's upload (only those in its own folder, so nothing else can be named). */
const uploadKeysOf = (mapId, photoId, variants) =>
  (Array.isArray(variants) ? variants : [])
    .map((v) => v?.key)
    .filter((k) => typeof k === 'string' && k.startsWith(photoKeyFolder({ mapId, photoId })));

// Upload, step 3 (confirm). The plan rules are checked again: a map locked meanwhile
// (403), the sizes for the owner's plan (400), and, in the save's own transaction, the
// country cap with the final country and the storage safety net (409). A refused
// upload's files are deleted.
export const createPhotoHandler = handler(D, 'Save photo', async (req, res) => {
  const body = req.body || {};
  const tripId = body.tripId || null;
  if (tripId && !isUuid(tripId)) return notFound(req, res, D, EVENT_MESSAGES.tripNotFound);
  const { map, role } = await loadUploadTarget(req, req.params.mapId, tripId);
  if (denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound)) return undefined;

  const { photoId } = body;
  if (!isUuid(photoId)) return badRequest(req, res, D, EVENT_MESSAGES.photoUploadInvalid);
  if (await findPhotoById(photoId)) return conflict(req, res, D, EVENT_MESSAGES.photoAlreadySaved);

  // Not saved, so nothing uses this photo's folder yet: its files can go. Asked again first:
  // the same upload confirmed twice at once is saved by one request, and the other may then
  // be refused at the cap, which mustn't delete the saved photo's files
  const discardUpload = async () => {
    if (await findPhotoById(photoId)) return;
    await deleteStoredObjects(uploadKeysOf(map.id, photoId, body.variants));
  };
  const mapPlan = await loadMapPlan(map.id);
  if (!mapPlan) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  if (mapPlan.locked) {
    await discardUpload();
    return forbidden(req, res, D, LOCKED_MAP_MESSAGE);
  }

  const upload = parseUploadKind(body);
  if (upload.status) {
    await discardUpload();
    return sendMessageResponse(res, upload.status, upload.message);
  }
  const { kind, durationS } = upload;

  const variants = Array.isArray(body.variants) ? body.variants : [];
  const sizes = variants.map((v) => v?.size);
  if (
    !variants.length ||
    !distinct(sizes) ||
    !sizes.every((s) => PHOTO_SIZES.includes(s)) ||
    !variants.every((v) => isPixelSize(v.width) && isPixelSize(v.height))
  ) {
    return badRequest(req, res, D, EVENT_MESSAGES.photoUploadInvalid);
  }
  if (!hasRequiredSizes(sizes)) return badRequest(req, res, D, EVENT_MESSAGES.photoSizesRequired);
  const sizeProblem = checkPhotoSizesForPlan(sizes, mapPlan.plan);
  if (sizeProblem) return badRequest(req, res, D, sizeProblem);
  if (!isPixelSize(body.width) || !isPixelSize(body.height)) {
    return badRequest(req, res, D, EVENT_MESSAGES.photoUploadInvalid);
  }

  // Version 1 keeps no position for a video: the uploader chooses its country
  const position = kind === 'VIDEO' ? parsePosition(null, null) : parsePosition(body.latitude, body.longitude);
  if (!position.ok) return badRequest(req, res, D, EVENT_MESSAGES.photoPositionInvalid);
  const takenAt = parseDateTime(body.takenAt);
  if (!takenAt.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidDate);
  // The uploader's chosen country: used when there's no GPS, or when the GPS position
  // isn't in any country (a photo taken at sea)
  const chosenCountry = await parseOptionalCountry(body.countryCode);
  if (!chosenCountry.ok) return badRequest(req, res, D, EVENT_MESSAGES.countryNotFound);
  // An imported photo's source (docs/API.md "Importing from Polarsteps"): unique on the map
  const imported = parseImportKey(body.importedFrom, 'photo');
  if (!imported.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidImportKey);
  // The file's SHA-256 from the browser, kept so the same file chosen again is noticed (2 Jan 2027,
  // finding 33; utils/contentHash.js)
  const contentHash = parseContentHash(body.contentHash);
  if (!contentHash.ok) return badRequest(req, res, D, EVENT_MESSAGES.photoUploadInvalid);

  const checked = await checkUploadedFiles({ mapId: map.id, photoId, variants, userId: req.user.id });
  if (checked.status) {
    // Nothing from a failed upload is kept
    await discardUpload();
    return sendMessageResponse(res, checked.status, checked.message);
  }

  const hasGps = position.latitude !== null;
  // On a map that splits the UK, a position in the UK is in its nation (utils/ukNations.js);
  // a chosen country is kept as the map keeps places
  const gpsCountry = hasGps ? countryAtPosition(position.latitude, position.longitude) : null;
  const gpsPlace = gpsCountry === UK && map.splitUk ? (ukNationAt(position.latitude, position.longitude) ?? UK) : gpsCountry;
  const countryCode = gpsPlace ?? (chosenCountry.value ? placeOnMap(chosenCountry.value, map.splitUk) : null);
  const landmarkMatches = hasGps
    ? matchLandmarks(position, await findLandmarksInBox(boundingBox(position.latitude, position.longitude)))
    : [];

  let saved;
  try {
    saved = await createPhotoInDB({
      photo: {
        id: photoId,
        mapId: map.id,
        ...(imported.value ? { importedFrom: imported.value } : {}),
        ...(contentHash.value ? { contentHash: contentHash.value } : {}),
        uploaderId: req.user.id,
        tripId,
        kind,
        durationS,
        countryCode,
        caption: sanitizeText(body.caption, { maxLength: CAPTION_MAX }),
        takenAt: takenAt.value ?? null,
        latitude: position.latitude,
        longitude: position.longitude,
        width: body.width,
        height: body.height,
      },
      variants: checked.variants,
      landmarkMatches,
      // The country cap with the final country (the video cap for a video), and the storage safety net
      limits: await photoLimits(mapPlan.plan, countryCode, kind),
      // Its country's first visit, the day it was taken where that's earlier (the browser sends the
      // day as the camera wrote it, `takenOn`; utils/photoDay.js; 22 Dec 2026)
      firstVisitDay: photoDay({ takenOn: body.takenOn, takenAt: takenAt.value ?? null }),
    });
  } catch (err) {
    // Imported before (its key is on the map already): this upload's files go
    if (err?.code !== 'P2002' || !imported.value) throw err;
    await discardUpload();
    return conflict(req, res, D, EVENT_MESSAGES.photoAlreadyImported);
  }
  if (saved.refused) {
    await discardUpload();
    return conflict(req, res, D, saved.refused, saved.limit);
  }
  logEvent(createPhotoEvent({ user: req.user, action: 'Create Success', id: photoId, detail: `map=${map.id} kind=${kind}`, statusCode: 201 }));
  // `newPlace`: the place this photo made visited, for the map's celebration (22 Dec 2026)
  return sendDataResponse(res, 201, { photo: await photoDetailView(await findPhotoDetail(photoId), role), newPlace: saved.newPlace ?? null });
});

// Lists

// The slideshows' orders (docs/API.md, "Slideshows"): `taken` plays oldest taken first,
// `shuffle` a shuffled order fixed by `seed` (the same seed pages the same order); `recent` is
// the photo album's "By date taken", newest taken first (docs/API.md "Photo folders"), and
// `firstAdded` its sort's oldest upload first (17 Dec 2026, the user's redesign)
const PHOTO_ORDERS = ['gallery', 'taken', 'shuffle', 'recent', 'firstAdded'];
const isTrue = (value) => value === '1' || value === 'true';

const isFlag = (value) => value === undefined || isTrue(value) || value === '0' || value === 'false';

/**
 * Shared by the map list and the share-code list. `unplaced=1` lists only the photos
 * with no country (it can't be combined with `country`); `landmark=<id>` only those
 * confirmed as that landmark, in any country (the passport's stamp photo picker).
 * `order` and `display=1` are for the slideshows (docs/API.md, "Slideshows"), and so are
 * `shotFrom` and `shotTo` (days, `shotTo` not included: the photos shot between them, by their
 * `shotAt`; 8 Dec 2026, the New Year's and the birthday's looks back). `tripId=none` keeps the map's
 * photos on no trip (15 Dec 2026, the photo album's "Not on a trip" folder). `tag`, `q`,
 * `momentKind` and `oneShot` are the album's search (docs/API.md "Photo tags and search"). `best=1`
 * (editors only: `{ forbidden }` below) adds each photo's best copy for "Print or
 * download" (docs/API.md, "Downloads").
 */
export async function photoPage({ query, mapId, tripId, role, allowBest = true }) {
  if (!isFlag(query.best)) return { error: EVENT_MESSAGES.malformedData };
  const withBest = isTrue(query.best);
  // The best copy is the original or print copy, which only editors may download, and
  // never through a share link (`allowBest: false`), whoever opens it
  if (withBest && (!allowBest || !canEdit(role))) return { forbidden: true };
  const country = query.country;
  const unplaced = query.unplaced === '1' || query.unplaced === 'true';
  if (query.unplaced !== undefined && !unplaced && query.unplaced !== '0' && query.unplaced !== 'false') {
    return { error: EVENT_MESSAGES.malformedData };
  }
  if (unplaced && country !== undefined) return { error: EVENT_MESSAGES.malformedData };
  if (country !== undefined && !(await isKnownCountry(country))) return { error: EVENT_MESSAGES.countryNotFound };
  // `none`: the photos on no trip, never on a trip's own list (it has a trip)
  const noTrip = !tripId && query.tripId === 'none';
  const filterTrip = tripId ?? (noTrip ? undefined : query.tripId);
  if (filterTrip !== undefined && !isUuid(filterTrip)) return { error: EVENT_MESSAGES.tripNotFound };
  const landmarkId = query.landmark;
  if (landmarkId !== undefined && !isUuid(landmarkId)) return { error: EVENT_MESSAGES.landmarkNotFound };
  if (query.cursor !== undefined && !isUuid(query.cursor)) return { error: EVENT_MESSAGES.malformedData };
  const limit = clampInt(query.limit, { min: 1, max: withBest ? BEST_PAGE_MAX : PAGE_MAX, fallback: PAGE_DEFAULT });
  const order = query.order ?? 'gallery';
  if (!PHOTO_ORDERS.includes(order)) return { error: EVENT_MESSAGES.malformedData };
  const seed = order === 'shuffle' ? parseShuffleSeed(query.seed) : null;
  if (order === 'shuffle' && seed === null) return { error: EVENT_MESSAGES.malformedData };
  if (!isFlag(query.display)) return { error: EVENT_MESSAGES.malformedData };
  // The download list has no use for the DISPLAY copy
  const withDisplay = isTrue(query.display) && !withBest;
  const mark = (p) => (withBest ? { ...p, withBest: true } : withDisplay ? { ...p, withDisplay: true } : p);
  const shotFrom = parseDateOnly(query.shotFrom);
  const shotTo = parseDateOnly(query.shotTo);
  if (!shotFrom.ok || !shotTo.ok) return { error: EVENT_MESSAGES.invalidDate };
  // The search's (docs/API.md "Photo tags and search"): a tag by any of its spellings here
  const search = parsePhotoSearchFilters(query);
  if (!search.ok) return { error: EVENT_MESSAGES.malformedData };
  const { tag, q, momentKind, oneShot } = search.value;
  const tagSpellings = tag ? await findTagSpellings({ mapId, tripId }, tag) : null;

  const filters = {
    mapId,
    tripId: filterTrip,
    noTrip,
    countryCode: country,
    unplaced,
    landmarkId,
    shotFrom: shotFrom.value ?? null,
    shotTo: shotTo.value ?? null,
    tagSpellings,
    q: q ?? null,
    momentKind: momentKind ?? null,
    oneShot: oneShot ?? null,
    includeHidden: canEdit(role),
  };
  let page;
  let nextCursor;
  // The first page says how many the whole list holds (the photo viewer's "6 of 37")
  let total;
  if (order === 'shuffle') {
    // Every id in the list, shuffled the same way for the same seed, then this page of it
    const ids = shuffled(await findPhotoIdsForList(filters), seed);
    const slice = pageAfter(ids, query.cursor, limit);
    if (!slice) return { error: EVENT_MESSAGES.malformedData };
    page = await findPhotosByIds(slice.ids, { withDisplay, withBest });
    nextCursor = slice.more ? slice.ids[slice.ids.length - 1] : null;
    total = ids.length;
  } else {
    const [rows, counted] = await Promise.all([
      findPhotosPage({
        ...filters,
        cursor: query.cursor,
        limit,
        order: order === 'taken' ? 'shot' : order === 'recent' || order === 'firstAdded' ? order : undefined,
        withDisplay,
        withBest,
      }),
      query.cursor ? null : countPhotosForList(filters),
    ]);
    page = rows.slice(0, limit);
    nextCursor = rows.length > limit ? page[page.length - 1].id : null;
    total = counted;
  }
  return {
    photos: await Promise.all(visiblePhotos(page, role).map((p) => photoListItem(mark(p), role))),
    nextCursor,
    ...(query.cursor ? {} : { total }),
  };
}

/**
 * Several countries' first pages at once, each as photoPage answers `country=<code>` (the
 * country's order, no cursor, `limit` and `display` as there): the map page's country lists
 * (controllers/countryLists.js), in two queries however many countries (findCountryPhotoPages).
 * A share link reads it too, so it never adds a best copy.
 * -> `{ pages: { [code]: { photos, nextCursor, total } } }` or `{ error }`
 */
export async function photoCountryPages({ query, codes, mapId, role }) {
  if (!codes.length) return { pages: {} };
  for (const code of codes) {
    if (!(await isKnownCountry(code))) return { error: EVENT_MESSAGES.countryNotFound };
  }
  if (!isFlag(query.display)) return { error: EVENT_MESSAGES.malformedData };
  const limit = clampInt(query.limit, { min: 1, max: PAGE_MAX, fallback: PAGE_DEFAULT });
  const withDisplay = isTrue(query.display);
  const found = await findCountryPhotoPages({ mapId, countryCodes: codes, includeHidden: canEdit(role), limit, withDisplay });
  const pages = {};
  for (const code of codes) {
    const { rows = [], total = 0 } = found.get(code) ?? {};
    const page = rows.slice(0, limit);
    pages[code] = {
      photos: await Promise.all(visiblePhotos(page, role).map((p) => photoListItem(withDisplay ? { ...p, withDisplay: true } : p, role))),
      nextCursor: rows.length > limit ? page[page.length - 1].id : null,
      total,
    };
  }
  return { pages };
}

/** Answer a photoPage result that failed: 403 for `best=1` below editor, else 400. */
export function replyPhotoPageError(req, res, result) {
  if (result.forbidden) return forbidden(req, res, D);
  return badRequest(req, res, D, result.error);
}

export const getMapPhotosHandler = handler(D, 'Get map photos', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  const result = await photoPage({ query: req.query || {}, mapId: map.id, role });
  if (result.error || result.forbidden) return replyPhotoPageError(req, res, result);
  return sendDataResponse(res, 200, result);
});

// Trip-only members reach a trip's photos here (they can't list the map)
export const getTripPhotosHandler = handler(D, 'Get trip photos', async (req, res) => {
  const { trip, role } = await loadTrip(req, req.params.tripId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.tripNotFound);
  const result = await photoPage({ query: req.query || {}, mapId: trip.mapId, tripId: trip.id, role });
  if (result.error || result.forbidden) return replyPhotoPageError(req, res, result);
  return sendDataResponse(res, 200, result);
});

// One photo

/**
 * The bucket list items a photo is a photo of (docs/API.md "Bucket list"), for anyone on the map
 * (`mapRole`; a share link of the map's gives VIEWER): the list is the map's, so never a trip-only
 * member's or a trip link's (null); a hidden tick's for editors only. -> `[{ id, title }]`, list order
 */
export async function photoBucketItems(photoId, mapRole) {
  if (!canView(mapRole)) return [];
  return (await findBucketItemsOfPhoto(photoId)).filter((item) => !item.hidden || canEdit(mapRole)).map((item) => ({ id: item.id, title: item.title }));
}

export const getPhotoHandler = handler(D, 'Get photo', async (req, res) => {
  const { photo, mapRole, role } = await loadPhoto(req, req.params.photoId);
  if (!canSeePhoto(role, photo)) return notFound(req, res, D, EVENT_MESSAGES.photoNotFound);
  // A video still converting (only editors see one): ask Mux, in case its notice is late
  if (photo.kind === 'VIDEO' && photo.videoState === 'PROCESSING') await refreshVideoState(photo);
  const view = await photoDetailView(await findPhotoDetail(photo.id), role);
  // The bucket list items it's a photo of
  view.bucketItems = await photoBucketItems(photo.id, mapRole);
  return sendDataResponse(res, 200, { photo: view });
});

// Every field PATCH /photos/:photoId reads (`takenOn` only goes with `countryCode` or `takenAt`):
// a change naming none of them is refused (utils/changeBody.js)
const PHOTO_CHANGE_FIELDS = ['caption', 'tags', 'countryCode', 'takenAt', 'hidden', 'tripId'];

export const updatePhotoHandler = handler(D, 'Update photo', async (req, res) => {
  const { photo, mapRole, role } = await loadPhoto(req, req.params.photoId);
  if (!canSeePhoto(role, photo)) return notFound(req, res, D, EVENT_MESSAGES.photoNotFound);
  if (!canEdit(role)) return forbidden(req, res, D);

  if (!namesAnyField(req.body, PHOTO_CHANGE_FIELDS)) return badRequest(req, res, D, EVENT_MESSAGES.nothingToChange);
  const body = req.body;
  const data = {};
  if (!isTextValue(body.caption)) return badRequest(req, res, D, EVENT_MESSAGES.malformedData);
  if (body.caption !== undefined) data.caption = sanitizeText(body.caption, { maxLength: CAPTION_MAX });
  // Its tags, the whole list (utils/photoTags.js; 15 Dec 2026)
  if (body.tags !== undefined) {
    const tags = parsePhotoTags(body.tags);
    if (!tags.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidPhotoTags);
    data.tags = tags.value;
  }
  if (body.countryCode !== undefined) {
    const country = await parseOptionalCountry(body.countryCode);
    if (!country.ok) return badRequest(req, res, D, EVENT_MESSAGES.countryNotFound);
    data.countryCode = country.value ? placeOnMap(country.value, photo.map.splitUk) : country.value;
    // Placed by hand: the nation it was in before the UK split was turned off no longer applies
    if (data.countryCode !== photo.countryCode) data.ukNation = null;
  }
  if (body.takenAt !== undefined) {
    const takenAt = parseDateTime(body.takenAt);
    if (!takenAt.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidDate);
    data.takenAt = takenAt.value;
  }
  if (body.hidden !== undefined) {
    if (typeof body.hidden !== 'boolean') return badRequest(req, res, D, EVENT_MESSAGES.malformedData);
    data.hidden = body.hidden;
  }
  if (body.tripId !== undefined) {
    // Moving between trips needs the map: a trip-only editor would lose the photo
    if (!canEdit(mapRole)) return forbidden(req, res, D);
    if (body.tripId === null) data.tripId = null;
    else {
      const trip = isUuid(body.tripId) ? await findTripAccess(body.tripId, null) : null;
      if (!trip || trip.mapId !== photo.mapId) return badRequest(req, res, D, EVENT_MESSAGES.tripNotFound);
      data.tripId = trip.id;
    }
  }

  let newPlace = null;
  if (Object.keys(data).length) {
    // A photo taken there proves a visit, as it does at upload: a new country is
    // marked visited in the same transaction (a trip-only editor's too: the visit
    // carries its source). A country that's full on the map takes no more (409).
    let limits = null;
    // (Moving one out of every country counts too: the ones with no country have a cap)
    if (data.countryCode !== undefined && data.countryCode !== photo.countryCode) {
      const mapPlan = await loadMapPlan(photo.mapId);
      limits = await photoLimits(mapPlan?.plan ?? 'FREE', data.countryCode, photo.kind ?? 'PHOTO');
    }
    // The day it was taken dates its country's first visit, when it comes to a country or its date
    // changes (as at upload; `takenOn` the browser's day for it, utils/photoDay.js)
    const newCountry = Boolean(data.countryCode) && data.countryCode !== photo.countryCode;
    const newDate = data.takenAt !== undefined && data.takenAt !== null;
    const firstVisitDay = newCountry || newDate ? photoDay({ takenOn: body.takenOn, takenAt: data.takenAt !== undefined ? data.takenAt : photo.takenAt }) : null;
    const updated = await updatePhotoInDB(photo.id, data, { limits, firstVisitDay });
    if (updated?.refused) return conflict(req, res, D, updated.refused, updated.limit);
    newPlace = updated?.newPlace ?? null;
    logEvent(createPhotoEvent({ user: req.user, action: 'Update Success', id: photo.id, detail: Object.keys(data).join(',') }));
  }
  return sendDataResponse(res, 200, { photo: await photoDetailView(await findPhotoDetail(photo.id), role), newPlace });
});

// Rearranging a gallery: `{ gallery: 'country' | 'trip', afterId }` puts the photo
// straight after `afterId` there, or first when it's null. The country gallery is the
// map's (editor on the map); the trip's gallery is the trip's (a trip-only editor too).
export const movePhotoHandler = handler(D, 'Move photo', async (req, res) => {
  const { photo, mapRole, role } = await loadPhoto(req, req.params.photoId);
  if (!canSeePhoto(role, photo)) return notFound(req, res, D, EVENT_MESSAGES.photoNotFound);

  const body = req.body || {};
  const { gallery } = body;
  if (!PHOTO_GALLERIES.includes(gallery) || (gallery === 'trip' && !photo.tripId)) {
    return badRequest(req, res, D, EVENT_MESSAGES.photoGalleryInvalid);
  }
  if (!canEdit(gallery === 'trip' ? role : mapRole)) return forbidden(req, res, D);
  const afterId = body.afterId ?? null;
  if (afterId !== null && (!isUuid(afterId) || afterId === photo.id)) {
    return badRequest(req, res, D, EVENT_MESSAGES.malformedData);
  }

  const result = await movePhotoInDB({ photo, gallery, afterId });
  if (result.targetGone) return conflict(req, res, D, EVENT_MESSAGES.photoMoveTargetGone);
  logEvent(createPhotoEvent({ user: req.user, action: 'Move Success', id: photo.id, detail: `gallery=${gallery}` }));
  return sendDataResponse(res, 200, { message: 'Photo moved.' });
});

export const deletePhotoHandler = handler(D, 'Delete photo', async (req, res) => {
  const { photo, role } = await loadPhoto(req, req.params.photoId);
  if (!canSeePhoto(role, photo)) return notFound(req, res, D, EVENT_MESSAGES.photoNotFound);
  if (!canEdit(role)) return forbidden(req, res, D);

  // Rows first: a file still referenced by a PhotoVariant can't be removed. A video's file
  // is in Mux (a failed delete there is left for the daily clean-up).
  const keys = await findPhotoFileKeys(photo.id);
  await deletePhotoInDB(photo.id);
  await deleteStoredObjects(keys);
  if (photo.streamUid) await deleteStreamVideoQuietly(photo.streamUid);
  logEvent(createPhotoEvent({ user: req.user, action: 'Delete Success', id: photo.id }));
  return sendDataResponse(res, 200, { message: 'Photo deleted.' });
});

// Landmark matches

async function loadEditablePhoto(req, res) {
  const { photo, role } = await loadPhoto(req, req.params.photoId);
  if (!canSeePhoto(role, photo)) {
    notFound(req, res, D, EVENT_MESSAGES.photoNotFound);
    return null;
  }
  if (!canEdit(role)) {
    forbidden(req, res, D);
    return null;
  }
  return { photo, role };
}

export const addPhotoLandmarkHandler = handler(D, 'Add photo landmark', async (req, res) => {
  const loaded = await loadEditablePhoto(req, res);
  if (!loaded) return undefined;
  if (loaded.photo.kind === 'VIDEO') return badRequest(req, res, D, VIDEO_MESSAGES.landmark);
  const { landmarkId } = req.body || {};
  if (!isUuid(landmarkId) || !(await findLandmarkById(landmarkId))) {
    return badRequest(req, res, D, EVENT_MESSAGES.landmarkNotFound);
  }
  await upsertPhotoLandmarkInDB(loaded.photo, landmarkId);
  logEvent(createPhotoEvent({ user: req.user, action: 'Landmark Add Success', id: loaded.photo.id, detail: `landmark=${landmarkId}`, statusCode: 201 }));
  return sendDataResponse(res, 201, { photo: await photoDetailView(await findPhotoDetail(loaded.photo.id), loaded.role) });
});

export const confirmPhotoLandmarkHandler = handler(D, 'Confirm photo landmark', async (req, res) => {
  const loaded = await loadEditablePhoto(req, res);
  if (!loaded) return undefined;
  if ((req.body || {}).confirmed !== true) return badRequest(req, res, D, EVENT_MESSAGES.malformedData);
  const result = await confirmPhotoLandmarkInDB(loaded.photo.id, req.params.landmarkId);
  if (!result.count) return notFound(req, res, D, EVENT_MESSAGES.landmarkNotFound);
  logEvent(createPhotoEvent({ user: req.user, action: 'Landmark Confirm Success', id: loaded.photo.id, detail: `landmark=${req.params.landmarkId}` }));
  return sendDataResponse(res, 200, { photo: await photoDetailView(await findPhotoDetail(loaded.photo.id), loaded.role) });
});

export const removePhotoLandmarkHandler = handler(D, 'Remove photo landmark', async (req, res) => {
  const loaded = await loadEditablePhoto(req, res);
  if (!loaded) return undefined;
  const result = await deletePhotoLandmarkInDB(loaded.photo.id, req.params.landmarkId);
  if (!result.count) return notFound(req, res, D, EVENT_MESSAGES.landmarkNotFound);
  logEvent(createPhotoEvent({ user: req.user, action: 'Landmark Remove Success', id: loaded.photo.id, detail: `landmark=${req.params.landmarkId}` }));
  return sendDataResponse(res, 200, { photo: await photoDetailView(await findPhotoDetail(loaded.photo.id), loaded.role) });
});
