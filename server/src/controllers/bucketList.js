// The bucket list (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish: for solo, couple and
// family maps alike): the map's own list of things to do, in its own words, with a place or none.
// Everyone on the map reads it; only the map's owner writes, changes, reorders and deletes items
// (a verified email for each), and ticks them off (1 Jan 2027, the user's decision: not its
// co-owners or editors, nor anyone added to one of its trips). An item is ticked off by a moment
// (POST /maps/:mapId/moments with `bucketItemId`), and the tick taken off by deleting it.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createMapEvent } from '../event/travelUtils.js';
import { canSeeMoment, canView, isOwner } from '../utils/access.js';
import { isUuid } from '../utils/travelValidation.js';
import { landmarkPlace, placeOnMap } from '../utils/ukNations.js';
import { bucketProgress, parseBucketItemInput, parseBucketOrder } from '../utils/bucketList.js';
import {
  createBucketItemInDB,
  deleteBucketItemInDB,
  findBucketItem,
  findBucketItemIds,
  findBucketItems,
  reorderBucketListInDB,
  updateBucketItemInDB,
} from '../domain/bucketList.js';
import { findLandmarkById } from '../domain/places.js';
import { signPhotoUrl } from '../services/s3/mediaService.js';
import { isKnownCountry } from './helpers/countries.js';
import { badRequest, conflict, denyUnless, forbidden, handler, loadMap, notFound } from './helpers/travel.js';
import { momentView } from './helpers/views.js';
import { namesAnyField } from '../utils/changeBody.js';

// Every field this change reads: a change naming none of them is refused (utils/changeBody.js)
const BUCKET_ITEM_CHANGE_FIELDS = ['title', 'notes', 'countryCode', 'landmarkId'];

const D = DOMAINS.maps;

const displayKey = (photo) => photo.variants?.find((v) => v.size === 'DISPLAY')?.media?.key ?? null;

/**
 * An item as the caller sees it: its words and place, `done`, and its tick (`moment`, as the
 * moment lists give it, each photo with its display copy too) when the caller may see it: a
 * hidden tick shows below editor as done, without its details.
 */
export async function bucketItemView(item, { role }) {
  const tick = item.moment && canSeeMoment(role, item.moment) ? item.moment : null;
  let moment = null;
  if (tick) {
    moment = await momentView(tick, { role, photoAccess: { mapRole: role, trip: null } });
    const displayOf = new Map(tick.photos.map((p) => [p.photo.id, displayKey(p.photo)]));
    moment.photos = await Promise.all(
      moment.photos.map(async (photo) => {
        const key = displayOf.get(photo.id);
        return { ...photo, displayUrl: key ? await signPhotoUrl(key) : null };
      })
    );
  }
  return {
    id: item.id,
    title: item.title,
    notes: item.notes,
    countryCode: item.countryCode,
    landmark: item.landmark ? { id: item.landmark.id, name: item.landmark.name } : null,
    position: item.position,
    createdAt: item.createdAt,
    done: Boolean(item.moment),
    moment,
  };
}

/**
 * The place an item's input names, as the map places it: the country (a region's country, a UK
 * nation the UK's on a map that doesn't split it) and a landmark in it. A landmark alone brings
 * its place. `current`: the item being changed. -> `{ data }` or `{ error }`
 */
async function placeOf(value, { splitUk, current = null }) {
  const data = { ...value };
  if (value.countryCode) {
    if (!(await isKnownCountry(value.countryCode))) return { error: EVENT_MESSAGES.countryNotFound };
    data.countryCode = placeOnMap(value.countryCode, splitUk);
  }
  const countryCode = data.countryCode !== undefined ? data.countryCode : (current?.countryCode ?? null);
  const landmarkId = data.landmarkId !== undefined ? data.landmarkId : (current?.landmark?.id ?? null);
  if (landmarkId) {
    const landmark = await findLandmarkById(landmarkId);
    if (!landmark) return { error: EVENT_MESSAGES.landmarkNotFound };
    const place = landmarkPlace(landmark, splitUk);
    // A landmark alone brings its place; with a place, it must be in it (or go with a new one)
    if (!countryCode) data.countryCode = place;
    else if (place !== countryCode) {
      if (data.landmarkId !== undefined) return { error: EVENT_MESSAGES.momentLandmarkWrongCountry };
      data.landmarkId = null;
    }
  }
  return { data };
}

// The map, for its owner, or the answer already sent: a 404 for no role, a 403 for anyone else on it
async function loadForChange(req, res) {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (!canView(role)) {
    notFound(req, res, D, EVENT_MESSAGES.mapNotFound);
    return {};
  }
  if (!isOwner(role)) {
    forbidden(req, res, D, EVENT_MESSAGES.bucketListOwnerOnly);
    return {};
  }
  return { map, role };
}

