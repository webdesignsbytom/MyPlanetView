// A map's photo tags and its photos' search (docs/API.md "Photo tags and search"; 15 Dec 2026,
// the user's wish: "a search by tag button" in the photo album, and the rest of docs/history/HISTORY.md job
// 11). Anyone who can see the map reads its tags and searches (as they see it: no hidden photo,
// nor a hidden moment's); the owner, co-owners and editors tag many photos at once, and rename or
// delete a tag across the map (a verified email, as every change to content). A photo's own tags
// change with the photo (PATCH /photos/:photoId `tags`). The share link's routes are in
// controllers/shared.js and use the views here.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createMapEvent } from '../event/travelUtils.js';
import { canEdit, canView } from '../utils/access.js';
import { cleanPhotoTag } from '../utils/photoTags.js';
import { cleanSearchText, mapTagCounts, parseTagPhotos, parseTagRename, photoSearchResults } from '../utils/photoSearch.js';
import { MOMENT_KIND_LABELS } from '../utils/constants/momentKinds.js';
import { ONE_SHOT_BY_KEY } from '../utils/constants/oneShots.js';
import { addTagToPhotosInDB, findPhotoSearchFacts, findTagSpellingCounts, removeTagInDB, renameTagInDB } from '../domain/photoTags.js';
import { badRequest, denyUnless, handler, loadMap, notFound } from './helpers/travel.js';

const D = DOMAINS.photos;

/** A map's tags as the caller sees its photos: `{ tags: [{ tag, count }] }`, most photos first. */
export async function photoTagsView({ map, role }) {
  return { tags: mapTagCounts(await findTagSpellingCounts(map.id, { includeHidden: canEdit(role) })) };
}

/** What searching a map's photos for `q` finds: `{ results: [{ kind, value, label, count }] }`. */
export async function photoSearchView({ map, role, q }) {
  const facts = await findPhotoSearchFacts(map.id, { includeHidden: canEdit(role), q });
  return {
    results: photoSearchResults(q, {
      ...facts,
      tags: mapTagCounts(facts.tags),
      moments: facts.moments.filter((row) => MOMENT_KIND_LABELS[row.kind]).map((row) => ({ ...row, label: MOMENT_KIND_LABELS[row.kind] })),
      oneShots: facts.oneShots.filter((row) => ONE_SHOT_BY_KEY.has(row.key)).map((row) => ({ ...row, name: ONE_SHOT_BY_KEY.get(row.key).name })),
    }),
  };
}

async function editableMap(req, res) {
  const { map, role } = await loadMap(req, req.params.mapId);
  return denyUnless(req, res, D, role, canEdit, EVENT_MESSAGES.mapNotFound) ? null : map;
}

// GET /maps/:mapId/tags -> { tags: [{ tag, count }] }
export const getMapTagsHandler = handler(D, 'Get photo tags', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  return sendDataResponse(res, 200, await photoTagsView({ map, role }));
});

// GET /maps/:mapId/photo-search?q= -> { results }
export const searchMapPhotosHandler = handler(D, 'Search photos', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) return notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
  const q = cleanSearchText(req.query?.q);
  if (!q) return badRequest(req, res, D, EVENT_MESSAGES.invalidPhotoSearch);
  return sendDataResponse(res, 200, await photoSearchView({ map, role, q }));
});

// POST /maps/:mapId/tags { tag, photoIds } -> { tag, tagged, already, full, missing, tags }
export const tagPhotosHandler = handler(D, 'Tag photos', async (req, res) => {
  const map = await editableMap(req, res);
  if (!map) return undefined;
  const parsed = parseTagPhotos(req.body);
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidTagPhotos);
  const result = await addTagToPhotosInDB({ mapId: map.id, ...parsed.value });
  if (result.tagged) logEvent(createMapEvent({ user: req.user, action: 'Photos Tagged', id: map.id, detail: `photos=${result.tagged}`, statusCode: 200 }));
  return sendDataResponse(res, 200, { tag: parsed.value.tag, ...result, ...(await photoTagsView({ map, role: 'EDITOR' })) });
});

// PATCH /maps/:mapId/tags { from, to } -> { tag, photos, tags }: renamed on every photo that has it
export const renameTagHandler = handler(D, 'Rename tag', async (req, res) => {
  const map = await editableMap(req, res);
  if (!map) return undefined;
  const parsed = parseTagRename(req.body);
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES.invalidTagRename);
  const photos = await renameTagInDB({ mapId: map.id, ...parsed.value });
  if (photos) logEvent(createMapEvent({ user: req.user, action: 'Tag Renamed', id: map.id, detail: `photos=${photos}`, statusCode: 200 }));
  return sendDataResponse(res, 200, { tag: parsed.value.to, photos, ...(await photoTagsView({ map, role: 'EDITOR' })) });
});

// DELETE /maps/:mapId/tags?tag= -> { photos, tags }: taken off every photo that has it
export const removeTagHandler = handler(D, 'Delete tag', async (req, res) => {
  const map = await editableMap(req, res);
  if (!map) return undefined;
  const tag = cleanPhotoTag(req.query?.tag);
  if (!tag) return badRequest(req, res, D, EVENT_MESSAGES.invalidPhotoTag);
  const photos = await removeTagInDB({ mapId: map.id, tag });
  if (photos) logEvent(createMapEvent({ user: req.user, action: 'Tag Deleted', id: map.id, detail: `photos=${photos}`, statusCode: 200 }));
  return sendDataResponse(res, 200, { photos, ...(await photoTagsView({ map, role: 'EDITOR' })) });
});
