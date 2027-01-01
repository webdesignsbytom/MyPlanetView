// The passport, badges and goals (docs/API.md, "Passport", "Badges and goals"). Reads are
// for anyone who can view the map; the owner and editors also award badges and goals as
// they load. Choosing a stamp's photo and changing goals needs editor on the map.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createMapEvent } from '../event/travelUtils.js';
import { canEdit, canView, roleAsAsked } from '../utils/access.js';
import { isUuid } from '../utils/travelValidation.js';
import { GOALS_PER_MAP, changesWhatsAsked, parseGoalInput } from '../utils/goals.js';
import { buildPassport, passportTravellerView, travellingSinceByTraveller } from '../services/travel/passport.js';
import { mapBadges, mapGoals, oneGoalView } from '../services/travel/achievements.js';
import { mapBadgeStories, mapBadgeStory } from '../services/travel/badgeStories.js';
import {
  deleteLandmarkCover,
  findConfirmedMatch,
  findPassportTraveller,
  findPortraitCandidate,
  findPortraitUpload,
  findTravellerPortrait,
  updateTravellerPassportInDB,
  upsertLandmarkCover,
} from '../domain/passport.js';
import {
  PORTRAIT_PICTURE_MAX_BYTES,
  PORTRAIT_PICTURE_SAVE_WINDOW_MINUTES,
  PORTRAIT_PICTURE_TYPES,
  PORTRAIT_PICTURE_UNSAVED_LIMIT,
  checkPortraitPicture,
  parsePortrait,
  parseSignature,
} from '../utils/travellerPassport.js';
import {
  buildPortraitPictureKey,
  deleteStoredObjects,
  headPrivateObject,
  portraitPictureFolder,
  presignPortraitPicture,
} from '../services/s3/mediaService.js';
import { createGoalInDB, deleteGoalInDB, findGoal, updateGoalInDB } from '../domain/achievements.js';
import { continentsByCode } from './helpers/countries.js';
import { badRequest, conflict, forbidden, handler, loadMap, notFound } from './helpers/travel.js';
import { MINUTE_MS } from '../utils/time.js';
import { namesAnyField } from '../utils/changeBody.js';

// Every field this change reads: a change naming none of them is refused (utils/changeBody.js)
const GOAL_CHANGE_FIELDS = ['kind', 'title', 'target', 'countryCodes', 'region', 'deadline'];

const D = DOMAINS.maps;

/** `{ map, role }` for a map the caller can open, else a 404 is sent and null returned. */
async function viewableMap(req, res) {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) {
    notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
    return null;
  }
  return { map, role };
}

/** The same for an editor: 404 without a role, 403 below editor (a pet's routes too: controllers/pets.js). */
export async function editableMap(req, res) {
  const loaded = await viewableMap(req, res);
  if (!loaded) return null;
  if (!canEdit(loaded.role)) {
    forbidden(req, res, D);
    return null;
  }
  return loaded;
}

// Passport

/** `?traveller=<id>` for one traveller's travel badges; anything that can't be an id finds no one. */
export const travellerOption = (req) => {
  const id = req.query?.traveller;
  if (id === undefined || id === '') return {};
  return { travellerId: typeof id === 'string' && isUuid(id) ? id : '00000000-0000-4000-8000-000000000000' };
};

export const getPassportHandler = handler(D, 'Get passport', async (req, res) => {
  const loaded = await viewableMap(req, res);
  if (!loaded) return undefined;
  // One passport per map, everyone in it (29 Nov 2026: each traveller's own went). `?as=viewer`
  // (job 8: the passport video): as a viewer sees it, hidden photos neither stamping nor counting
  const passport = await buildPassport(loaded.map.id, roleAsAsked(loaded.role, req.query?.as));
  if (!passport) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  return sendDataResponse(res, 200, { passport });
});

// `{ photoId }`: the photo a stamp shows (one of the landmark's confirmed photos on this map)
export const setStampPhotoHandler = handler(D, 'Set stamp photo', async (req, res) => {
  const loaded = await editableMap(req, res);
  if (!loaded) return undefined;
  const { landmarkId } = req.params;
  const { photoId } = req.body || {};
  if (!isUuid(landmarkId) || !isUuid(photoId) || !(await findConfirmedMatch(loaded.map.id, photoId, landmarkId))) {
    return badRequest(req, res, D, EVENT_MESSAGES.stampPhotoInvalid);
  }
  const cover = await upsertLandmarkCover(loaded.map.id, landmarkId, photoId);
  logEvent(createMapEvent({ user: req.user, action: 'Stamp Photo Success', id: loaded.map.id, detail: `landmark=${landmarkId}` }));
  return sendDataResponse(res, 200, { cover });
});