// The map's item named in the path, for its owner, or the answer already sent
async function loadItemForChange(req, res) {
  const { map, role } = await loadForChange(req, res);
  if (!map) return {};
  const item = isUuid(req.params.itemId) ? await findBucketItem(map.id, req.params.itemId) : null;
  if (!item) {
    notFound(req, res, D, EVENT_MESSAGES.bucketItemNotFound);
    return {};
  }
  return { map, role, item };
}

// GET /maps/:mapId/bucket-list -> { items, progress: { items, done } }, in the list's order
export const getBucketListHandler = handler(D, 'Get bucket list', async (req, res) => {
  const { map, role } = await loadMap(req, req.params.mapId);
  if (denyUnless(req, res, D, role, canView, EVENT_MESSAGES.mapNotFound)) return undefined;
  const items = await findBucketItems(map.id);
  return sendDataResponse(res, 200, {
    // The map it's on, for the list's own page: its name, how it places things, and whether
    // the caller writes the list
    map: { id: map.id, name: map.name, splitUk: Boolean(map.splitUk), canEdit: isOwner(role) },
    items: await Promise.all(items.map((item) => bucketItemView(item, { role }))),
    progress: bucketProgress(items),
  });
});

// POST /maps/:mapId/bucket-list { title, notes?, countryCode?, landmarkId? } -> { item }, at the end
export const createBucketItemHandler = handler(D, 'Add to bucket list', async (req, res) => {
  const { map, role } = await loadForChange(req, res);
  if (!map) return undefined;
  const parsed = parseBucketItemInput(req.body || {});
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES.bucketItemInvalid);
  const placed = await placeOf(parsed.value, { splitUk: Boolean(map.splitUk) });
  if (placed.error) return badRequest(req, res, D, placed.error);

  const result = await createBucketItemInDB({ mapId: map.id, data: placed.data, userId: req.user.id });
  if (result.full) return conflict(req, res, D, EVENT_MESSAGES.bucketListFull);
  // Ids only: never the item's words
  logEvent(createMapEvent({ user: req.user, action: 'Bucket Item Added', id: map.id, detail: `item=${result.item.id}`, statusCode: 201 }));
  return sendDataResponse(res, 201, { item: await bucketItemView(result.item, { role }) });
});

// PATCH /maps/:mapId/bucket-list/:itemId { title?, notes?, countryCode?, landmarkId? } -> { item }
// A new title renames its tick too.
export const updateBucketItemHandler = handler(D, 'Change bucket item', async (req, res) => {
  const { map, role, item } = await loadItemForChange(req, res);
  if (!item) return undefined;
  if (!namesAnyField(req.body, BUCKET_ITEM_CHANGE_FIELDS)) return badRequest(req, res, D, EVENT_MESSAGES.nothingToChange);
  const parsed = parseBucketItemInput(req.body || {}, { partial: true });
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES.bucketItemInvalid);
  const placed = await placeOf(parsed.value, { splitUk: Boolean(map.splitUk), current: item });
  if (placed.error) return badRequest(req, res, D, placed.error);
  const fields = Object.keys(placed.data);
  const saved = fields.length ? await updateBucketItemInDB(item.id, placed.data) : item;
  if (fields.length) logEvent(createMapEvent({ user: req.user, action: 'Bucket Item Changed', id: map.id, detail: `item=${item.id} ${fields.join(',')}` }));
  return sendDataResponse(res, 200, { item: await bucketItemView(saved, { role }) });
});

// DELETE /maps/:mapId/bucket-list/:itemId -> { itemId, deleted: true }: its tick goes too (the
// photos stay on the map)
export const deleteBucketItemHandler = handler(D, 'Delete bucket item', async (req, res) => {
  const { map, item } = await loadItemForChange(req, res);
  if (!item) return undefined;
  await deleteBucketItemInDB(item.id);
  logEvent(createMapEvent({ user: req.user, action: 'Bucket Item Deleted', id: map.id, detail: `item=${item.id}` }));
  return sendDataResponse(res, 200, { itemId: item.id, deleted: true });
});

// PUT /maps/:mapId/bucket-list/order { itemIds } -> { items, progress }: every item once, in its new order
export const reorderBucketListHandler = handler(D, 'Reorder bucket list', async (req, res) => {
  const { map, role } = await loadForChange(req, res);
  if (!map) return undefined;
  const order = parseBucketOrder((req.body || {}).itemIds, await findBucketItemIds(map.id));
  if (!order) return badRequest(req, res, D, EVENT_MESSAGES.bucketOrderInvalid);
  await reorderBucketListInDB(map.id, order);
  logEvent(createMapEvent({ user: req.user, action: 'Bucket List Reordered', id: map.id, detail: `items=${order.length}` }));
  const items = await findBucketItems(map.id);
  return sendDataResponse(res, 200, {
    items: await Promise.all(items.map((it) => bucketItemView(it, { role }))),
    progress: bucketProgress(items),
  });
});
