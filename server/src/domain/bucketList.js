// The bucket list (docs/API.md "Bucket list"): thin queries. Every add counts the map's items with
// its row locked, so two at once never pass BUCKET_ITEMS_MAX.
import { prisma } from '../prisma.js';
import { BUCKET_ITEMS_MAX } from '../utils/bucketList.js';

const lockMap = (tx, mapId) => tx.$queryRaw`SELECT 1 FROM "travel_map" WHERE "id" = ${mapId} FOR NO KEY UPDATE`;

const thumbAndDisplay = { where: { size: { in: ['THUMB', 'DISPLAY'] } }, select: { size: true, media: { select: { key: true } } } };

// An item and its tick, the tick as a moment's view needs it (domain/moments.js' own fields)
const ITEM_SELECT = {
  id: true,
  mapId: true,
  title: true,
  notes: true,
  countryCode: true,
  landmark: { select: { id: true, name: true } },
  position: true,
  createdAt: true,
  moment: {
    select: {
      id: true,
      mapId: true,
      kind: true,
      title: true,
      text: true,
      happenedOn: true,
      datePrecision: true,
      countryCode: true,
      landmark: { select: { id: true, name: true } },
      placeName: true,
      latitude: true,
      longitude: true,
      spotShared: true,
      tripId: true,
      hidden: true,
      bucketItemId: true,
      createdAt: true,
      travellers: { select: { travellerId: true }, orderBy: { traveller: { position: 'asc' } } },
      photos: {
        select: { photo: { select: { id: true, tripId: true, hidden: true, kind: true, videoState: true, variants: thumbAndDisplay } } },
        orderBy: [{ position: 'asc' }, { photoId: 'asc' }],
      },
    },
  },
};

/** A map's list in its order, each item with its tick (a moment) or null. */
export const findBucketItems = (mapId) =>
  prisma.bucketItem.findMany({ where: { mapId }, select: ITEM_SELECT, orderBy: [{ position: 'asc' }, { createdAt: 'asc' }, { id: 'asc' }] });

/** One item of a map, with its tick, or null. */
export const findBucketItem = (mapId, itemId) => prisma.bucketItem.findFirst({ where: { id: itemId, mapId }, select: ITEM_SELECT });

/** An item's map and title (a tick needs them), or null. */
export const findBucketItemForTick = (itemId) =>
  prisma.bucketItem.findUnique({ where: { id: itemId }, select: { id: true, mapId: true, title: true, moment: { select: { id: true } } } });

/** How far a map's list is: `{ items, done }` (the badges count them). */
export async function countBucketList(mapId) {
  const [items, done] = await Promise.all([
    prisma.bucketItem.count({ where: { mapId } }),
    prisma.moment.count({ where: { mapId, bucketItemId: { not: null } } }),
  ]);
  return { items, done };
}

/**
 * A map's ticks with when and where, in the order done (a badge's story): by the day done, else
 * the day ticked. -> `[{ bucketItemId, title, countryCode, happenedOn, datePrecision, hidden, createdAt }]`
 */
export const findBucketTicks = (mapId) =>
  prisma.moment.findMany({
    where: { mapId, bucketItemId: { not: null } },
    select: { bucketItemId: true, title: true, countryCode: true, happenedOn: true, datePrecision: true, hidden: true, createdAt: true },
    orderBy: [{ createdAt: 'asc' }, { id: 'asc' }],
  });

/** Add an item at the end of the list: `{ item }`, or `{ full: true }` at BUCKET_ITEMS_MAX. */
export const createBucketItemInDB = ({ mapId, data, userId }) =>
  prisma.$transaction(async (tx) => {
    await lockMap(tx, mapId);
    const count = await tx.bucketItem.count({ where: { mapId } });
    if (count >= BUCKET_ITEMS_MAX) return { full: true };
    const last = await tx.bucketItem.aggregate({ where: { mapId }, _max: { position: true } });
    const created = await tx.bucketItem.create({
      data: { ...data, mapId, position: (last._max.position ?? -1) + 1, createdById: userId },
      select: { id: true },
    });
    return { item: await tx.bucketItem.findUnique({ where: { id: created.id }, select: ITEM_SELECT }) };
  });

/** Change an item; a new title renames its tick too (a tick's title is its item's). One transaction. */
export const updateBucketItemInDB = (itemId, data) =>
  prisma.$transaction(async (tx) => {
    await tx.bucketItem.update({ where: { id: itemId }, data });
    if (data.title !== undefined) await tx.moment.updateMany({ where: { bucketItemId: itemId }, data: { title: data.title } });
    return tx.bucketItem.findUnique({ where: { id: itemId }, select: ITEM_SELECT });
  });

/** Delete an item, and with it its tick (the moment; its photos stay on the map). */
export const deleteBucketItemInDB = (itemId) => prisma.bucketItem.delete({ where: { id: itemId } });

/** Put the list in a new order (`itemIds`: every item once), with the map's row locked. */
export const reorderBucketListInDB = (mapId, itemIds) =>
  prisma.$transaction(async (tx) => {
    await lockMap(tx, mapId);
    for (const [position, id] of itemIds.entries()) {
      await tx.bucketItem.updateMany({ where: { id, mapId }, data: { position } });
    }
  });

/** Every item's id on a map, in its order. */
export const findBucketItemIds = async (mapId) =>
  (await prisma.bucketItem.findMany({ where: { mapId }, select: { id: true }, orderBy: [{ position: 'asc' }, { createdAt: 'asc' }, { id: 'asc' }] })).map(
    (row) => row.id
  );

/**
 * The bucket list items a photo is tagged with (it's on their ticks): `[{ id, title, momentId,
 * hidden }]`, in the list's order. The caller leaves out those whose tick the viewer can't see.
 */
export const findBucketItemsOfPhoto = async (photoId) =>
  (
    await prisma.momentPhoto.findMany({
      where: { photoId, moment: { bucketItemId: { not: null } } },
      select: { moment: { select: { id: true, hidden: true, bucketItem: { select: { id: true, title: true, position: true } } } } },
    })
  )
    .filter((row) => row.moment.bucketItem)
    .sort((a, b) => a.moment.bucketItem.position - b.moment.bucketItem.position)
    .map((row) => ({ id: row.moment.bucketItem.id, title: row.moment.bucketItem.title, momentId: row.moment.id, hidden: row.moment.hidden }));

/** "Your data": a map's list in its order, each item's tick by its moment's id. */
export const findBucketItemsForExport = (mapId) =>
  prisma.bucketItem.findMany({
    where: { mapId },
    select: { title: true, notes: true, countryCode: true, landmarkId: true, position: true, createdAt: true, moment: { select: { id: true } } },
    orderBy: [{ position: 'asc' }, { createdAt: 'asc' }],
  });
