// The bin for deleted maps (docs/API.md "Deleting a map"; utils/mapBin.js): the queries.
import { prisma } from '../prisma.js';

/**
 * Put a map in the bin. Only a map in use, never the default (CHECK travel_map_bin_not_default).
 * -> true when it went in
 */
export const binMapInDB = async (mapId, now = new Date()) =>
  (await prisma.travelMap.updateMany({ where: { id: mapId, deletedAt: null, isDefault: false }, data: { deletedAt: now } })).count === 1;

/** Take a map out of the bin. -> true when it was in it */
export const restoreMapInDB = async (mapId) =>
  (await prisma.travelMap.updateMany({ where: { id: mapId, deletedAt: { not: null } }, data: { deletedAt: null } })).count === 1;

/**
 * A binned map and the caller's own membership, for the bin's own routes (every other read leaves
 * binned maps out). The membership is read only when there's a user: `userId: undefined` would
 * mean no filter. -> `{ id, ownerId, name, deletedAt, graceUntil, members: [] | [{ role }] }`, or null
 */
export const findBinnedMapAccess = async (mapId, userId) => {
  const binned = { id: mapId, deletedAt: { not: null } };
  const [map, member] = await Promise.all([
    prisma.travelMap.findFirst({ where: binned, select: { id: true, ownerId: true, name: true, deletedAt: true, graceUntil: true } }),
    userId ? prisma.mapMember.findFirst({ where: { userId, map: binned }, select: { role: true } }) : null,
  ]);
  return map && { ...map, members: member ? [member] : [] };
};

/** The binned maps `userId` owns or co-owns, deleted last first ("Your maps"). */
export const findBinnedMapsForUser = (userId) =>
  prisma.travelMap.findMany({
    where: { deletedAt: { not: null }, OR: [{ ownerId: userId }, { members: { some: { userId, role: 'CO_OWNER' } } }] },
    select: {
      id: true,
      name: true,
      groupType: true,
      ownerId: true,
      deletedAt: true,
      owner: { select: { name: true } },
      members: { where: { userId }, select: { role: true } },
    },
    orderBy: { deletedAt: 'desc' },
  });

/** A map's co-owners to tell it was deleted, longest-standing first. */
export const findMapCoOwnerContacts = (mapId) =>
  prisma.mapMember.findMany({
    where: { mapId, role: 'CO_OWNER' },
    select: { userId: true, user: { select: { email: true, name: true, isActive: true, emailVerified: true } } },
    orderBy: { createdAt: 'asc' },
  });

/** The ids of maps deleted before `before`, oldest first (the daily clean-up). */
export const findExpiredBinnedMapIds = async (before, take = 100) =>
  (await prisma.travelMap.findMany({ where: { deletedAt: { lt: before } }, select: { id: true }, orderBy: { deletedAt: 'asc' }, take })).map(
    (row) => row.id,
  );

/** Someone to email: `{ email, name, isActive, emailVerified }`, or null. */
export const findUserContact = (userId) =>
  prisma.user.findUnique({ where: { id: userId }, select: { email: true, name: true, isActive: true, emailVerified: true } });
