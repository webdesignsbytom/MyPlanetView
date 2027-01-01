// What happens to a person's travel data when their account changes.
import { deleteMapsInDB, findOwnedMapsWithMembers } from '../../domain/maps.js';
import {
  deletePhotosByUploader,
  findMapPhotoKeys,
  findMapStreamUids,
  findUploadedPhotoFiles,
  findUploadedStreamUids,
  reassignUploadsToMapOwners,
} from '../../domain/photos.js';
import { findMapDesignPictureKeys } from '../../domain/mapDesigns.js';
import { findMapPortraitPictureKeys } from '../../domain/passport.js';
import { findLeavingPlan } from '../../domain/profiles.js';
import { acceptInviteInDB, findUsableInvitesForEmail } from '../../domain/sharing.js';
import { binMapInDB } from '../../domain/mapBin.js';
import { handOnStartedChallengesInDB } from '../../domain/challenges.js';
import { heirFor, heirOf, usableLeavingPlan } from '../../utils/leavingPlan.js';
import { binKeeperOf } from '../../utils/mapBin.js';
import { runAfterResponse } from '../../utils/background.js';
import { deleteStoredObjects } from '../s3/mediaService.js';
import { deleteStreamVideosQuietly } from '../stream/videos.js';
import { transferMap } from './maps.js';
import { recordInviteOffer } from '../billing/inviteOffer.js';
import { emailKeeperOfBinnedMap } from './mapBin.js';

// The editor a map passes to by default: the longest-standing active one (a deactivated
// owner couldn't sign in to manage it), else a deactivated one rather than deleting the
// map (an admin can reactivate them). Null when there are no editors.
export { heirOf };

/**
 * Before an account is deleted (docs/API.md, "Leaving"). The leaving plan the person
 * saved (PUT /users/leaving-plan) is used if it's under LEAVING_PLAN_TTL_MINUTES old;
 * otherwise the defaults apply.
 * 1. Each map it owns passes to the plan's choice (someone still on the map), or is
 *    deleted if the plan says so; with no choice, a map with editors passes to the
 *    longest-standing active one and the rest are deleted. A map handed over gets the
 *    transfer's grace rule, and keeps every photo on it. A map the plan deletes that has a
 *    co-owner is theirs too: it passes to them in the bin, and they're emailed, so they have
 *    MAP_BIN_DAYS to restore it; so do the maps already in the bin (each keeping its own days),
 *    which are otherwise deleted (14 Dec 2026, the bin).
 * 2. Photos it uploaded to other people's maps (those handed over included) are left
 *    there, now the map owner's (the default); with `leavePhotos: false` the ones on
 *    maps it didn't own are deleted.
 * 3. Its other maps are deleted.
 * 4. Then the files of 2 and 3, in batches (one DeleteObjects per 1,000 files), and their
 *    videos in Mux.
 * 5. Each friends challenge it started passes to the longest-standing person left in it, or
 *    goes when nobody else is (docs/history/HISTORY.md job 23: an all-time one would otherwise never be
 *    finished). Its entries, proofs and results go with the account; win badges stay on the maps.
 * Rows always go before files: a failure leaves unused files for the daily clean-up,
 * never a photo pointing at a deleted file.
 */
export async function releaseTravelDataForDeletedUser(user) {
  const now = new Date();
  const [owned, binned, profile] = await Promise.all([
    findOwnedMapsWithMembers(user.id),
    findOwnedMapsWithMembers(user.id, { binned: true }),
    findLeavingPlan(user.id),
  ]);
  const plan = usableLeavingPlan(profile, now);
  const choices = new Map((plan?.maps ?? []).map((choice) => [choice.mapId, choice]));

  const toDelete = [];
  const handedOver = [];
  const kept = [];
  // A map going to its co-owner in the bin (its days counted from `deletedAt`)
  const keepInBin = async (map, deletedAt) => {
    const keeperId = binKeeperOf(map.members);
    if (!keeperId || !(await transferMap({ mapId: map.id, toUserId: keeperId, now }))) return false;
    handedOver.push(map.id);
    if (map.deletedAt || (await binMapInDB(map.id, deletedAt))) kept.push({ keeperId, mapName: map.name, deletedAt });
    return true;
  };
  for (const map of owned) {
    const heir = heirFor(map, choices.get(map.id));
    if (heir && (await transferMap({ mapId: map.id, toUserId: heir, now }))) handedOver.push(map.id);
    else if (!(await keepInBin(map, now))) toDelete.push(map.id);
  }
  for (const map of binned) {
    if (!(await keepInBin(map, map.deletedAt))) toDelete.push(map.id);
  }
  for (const { keeperId, mapName, deletedAt } of kept) {
    runAfterResponse(emailKeeperOfBinnedMap({ keeperId, mapName, ownerName: user.name, deletedAt }));
  }

  // A handed-over map keeps the leaver's photos (they're its new owner's now)
  const leavePhotos = plan ? plan.leavePhotos : true;
  const keys = [];
  // Their videos' Mux ids, read before the rows go: the videos are deleted in Mux after, as the
  // files are (1 Jan 2027: they used to wait for the daily clean-up, which never got far enough)
  const videos = [];
  if (leavePhotos || handedOver.length) await reassignUploadsToMapOwners(user.id, leavePhotos ? undefined : handedOver);
  if (!leavePhotos) {
    keys.push(...(await findUploadedPhotoFiles(user.id)));
    videos.push(...(await findUploadedStreamUids(user.id)));
    await deletePhotosByUploader(user.id);
  }

  if (toDelete.length) {
    try {
      const mapKeys = [
        ...(await findMapPhotoKeys(toDelete)),
        ...(await findMapDesignPictureKeys(toDelete)),
        ...(await findMapPortraitPictureKeys(toDelete)),
      ];
      const mapVideos = await findMapStreamUids(toDelete);
      await deleteMapsInDB(toDelete);
      keys.push(...mapKeys);
      videos.push(...mapVideos);
    } catch (err) {
      // The user row's delete still cascades these maps; their files are then unused
      // uploads, and their videos unused in Mux, which the daily clean-up removes
      console.error('[travel] map delete failed during account deletion:', err.message);
    }
  }

  await deleteStoredObjects(keys);
  await deleteStreamVideosQuietly(videos);
  await handOnStartedChallengesInDB(user.id);
}

/**
 * Turn pending invites for a verified address into access (on sign-up with a
 * verified email, or when the address is verified). Never lowers a role. Each
 * invite is accepted in one transaction (domain/sharing.js).
 */
export async function acceptInvitesForVerifiedUser(user) {
  if (!user?.emailVerified || !user.email) return 0;
  const invites = await findUsableInvitesForEmail(String(user.email).toLowerCase());
  let accepted = 0;
  for (const invite of invites) {
    if (await acceptInviteInDB(invite, user.id)) {
      accepted++;
      // A new account invited to a paid map: half price for 3 months (utils/inviteOffer.js)
      await recordInviteOffer(user.id, invite).catch((err) => console.error('[INVITE] offer not recorded:', err.message));
    }
  }
  return accepted;
}