// Back to the landmark's earliest photo
export const clearStampPhotoHandler = handler(D, 'Clear stamp photo', async (req, res) => {
  const loaded = await editableMap(req, res);
  if (!loaded) return undefined;
  const { landmarkId } = req.params;
  if (!isUuid(landmarkId)) return notFound(req, res, D, EVENT_MESSAGES.landmarkNotFound);
  await deleteLandmarkCover(loaded.map.id, landmarkId);
  logEvent(createMapEvent({ user: req.user, action: 'Stamp Photo Clear Success', id: loaded.map.id, detail: `landmark=${landmarkId}` }));
  return sendDataResponse(res, 200, { message: 'The stamp shows its first photo again.' });
});

// Badges

/** `{ map }` for an editor of the map with the traveller on it; otherwise the reply is sent. */
async function editableTraveller(req, res) {
  const loaded = await editableMap(req, res);
  if (!loaded) return null;
  const { travellerId } = req.params;
  if (!isUuid(travellerId) || !(await findPassportTraveller(loaded.map.id, travellerId))) {
    notFound(req, res, D, EVENT_MESSAGES.travellerNotFound);
    return null;
  }
  return loaded;
}

// A passport photo uploaded for the traveller alone (11 Dec 2026, the user's wish: "i should also
// be allowed to upload one"; docs/API.md "Passport"): the browser draws it again (at most 1,600
// pixels) and sends it straight to the private bucket, then saves it with the PATCH below.
// POST /maps/:mapId/travellers/:travellerId/passport/photo/presign { contentType, bytes }
// -> { key, upload }. The map's editors, verified.
export const presignTravellerPortraitHandler = handler(D, 'Presign passport photo', async (req, res) => {
  const loaded = await editableTraveller(req, res);
  if (!loaded) return undefined;
  return presignPortraitFor(req, res, loaded.map);
});

/**
 * The presigned upload of a passport photo for one of `map`'s travellers or pets (a pet's:
 * controllers/pets.js), a web image of PORTRAIT_PICTURE_MAX_BYTES at most, into the map's
 * portraits folder. -> the reply sent
 */
export async function presignPortraitFor(req, res, map) {
  const { contentType, bytes } = req.body || {};
  const problem = checkPortraitPicture({ contentType, bytes });
  if (problem === 'portraitPictureTooLarge') return sendMessageResponse(res, 413, EVENT_MESSAGES[problem]);
  if (problem) return badRequest(req, res, D, EVENT_MESSAGES[problem]);
  const key = buildPortraitPictureKey({ mapId: map.id, contentType });
  const { url, expiresIn } = await presignPortraitPicture({ key, contentType, bytes, userId: req.user.id, limit: PORTRAIT_PICTURE_UNSAVED_LIMIT });
  return sendDataResponse(res, 200, { key, upload: { url, method: 'PUT', headers: { 'Content-Type': contentType }, bytes, expiresIn } });
}

/**
 * An uploaded passport photo, checked as a design's picture is: the caller's own upload of a
 * passport photo for this map, not used by another traveller or a pet, saved in time, and in
 * the bucket at a size and type allowed (a wrong one is deleted). -> `{ picture }`, or `{ reply }` sent
 */
async function checkedPortraitUpload(req, res, map, key) {
  const invalid = () => ({ reply: badRequest(req, res, D, EVENT_MESSAGES.portraitPictureInvalid) });
  if (!key.startsWith(`${portraitPictureFolder(map.id)}face-`)) return invalid();
  const item = await findPortraitUpload(key);
  if (!item || item.resource !== 'portrait' || item.ownerId !== req.user.id || item.usedAsPortrait || item.usedAsPetPortrait) return invalid();
  if (Date.now() - new Date(item.createdAt).getTime() > PORTRAIT_PICTURE_SAVE_WINDOW_MINUTES * MINUTE_MS) {
    return { reply: badRequest(req, res, D, EVENT_MESSAGES.portraitPictureExpired) };
  }
  const stored = await headPrivateObject(key);
  if (!stored) return invalid();
  if (stored.bytes > PORTRAIT_PICTURE_MAX_BYTES || !PORTRAIT_PICTURE_TYPES.includes(stored.contentType)) {
    await deleteStoredObjects([key]);
    return stored.bytes > PORTRAIT_PICTURE_MAX_BYTES
      ? { reply: sendMessageResponse(res, 413, EVENT_MESSAGES.portraitPictureTooLarge) }
      : { reply: badRequest(req, res, D, EVENT_MESSAGES.portraitPictureType) };
  }
  return { picture: { mediaId: item.id, bytes: stored.bytes, contentType: stored.contentType } };
}

