// Mock mode only: the bucket list (docs/API.md "Bucket list"; 10 Dec 2026), as the server's
// controllers/bucketList.js answers it. `db.bucketItems`: { id, mapId, title, notes, countryCode,
// landmarkId, position, createdById, createdAt, updatedAt }. An item is ticked off by a moment
// with its `bucketItemId` (handlers/moments.js); deleting the item deletes its tick (the
// photos stay). Everyone on the map reads it, never through a share link; editors write, with a
// verified email (mockAdapter.js NEEDS_VERIFIED_EMAIL).
import { deny, fail, nothingToChange, ok, route } from '../mockAdapter';
import { getDb, me, newId, session } from '../store';
import { atLeast, countryExists, landmarkById, mapRole, photoUrls } from '../views';
import { canSeeMoment, momentView } from '../moments';
import { landmarkPlace, placeOnMap } from '@/utils/map/ukNations';
import { BUCKET_ITEMS_MAX, bucketProgress, parseBucketItemInput, parseBucketOrder } from '@/utils/bucketList/bucketRules';

const NOT_FOUND = "That map doesn't exist, or it hasn't been shared with you.";
// The mock's landmark ids are words ('lm-petra'), not the server's UUIDs
const isId = (id) => /^[\w-]{1,80}$/.test(id);
// The server's EVENT_MESSAGES
export const BUCKET_MESSAGES = {
  notFound: "That isn't on this map's bucket list.",
  invalid: 'Give it a title of up to 120 characters, a note of up to 1,000 and, if you like, a place on the map.',
  full: 'This bucket list has 500 things on it, the most a list can have.',
  order: 'Send every item on the list exactly once.',
  done: "That's ticked off already.",
  fixed: 'A bucket list tick keeps its kind and its item’s title: rename the item on the list instead.',
  country: "That country isn't on the map.",
  landmark: "That landmark doesn't exist.",
  landmarkWrongCountry: "That landmark isn't in the moment's country.",
};

const findMap = (id) => getDb().maps.find((m) => m.id === id) || null;
const itemsOf = (mapId) =>
  (getDb().bucketItems || []).filter((item) => item.mapId === mapId).sort((a, b) => a.position - b.position || (a.createdAt < b.createdAt ? -1 : 1));

/** An item's tick: the moment ticking it off, if any. */
export const tickOf = (itemId) => getDb().moments.find((m) => m.bucketItemId === itemId) || null;

/** An item as the caller sees it: a hidden tick shows below editor as done, without its details. */
export function bucketItemView(item, role) {
  const tick = tickOf(item.id);
  let moment = null;
  if (tick && canSeeMoment(role, tick)) {
    moment = momentView(tick, { role, photoAccess: { mapRole: role, trip: null } });
    const db = getDb();
    moment.photos = moment.photos.map((photo) => {
      const stored = db.photos.find((p) => p.id === photo.id);
      return { ...photo, displayUrl: stored ? photoUrls(stored).display || photo.thumbUrl : null };
    });
  }
  const landmark = landmarkById(item.landmarkId);
  return {
    id: item.id,
    title: item.title,
    notes: item.notes,
    countryCode: item.countryCode,
    landmark: landmark ? { id: landmark.id, name: landmark.name } : null,
    position: item.position,
    createdAt: item.createdAt,
    done: Boolean(tick),
    moment,
  };
}

/** The place an item's input names, as the map places it (the server's placeOf). -> `{ data }` or `{ error }` */
function placeOf(value, { splitUk, current = null }) {
  const data = { ...value };
  if (value.countryCode) {
    if (!countryExists(value.countryCode)) return { error: BUCKET_MESSAGES.country };
    data.countryCode = placeOnMap(value.countryCode, splitUk);
  }
  const countryCode = data.countryCode !== undefined ? data.countryCode : (current?.countryCode ?? null);
  const landmarkId = data.landmarkId !== undefined ? data.landmarkId : (current?.landmarkId ?? null);
  if (landmarkId) {
    const landmark = landmarkById(landmarkId);
    if (!landmark) return { error: BUCKET_MESSAGES.landmark };
    const place = landmarkPlace(landmark, splitUk);
    if (!countryCode) data.countryCode = place;
    else if (place !== countryCode) {
      if (data.landmarkId !== undefined) return { error: BUCKET_MESSAGES.landmarkWrongCountry };
      data.landmarkId = null;
    }
  }
  return { data };
}

