// Mock mode only: a map's photo tags and its photos' search (docs/API.md "Photo tags and search"),
// as the server's controllers/photoTags.js: anyone who can see the map reads its tags and searches
// (as they see it); its editors tag many photos at once and rename or delete a tag across the map.
// The share link's two routes are in handlers/sharing.js.
import { deny, fail, ok, route } from '../mockAdapter';
import { getDb } from '../store';
import { atLeast, canSeePhoto, landmarkById, mapRole } from '../views';
import { cleanPhotoTag } from '@/utils/photos/photoTags';
import {
  addTagToPhotos,
  cleanSearchText,
  parseTagPhotos,
  parseTagRename,
  photoSearchView,
  photoTagsView,
  removeTag,
  renameTag,
} from '../photoSearch';

const NOT_FOUND = 'That map doesn’t exist, or it hasn’t been shared with you.';
// The server's words (utils/responses/responses.js)
export const PHOTO_SEARCH_MESSAGES = Object.freeze({
  search: 'Search for 1 to 60 characters.',
  tag: 'Give a tag of up to 30 characters.',
  tagPhotos: 'Choose 1 to 500 photos and a tag of up to 30 characters.',
  rename: 'Give the tag’s name and its new name, each up to 30 characters.',
});

const findMap = (id) => getDb().maps.find((m) => m.id === id) || null;
const seenPhotos = (map, role) => getDb().photos.filter((p) => p.mapId === map.id && canSeePhoto(p, role));

/** A map's tags as `role` sees its photos. */
export const mapTagsReply = (map, role) => photoTagsView(seenPhotos(map, role));

/** What searching a map's photos finds as `role` sees them; a 400 for words that can't be searched. */
export function mapSearchReply(map, role, q) {
  const text = cleanSearchText(q);
  if (!text) return fail(400, PHOTO_SEARCH_MESSAGES.search);
  return ok(photoSearchView(map, seenPhotos(map, role), text, { includeHidden: atLeast(role, 'EDITOR'), landmarkById }));
}

function loadMap(params, needed) {
  const map = findMap(params.mapId);
  const role = mapRole(map);
  const denied = deny(role, needed, NOT_FOUND);
  return denied ? { reply: denied } : { map, role };
}

export function registerPhotoTagRoutes() {
  route('GET', '/api/maps/:mapId/tags', ({ params }) => {
    const { map, role, reply } = loadMap(params, 'VIEWER');
    return reply ?? ok(mapTagsReply(map, role));
  });

  route('GET', '/api/maps/:mapId/photo-search', ({ params, query }) => {
    const { map, role, reply } = loadMap(params, 'VIEWER');
    return reply ?? mapSearchReply(map, role, query.q);
  });

  route('POST', '/api/maps/:mapId/tags', ({ params, body }) => {
    const { map, reply } = loadMap(params, 'EDITOR');
    if (reply) return reply;
    const parsed = parseTagPhotos(body);
    if (!parsed.ok) return fail(400, PHOTO_SEARCH_MESSAGES.tagPhotos);
    const result = addTagToPhotos(map.id, parsed.value.tag, parsed.value.photoIds);
    return ok({ tag: parsed.value.tag, ...result, ...mapTagsReply(map, 'EDITOR') });
  });

  route('PATCH', '/api/maps/:mapId/tags', ({ params, body }) => {
    const { map, reply } = loadMap(params, 'EDITOR');
    if (reply) return reply;
    const parsed = parseTagRename(body);
    if (!parsed.ok) return fail(400, PHOTO_SEARCH_MESSAGES.rename);
    const photos = renameTag(map.id, parsed.value.from, parsed.value.to);
    return ok({ tag: parsed.value.to, photos, ...mapTagsReply(map, 'EDITOR') });
  });

  route('DELETE', '/api/maps/:mapId/tags', ({ params, query }) => {
    const { map, reply } = loadMap(params, 'EDITOR');
    if (reply) return reply;
    const tag = cleanPhotoTag(query.tag);
    if (!tag) return fail(400, PHOTO_SEARCH_MESSAGES.tag);
    const photos = removeTag(map.id, tag);
    return ok({ photos, ...mapTagsReply(map, 'EDITOR') });
  });
}