/**
 * A passport photo change from a request's `photo`, a traveller's or a pet's (controllers/pets.js):
 * null takes it off; `current` places the one it has again, with a new crop (`hasPortrait()`
 * says whether it has one; `nothingToPlace`, the message when it hasn't); a `key`, a picture
 * uploaded for it (checkedPortraitUpload); else one of the map's photos, not a video and not
 * hidden. -> `{ data, picture }`: the row's new fields and the checked upload (or null), else `{ reply }` sent
 */
export async function portraitChange(req, res, map, input, { hasPortrait, nothingToPlace }) {
  const portrait = parsePortrait(input);
  if (portrait.error) return { reply: badRequest(req, res, D, EVENT_MESSAGES.passportPhotoInvalid) };
  if (!portrait.value) {
    return { data: { portraitPhotoId: null, portraitPictureId: null, portraitFocusX: null, portraitFocusY: null, portraitZoom: null }, picture: null };
  }
  const crop = { portraitFocusX: portrait.value.focusX, portraitFocusY: portrait.value.focusY, portraitZoom: portrait.value.zoom };
  if (portrait.value.current) {
    if (!(await hasPortrait())) return { reply: badRequest(req, res, D, nothingToPlace) };
    return { data: crop, picture: null };
  }
  if (portrait.value.key) {
    const checked = await checkedPortraitUpload(req, res, map, portrait.value.key);
    if (checked.reply) return checked;
    return { data: { portraitPictureId: checked.picture.mediaId, portraitPhotoId: null, ...crop }, picture: checked.picture };
  }
  const photo = await findPortraitCandidate(map.id, portrait.value.photoId);
  if (!photo || photo.kind !== 'PHOTO' || photo.hidden) return { reply: badRequest(req, res, D, EVENT_MESSAGES.passportPhotoInvalid) };
  return { data: { portraitPhotoId: photo.id, portraitPictureId: null, ...crop }, picture: null };
}

// A traveller's passport page (25 Nov 2026, the user's wish; docs/API.md "Passport"): their
// photo, one of the map's own photos (not a video, not hidden) or one uploaded for it (11 Dec
// 2026), with its crop, or the one it has placed again (`current`), and their drawn signature;
// null takes either off. A picture uploaded for it that's replaced or taken off is deleted.
// The map's editors, verified (it's content).
// PATCH /maps/:mapId/travellers/:travellerId/passport { photo?, signature? } -> { traveller }
export const updateTravellerPassportHandler = handler(D, 'Update traveller passport', async (req, res) => {
  const loaded = await editableTraveller(req, res);
  if (!loaded) return undefined;
  const { map } = loaded;
  const { travellerId } = req.params;
  const body = req.body || {};
  const data = {};
  let picture = null;
  if (body.photo !== undefined) {
    const change = await portraitChange(req, res, map, body.photo, {
      hasPortrait: async () => {
        const has = await findTravellerPortrait(travellerId);
        return Boolean(has?.portraitPhotoId || has?.portraitPictureId);
      },
      nothingToPlace: EVENT_MESSAGES.noPortraitToPlace,
    });
    if (change.reply) return change.reply;
    Object.assign(data, change.data);
    picture = change.picture;
  }
  if (body.signature !== undefined) {
    const signature = parseSignature(body.signature);
    if (signature.error) return badRequest(req, res, D, EVENT_MESSAGES.signatureInvalid);
    data.signature = signature.value;
  }
  if (!Object.keys(data).length) return badRequest(req, res, D, EVENT_MESSAGES.malformedData);

  const { oldKey } = await updateTravellerPassportInDB(travellerId, data, { picture });
  // The row no longer points at it, so it can go (never throws; a failure is the daily clean-up's)
  if (oldKey) await deleteStoredObjects([oldKey]);
  const [row, since] = await Promise.all([findPassportTraveller(map.id, travellerId), travellingSinceByTraveller(map.id)]);
  logEvent(createMapEvent({ user: req.user, action: 'Traveller Passport Update Success', id: map.id, detail: `traveller=${travellerId}` }));
  return sendDataResponse(res, 200, { traveller: await passportTravellerView(row, { editor: true, since: since.get(travellerId) ?? null }) });
});

export const getBadgesHandler = handler(D, 'Get badges', async (req, res) => {
  const loaded = await viewableMap(req, res);
  if (!loaded) return undefined;
  return sendDataResponse(res, 200, await mapBadges(loaded.map.id, { award: canEdit(loaded.role) }));
});

/**
 * A badge's story (docs/API.md "Badges and goals"): what it counts, in order, and the one that
 * earned it, as `role` may see the map; `?traveller=<id>` for one traveller's travel badge.
 * Shared with the share link's route (controllers/shared.js). Never awards anything.
 */