const listReply = (map, role) => {
  const items = itemsOf(map.id);
  return {
    map: { id: map.id, name: map.name, splitUk: Boolean(map.splitUk), canEdit: atLeast(role, 'EDITOR') },
    items: items.map((item) => bucketItemView(item, role)),
    progress: bucketProgress(items.map((item) => ({ done: Boolean(tickOf(item.id)) }))),
  };
};

// The map for an editor, or the answer
function forChange(params) {
  const map = findMap(params.mapId);
  const role = mapRole(map);
  const denied = deny(role, 'EDITOR', NOT_FOUND);
  return denied ? { reply: denied } : { map, role };
}

export function registerBucketListRoutes() {
  route('GET', '/api/maps/:mapId/bucket-list', ({ params }) => {
    const map = findMap(params.mapId);
    const role = mapRole(map);
    if (!atLeast(role, 'VIEWER')) return fail(404, NOT_FOUND);
    return ok(listReply(map, role));
  });

  route('POST', '/api/maps/:mapId/bucket-list', ({ params, body }) => {
    const { reply, map, role } = forChange(params);
    if (reply) return reply;
    const parsed = parseBucketItemInput(body || {}, { isId });
    if (!parsed.ok) return fail(400, BUCKET_MESSAGES.invalid);
    const placed = placeOf(parsed.value, { splitUk: Boolean(map.splitUk) });
    if (placed.error) return fail(400, placed.error);
    const db = getDb();
    db.bucketItems ||= [];
    const items = itemsOf(map.id);
    if (items.length >= BUCKET_ITEMS_MAX) return fail(409, BUCKET_MESSAGES.full);
    const now = new Date().toISOString();
    const item = {
      id: newId(),
      mapId: map.id,
      title: placed.data.title,
      notes: placed.data.notes ?? null,
      countryCode: placed.data.countryCode ?? null,
      landmarkId: placed.data.landmarkId ?? null,
      position: items.length ? Math.max(...items.map((it) => it.position)) + 1 : 0,
      createdById: session.signedIn ? me().id : null,
      createdAt: now,
      updatedAt: now,
    };
    db.bucketItems.push(item);
    return ok({ item: bucketItemView(item, role) }, 201);
  });

  route('PUT', '/api/maps/:mapId/bucket-list/order', ({ params, body }) => {
    const { reply, map, role } = forChange(params);
    if (reply) return reply;
    const items = itemsOf(map.id);
    const order = parseBucketOrder((body || {}).itemIds, items.map((it) => it.id));
    if (!order) return fail(400, BUCKET_MESSAGES.order);
    order.forEach((id, position) => {
      items.find((it) => it.id === id).position = position;
    });
    return ok({ items: itemsOf(map.id).map((item) => bucketItemView(item, role)), progress: listReply(map, role).progress });
  });

  route('PATCH', '/api/maps/:mapId/bucket-list/:itemId', ({ params, body }) => {
    const { reply, map, role } = forChange(params);
    if (reply) return reply;
    const item = itemsOf(map.id).find((it) => it.id === params.itemId);
    if (!item) return fail(404, BUCKET_MESSAGES.notFound);
    // As the server's BUCKET_ITEM_CHANGE_FIELDS
    const nothing = nothingToChange(body, ['title', 'notes', 'countryCode', 'landmarkId']);
    if (nothing) return nothing;
    const parsed = parseBucketItemInput(body || {}, { partial: true, isId });
    if (!parsed.ok) return fail(400, BUCKET_MESSAGES.invalid);
    const placed = placeOf(parsed.value, { splitUk: Boolean(map.splitUk), current: item });
    if (placed.error) return fail(400, placed.error);
    Object.assign(item, placed.data, { updatedAt: new Date().toISOString() });
    // A new title renames its tick too
    const tick = tickOf(item.id);
    if (tick && placed.data.title) tick.title = placed.data.title;
    return ok({ item: bucketItemView(item, role) });
  });

  route('DELETE', '/api/maps/:mapId/bucket-list/:itemId', ({ params }) => {
    const { reply, map } = forChange(params);
    if (reply) return reply;
    const db = getDb();
    const item = itemsOf(map.id).find((it) => it.id === params.itemId);
    if (!item) return fail(404, BUCKET_MESSAGES.notFound);
    // Its tick goes too (the photos stay on the map)
    db.moments = db.moments.filter((m) => m.bucketItemId !== item.id);
    db.bucketItems = db.bucketItems.filter((it) => it.id !== item.id);
    return ok({ itemId: item.id, deleted: true });
  });
}
