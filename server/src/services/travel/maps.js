// Map operations shared by the routes and the account hooks in auth.js.
import { generateShareCode } from '../../utils/shareCodes.js';
import { createMapInDB, deleteMapInDB, findDefaultMap, isShareCodeTaken, promoteDefaultMapInDB, transferMapInDB } from '../../domain/maps.js';
import { findPlanInputsForUser } from '../../domain/billing.js';
import { findMapPhotoKeys, findMapStreamUids } from '../../domain/photos.js';
import { findMapDesignPictureKeys } from '../../domain/mapDesigns.js';
import { findMapPortraitPictureKeys } from '../../domain/passport.js';
import { deleteStoredObjects } from '../s3/mediaService.js';
import { deleteStreamVideosQuietly } from '../stream/videos.js';
import { graceForNewOwner } from './plans.js';
import { splitFullName } from '../../utils/travellerNames.js';

export const DEFAULT_MAP_NAME = 'My map';

/** A share code no map or trip uses yet. */
export async function newUniqueShareCode() {
  for (let attempt = 0; attempt < 5; attempt++) {
    const code = generateShareCode();
    if (!(await isShareCodeTaken(code))) return code;
  }
  // ~5e17 codes: five collisions in a row means something else is wrong
  throw new Error('Could not generate a unique share code');
}

/**
 * Every account has one default map. Made at sign-up (auth.js hook); also made
 * here on demand (GET /api/maps) if the hook ever failed. Two of these can run at
 * once (two requests, or the hook and a request), so the database keeps it to one:
 * TravelMap.defaultForOwnerId is unique, and the one that loses uses the winner's.
 * When the default map was handed to someone else, one of the owner's other maps becomes it
 * (promoteDefaultMapInDB); a new "My map" is made only when they have none left (2 Jan 2027,
 * the browser test run's finding 41: a blank one took one of their 3 free map slots).
 */
export async function ensureDefaultMap(user) {
  const existing = await findDefaultMap(user.id);
  if (existing) return existing;
  const promoted = await promoteDefaultMapInDB(user.id);
  if (promoted) return promoted;
  // Its traveller is the account's person: the name's first word their first name, the rest their
  // last name (2 Jan 2027, the browser test run's finding 5: /welcome showed "Riley Morgan" as a
  // first name)
  const { firstName, lastName } = splitFullName(user.name);
  try {
    return await createMapInDB({
      ownerId: user.id,
      name: DEFAULT_MAP_NAME,
      groupType: 'SOLO',
      isDefault: true,
      shareCode: await newUniqueShareCode(),
      travellers: [{ name: firstName || 'Me', lastName: lastName || null, userId: user.id }],
    });
  } catch (err) {
    if (err?.code === 'P2002') {
      const made = await findDefaultMap(user.id);
      if (made) return made;
    }
    throw err;
  }
}

/**
 * Delete a map, then its photos' files (and its design's pictures and its travellers' uploaded
 * passport photos) and its videos in Mux (1 Jan 2027: they used to wait for the daily clean-up,
 * which never got far enough). The rows go first (the map cascades to its
 * photos and their PhotoVariants), so nobody is ever shown a photo whose file is gone.
 * The files then go in batches (one DeleteObjects per 1,000), with their MediaItem
 * rows; any that fail stay as unused uploads, and any video Mux kept, for the daily clean-up.
 */
export async function deleteMapWithFiles(mapId) {
  const keys = [...(await findMapPhotoKeys(mapId)), ...(await findMapDesignPictureKeys(mapId)), ...(await findMapPortraitPictureKeys(mapId))];
  const videos = await findMapStreamUids(mapId);
  await deleteMapInDB(mapId);
  await deleteStoredObjects(keys);
  await deleteStreamVideosQuietly(videos);
}

/**
 * Hand a map to someone else (the owner's transfer, an admin's, or account deletion).
 * The map becomes theirs with its plan: if they have no free map slot it gets
 * TRANSFER_GRACE_DAYS of grace before it needs paying for (graceForNewOwner), their slots
 * counted in the transfer's transaction. The old owner stays as an editor with
 * `keepOldOwnerAsEditor`. Callers give the old owner a default map again (ensureDefaultMap:
 * one of their other maps, else a new one) when `wasDefault`.
 * -> `{ fromUserId, wasDefault, graceUntil }`, `graceUntil` the grace the new owner needs (null
 * with room for it, though the map keeps any date it had), or null when the map doesn't exist
 */
export async function transferMap({ mapId, toUserId, keepOldOwnerAsEditor = false, now = new Date() }) {
  const result = await transferMapInDB({
    mapId,
    toUserId,
    keepOldOwnerAsEditor,
    graceFor: async (tx, map) =>
      graceForNewOwner({ mapId, earlier: map.graceUntil, inputs: await findPlanInputsForUser(toUserId, now, tx), now }),
  });
  return result && { fromUserId: result.fromUserId, wasDefault: result.wasDefault, graceUntil: result.grace.shownUntil };
}
