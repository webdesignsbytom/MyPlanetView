// The bin for deleted maps in mock mode (docs/API.md "Deleting a map"; 14 Dec 2026): the server's
// rules (server/src/utils/mapBin.js), copied and compared by a test. A deleted map leaves
// db.maps for db.binnedMaps, so every lookup misses it, as the server's LIVE_MAP filter does.
import { MAP_BIN_DAYS } from '@/utils/map/mapBin';
import { DAY_MS } from '@/utils/functions/time';

export { MAP_BIN_DAYS };

const time = (value) => new Date(value).getTime();

export const binPurgeAt = (deletedAt) => new Date(time(deletedAt) + MAP_BIN_DAYS * DAY_MS);

export const binCutoff = (now = new Date()) => new Date(time(now) - MAP_BIN_DAYS * DAY_MS);

export const binDaysLeft = (deletedAt, now = new Date()) => Math.max(0, Math.ceil((time(binPurgeAt(deletedAt)) - time(now)) / DAY_MS));

/** As the server's binnedMapView: `map.members` the caller's own row, `map.owner` `{ name }`. */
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
