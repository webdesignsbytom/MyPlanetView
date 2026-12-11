// Mock mode only: the passport (docs/API.md, "Passport"): reading it (a map's, or through a
// map's share link) and choosing the photo a stamp shows.
import { deny, fail, ok, route } from '../mockAdapter';
import { getDb, me, newId, normaliseShareCode, session } from '../store';
import { higherRole, landmarkById, mapRole } from '../views';
import { buildPassport, passportTravellerView } from '../passport';
import { mockUpload, presignMockUpload } from '../uploads';
import { checkPortraitPicture, parsePortrait, parseSignature } from '@/utils/passport/travellerDetails';

const MAP_NOT_FOUND = "That map doesn't exist, or it hasn't been shared with you.";
const LINK_NOT_FOUND = "That share link doesn't exist or has been turned off.";
const TRAVELLER_NOT_FOUND = "That traveller isn't on this map.";
const STAMP_PHOTO_INVALID = "Pick a photo of this landmark that's confirmed on this map.";
const PASSPORT_PHOTO_INVALID = 'Choose one of this map’s photos (not a video or a hidden one), cropped inside the photo.';
const SIGNATURE_INVALID = 'That signature couldn’t be saved. Please draw it again.';
// An uploaded passport photo (11 Dec 2026), the server's words
const PORTRAIT_MESSAGES = {
  portraitPictureType: 'The photo must be a JPEG, PNG or WebP image.',
  portraitPictureInvalid: 'That photo upload isn’t valid. Please choose the photo again.',
  portraitPictureTooLarge: 'That photo is too big. Please choose a smaller one.',
};
const NO_PORTRAIT_TO_PLACE = 'This traveller has no passport photo to move. Choose one first.';
const PORTRAIT_EXTENSIONS = { 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/png': 'png' };

const findMap = (id) => getDb().maps.find((m) => m.id === id) || null;

// A map's share code, with the caller's own role, else VIEWER when the link is on. A trip's
// code has no passport (null, so 404).
function sharedMap(code) {
  const normal = normaliseShareCode(code);
  const map = normal ? getDb().maps.find((m) => m.shareCode === normal) : null;
  if (!map) return null;
  const role = higherRole(mapRole(map), map.linkAccess === 'ANYONE_WITH_LINK' ? 'VIEWER' : null);
  return role ? { map, role } : null;
}

export function registerPassportRoutes() {
  // One passport per map, everyone in it (29 Nov 2026), as the server's
  // `?as=viewer` (job 8: the passport video): as a viewer sees it, as the server's roleAsAsked
  route('GET', '/api/maps/:mapId/passport', ({ params, query }) => {
    const map = findMap(params.mapId);
    const role = mapRole(map);
    return deny(role, 'VIEWER', MAP_NOT_FOUND) || ok({ passport: buildPassport(map, query?.as === 'viewer' ? 'VIEWER' : role) });
  });

  route('GET', '/api/shared/:code/passport', ({ params }) => {
    const shared = sharedMap(params.code);
    return shared ? ok({ passport: buildPassport(shared.map, shared.role) }) : fail(404, LINK_NOT_FOUND);
  });

  // A passport photo uploaded for the traveller alone (11 Dec 2026), as the server's: presigned
  // into the mock bucket, then saved with the PATCH below
  route('POST', '/api/maps/:mapId/travellers/:travellerId/passport/photo/presign', ({ params, body }) => {
    const map = findMap(params.mapId);
    const denied = deny(mapRole(map), 'EDITOR', MAP_NOT_FOUND);
    if (denied) return denied;
    if (!getDb().travellers.some((t) => t.id === params.travellerId && t.mapId === map.id)) return fail(404, TRAVELLER_NOT_FOUND);
    const { contentType, bytes } = body || {};
    const problem = checkPortraitPicture({ contentType, bytes });
    if (problem) return fail(problem === 'portraitPictureTooLarge' ? 413 : 400, PORTRAIT_MESSAGES[problem]);
    const key = `myplanetview/portraits/${map.id}/face-${newId()}.${PORTRAIT_EXTENSIONS[contentType]}`;
    const url = presignMockUpload(key, { resource: 'portrait', contentType, bytes, ownerId: me().id });
    return ok({ key, upload: { url, method: 'PUT', headers: { 'Content-Type': contentType }, bytes, expiresIn: 600 } });
  });

  // A traveller's passport photo and signature (25 Nov 2026), as the server's: the map's editors.
  // The photo: one of the map's, one uploaded for it (11 Dec 2026), or the one it has placed
  // again (`current`); an uploaded one replaced or taken off is deleted
  route('PATCH', '/api/maps/:mapId/travellers/:travellerId/passport', ({ params, body }) => {
    const db = getDb();
    const map = findMap(params.mapId);
    const role = mapRole(map);
    const denied = deny(role, 'EDITOR', MAP_NOT_FOUND);
    if (denied) return denied;
    const traveller = db.travellers.find((t) => t.id === params.travellerId && t.mapId === map.id);
    if (!traveller) return fail(404, TRAVELLER_NOT_FOUND);
    const changes = {};
    if (body?.photo !== undefined) {
      // The seed's photos have names for ids (the server's are UUIDs)
      const portrait = parsePortrait(body.photo, { isId: (id) => id.length > 0 && id.length <= 64 });
      if (portrait.error) return fail(400, PASSPORT_PHOTO_INVALID);
      const crop = portrait.value && { portraitFocusX: portrait.value.focusX, portraitFocusY: portrait.value.focusY, portraitZoom: portrait.value.zoom };
      if (!portrait.value) {
        Object.assign(changes, { portraitPhotoId: null, portraitPictureKey: null, portraitFocusX: null, portraitFocusY: null, portraitZoom: null });
      } else if (portrait.value.current) {
        if (!traveller.portraitPhotoId && !traveller.portraitPictureKey) return fail(400, NO_PORTRAIT_TO_PLACE);
        Object.assign(changes, crop);
      } else if (portrait.value.key) {
        const { key } = portrait.value;
        const signed = key.startsWith(`myplanetview/portraits/${map.id}/face-`) ? mockUpload(key) : null;
        // Only what this person presigned, the mock bucket took, and no traveller uses
        const used = db.travellers.some((t) => t.portraitPictureKey === key);
        if (!signed || signed.resource !== 'portrait' || signed.ownerId !== me().id || !session.blobs.has(key) || used) {
          return fail(400, PORTRAIT_MESSAGES.portraitPictureInvalid);
        }
        Object.assign(changes, { portraitPictureKey: key, portraitPhotoId: null, ...crop });
      } else {
        const photo = db.photos.find((p) => p.id === portrait.value.photoId && p.mapId === map.id);
        if (!photo || (photo.kind || 'PHOTO') !== 'PHOTO' || photo.hidden) return fail(400, PASSPORT_PHOTO_INVALID);
        Object.assign(changes, { portraitPhotoId: photo.id, portraitPictureKey: null, ...crop });
      }
    }
    if (body?.signature !== undefined) {
      const signature = parseSignature(body.signature);
      if (signature.error) return fail(400, SIGNATURE_INVALID);
      changes.signature = signature.value;
    }
    if (!Object.keys(changes).length) return fail(400, 'Malformed data.');
    // The uploaded picture it no longer uses is deleted, as the server's
    const oldKey = traveller.portraitPictureKey;
    Object.assign(traveller, changes);
    if (oldKey && oldKey !== traveller.portraitPictureKey) session.blobs.delete(oldKey);
    return ok({ traveller: passportTravellerView(traveller, map, { editor: true }) });
  });

  // `{ photoId }`: one of the landmark's confirmed photos on this map
  route('PUT', '/api/maps/:mapId/passport/stamps/:landmarkId/photo', ({ params, body }) => {
    const db = getDb();
    const map = findMap(params.mapId);
    const denied = deny(mapRole(map), 'EDITOR', MAP_NOT_FOUND);
    if (denied) return denied;
    const { photoId } = body || {};
    const confirmed =
      typeof photoId === 'string' &&
      db.photoLandmarks.some((pl) => {
        if (pl.photoId !== photoId || pl.landmarkId !== params.landmarkId || !pl.confirmed) return false;
        return (pl.mapId ?? db.photos.find((p) => p.id === pl.photoId)?.mapId) === map.id;
      });
    if (!confirmed) return fail(400, STAMP_PHOTO_INVALID);
    const existing = db.landmarkCovers.find((c) => c.mapId === map.id && c.landmarkId === params.landmarkId);
    if (existing) existing.photoId = photoId;
    else db.landmarkCovers.push({ mapId: map.id, landmarkId: params.landmarkId, photoId });
    return ok({ cover: { landmarkId: params.landmarkId, photoId } });
  });

  // Back to the landmark's earliest photo
  route('DELETE', '/api/maps/:mapId/passport/stamps/:landmarkId/photo', ({ params }) => {
    const db = getDb();
    const map = findMap(params.mapId);
    const denied = deny(mapRole(map), 'EDITOR', MAP_NOT_FOUND);
    if (denied) return denied;
    if (!landmarkById(params.landmarkId)) return fail(404, "That landmark doesn't exist.");
    db.landmarkCovers = db.landmarkCovers.filter((c) => !(c.mapId === map.id && c.landmarkId === params.landmarkId));
    return ok({ message: 'The stamp shows its first photo again.' });
  });
}
