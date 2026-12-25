// The bin for deleted maps (docs/API.md "Deleting a map"; 14 Dec 2026, the user's wish: "can we do
// a thing where we could restore a deleted map within x amount of days?", "30 days is fine"). A map
// its owner deletes goes in the bin for MAP_BIN_DAYS: gone from every list, link and count, its
// files kept. The owner restores it, or a co-owner keeps it (it becomes theirs); after the days the
// daily clean-up deletes it for good. Pure: the routes and the clean-up load the rows.
import { heirOf } from './leavingPlan.js';
import { DAY_MS } from './time.js';

export const MAP_BIN_DAYS = 30;

const time = (value) => new Date(value).getTime();

/** When a map deleted at `deletedAt` is deleted for good. */
export const binPurgeAt = (deletedAt) => new Date(time(deletedAt) + MAP_BIN_DAYS * DAY_MS);

/** Maps deleted before this are past their days in the bin. */
export const binCutoff = (now = new Date()) => new Date(time(now) - MAP_BIN_DAYS * DAY_MS);

/** Whole days left before the map goes for good, counted up (0 once its days are over). */
export const binDaysLeft = (deletedAt, now = new Date()) => Math.max(0, Math.ceil((time(binPurgeAt(deletedAt)) - time(now)) / DAY_MS));

/**
 * Who keeps a map the owner gives up (the bin's email, and account deletion): its longest-standing
 * active co-owner, else a deactivated one (heirOf). `members` are the map's, longest-standing
 * first, with `role`. -> a user id, or null when it has no co-owner
 */
export const binKeeperOf = (members = []) => heirOf(members.filter((m) => m.role === 'CO_OWNER'));

/**
 * One binned map as `userId` sees it in "Your maps" (GET /maps/deleted): its owner restores it,
 * a co-owner keeps it. `map` is `{ id, name, groupType, ownerId, deletedAt, owner: { name },
 * members: [] | [{ role }] }` (members: the caller's own row).
 */
export function binnedMapView(map, userId, now = new Date()) {
  const owner = map.ownerId === userId;
  return {
    id: map.id,
    name: map.name,
    groupType: map.groupType,
    deletedAt: new Date(map.deletedAt).toISOString(),
    purgeAt: binPurgeAt(map.deletedAt).toISOString(),
    daysLeft: binDaysLeft(map.deletedAt, now),
    ownerName: owner ? null : map.owner?.name ?? null,
    canRestore: owner,
    canKeep: !owner && map.members?.[0]?.role === 'CO_OWNER',
  };
}