export async function sendBadgeStory(req, res, domain, mapId, role) {
  const result = await mapBadgeStory(mapId, String(req.params.badgeKey), { includeHidden: canEdit(role), ...travellerOption(req) });
  if (result.badgeNotFound) return notFound(req, res, domain, EVENT_MESSAGES.badgeNotFound);
  if (result.travellerNotFound) return notFound(req, res, domain, EVENT_MESSAGES.travellerNotFound);
  return sendDataResponse(res, 200, { story: result.story });
}

export const getBadgeStoryHandler = handler(D, 'Get badge story', async (req, res) => {
  const loaded = await viewableMap(req, res);
  if (!loaded) return undefined;
  return sendBadgeStory(req, res, D, loaded.map.id, loaded.role);
});

/**
 * Every earned badge's story in one reply (8 Dec 2026, the user's wish: the map page loads them
 * behind its loading screen, so a badge's card opens at once), as `role` may see the map. Shared
 * with the share link's route. Never awards anything.
 */
export async function sendBadgeStories(res, mapId, role) {
  return sendDataResponse(res, 200, await mapBadgeStories(mapId, { includeHidden: canEdit(role) }));
}

export const getBadgeStoriesHandler = handler(D, 'Get badge stories', async (req, res) => {
  const loaded = await viewableMap(req, res);
  if (!loaded) return undefined;
  return sendBadgeStories(res, loaded.map.id, loaded.role);
});

// Goals

export const getGoalsHandler = handler(D, 'Get goals', async (req, res) => {
  const loaded = await viewableMap(req, res);
  if (!loaded) return undefined;
  return sendDataResponse(res, 200, await mapGoals(loaded.map.id, { award: canEdit(loaded.role) }));
});

const knownCodes = async () => {
  const codes = await continentsByCode();
  return (code) => codes.has(code);
};

export const createGoalHandler = handler(D, 'Create goal', async (req, res) => {
  const loaded = await editableMap(req, res);
  if (!loaded) return undefined;
  const parsed = parseGoalInput(req.body, { isKnownCode: await knownCodes() });
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES.goalInvalid);
  const goal = await createGoalInDB({ ...parsed.data, mapId: loaded.map.id, createdById: req.user.id, cap: GOALS_PER_MAP });
  if (!goal) return conflict(req, res, D, EVENT_MESSAGES.goalsFull);
  // Ids and the kind only: a goal's title is the person's own words
  logEvent(createMapEvent({ user: req.user, action: 'Goal Create Success', id: goal.id, detail: `map=${loaded.map.id} kind=${goal.kind}`, statusCode: 201 }));
  return sendDataResponse(res, 201, { goal: await oneGoalView(goal, { award: true }) });
});

/** `{ goal, role }` for a goal on a map the caller can edit; otherwise the reply is sent. */
async function editableGoal(req, res) {
  const goal = isUuid(req.params.goalId) ? await findGoal(req.params.goalId) : null;
  const { role } = goal ? await loadMap(req, goal.mapId) : { role: null };
  if (!goal || !canView(role)) {
    notFound(req, res, D, EVENT_MESSAGES.goalNotFound);
    return null;
  }
  if (!canEdit(role)) {
    forbidden(req, res, D);
    return null;
  }
  return { goal, role };
}

// A change to what's asked (target, countries, region, deadline) clears `achievedAt`: the
// goal has to be met again
export const updateGoalHandler = handler(D, 'Update goal', async (req, res) => {
  const loaded = await editableGoal(req, res);
  if (!loaded) return undefined;
  if (!namesAnyField(req.body, GOAL_CHANGE_FIELDS)) return badRequest(req, res, D, EVENT_MESSAGES.nothingToChange);
  const parsed = parseGoalInput(req.body, { existing: loaded.goal, isKnownCode: await knownCodes() });
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES.goalInvalid);
  const data = { ...parsed.data, ...(changesWhatsAsked(parsed.data) ? { achievedAt: null } : {}) };
  const goal = Object.keys(data).length ? await updateGoalInDB(loaded.goal.id, data) : loaded.goal;
  if (Object.keys(data).length) {
    logEvent(createMapEvent({ user: req.user, action: 'Goal Update Success', id: goal.id, detail: Object.keys(parsed.data).join(',') }));
  }
  return sendDataResponse(res, 200, { goal: await oneGoalView(goal, { award: true }) });
});

export const deleteGoalHandler = handler(D, 'Delete goal', async (req, res) => {
  const loaded = await editableGoal(req, res);
  if (!loaded) return undefined;
  await deleteGoalInDB(loaded.goal.id);
  logEvent(createMapEvent({ user: req.user, action: 'Goal Delete Success', id: loaded.goal.id }));
  return sendDataResponse(res, 200, { message: 'Goal deleted.' });
});
