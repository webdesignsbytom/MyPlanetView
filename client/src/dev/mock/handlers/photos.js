// Mock mode only: one photo (open, edit, delete) and its landmark matches.
import { deny, fail, notText, nothingToChange, ok, route } from '../mockAdapter';
import { placeOnMap } from '@/utils/map/ukNations';
import { getDb } from '../store';
import { atLeast, canSeePhoto, countryExists, datePhotoPlace, landmarkById, mapRole, markPhotoPlace, photoDetail, photoRole } from '../views';
import { photoDay } from '../photoDay';
import { POSITION_FIELD, firstPosition, movePhotoAfter, setShotAt } from '../photoOrder';
import { VIDEO_MESSAGES, countryCapDetails, countryCapProblem } from '../plans';
import { parsePhotoTags } from '@/utils/photos/photoTags';

const NOT_FOUND = 'This photo could not be found.';

// A match confirmed now (an already confirmed one keeps its date)
function confirmMatch(match) {
  if (!match.confirmed || !match.confirmedAt) match.confirmedAt = new Date().toISOString();
  match.confirmed = true;
}

// The bucket list items a photo is a photo of (docs/API.md "Bucket list"), as the server's
// photoBucketItems: for anyone on the map (`onMap`, the caller's role on it; a map's share link
// gives VIEWER), never a trip-only member or a trip's link; a hidden tick's for editors only; list order
export function bucketItemsOf(photo, onMap = mapRole(getDb().maps.find((m) => m.id === photo.mapId) || null)) {
  const db = getDb();
  if (!atLeast(onMap, 'VIEWER')) return [];
  return db.moments
    .filter((m) => m.bucketItemId && (m.photoIds || []).includes(photo.id) && (!m.hidden || atLeast(onMap, 'EDITOR')))
    .map((m) => (db.bucketItems || []).find((item) => item.id === m.bucketItemId))
    .filter(Boolean)
    .sort((a, b) => a.position - b.position)
    .map((item) => ({ id: item.id, title: item.title }));
}

// Viewers can't see hidden photos, so for them a hidden photo doesn't exist
function loadPhoto(photoId, needed) {
  const photo = getDb().photos.find((p) => p.id === photoId) || null;
  const role = photo ? photoRole(photo) : null;
  if (photo && role && !canSeePhoto(photo, role)) return { reply: fail(404, NOT_FOUND) };
  const reply = deny(role, needed, NOT_FOUND);
  return reply ? { reply } : { photo, role };
}

export function registerPhotoRoutes() {
  route('GET', '/api/photos/:photoId', ({ params }) => {
    const { photo, role, reply } = loadPhoto(params.photoId, 'VIEWER');
    return reply || ok({ photo: { ...photoDetail(photo, role), bucketItems: bucketItemsOf(photo) } });
  });

  route('PATCH', '/api/photos/:photoId', ({ params, body }) => {
    const db = getDb();
    const { photo, role, reply } = loadPhoto(params.photoId, 'EDITOR');
    if (reply) return reply;
    // As the server's PHOTO_CHANGE_FIELDS
    const empty = nothingToChange(body, ['caption', 'tags', 'countryCode', 'takenAt', 'hidden', 'tripId']);
    if (empty) return empty;
    const badText = notText(body.caption);
    if (badText) return badText;
    // As the map keeps places: a UK nation is the UK on a map that doesn't split it
    const splitUk = Boolean(db.maps.find((m) => m.id === photo.mapId)?.splitUk);
    // Every check before anything changes, as the server (a refused edit changes nothing)
    const asked = body.countryCode !== undefined && body.countryCode ? String(body.countryCode).toUpperCase() : null;
    if (asked && !countryExists(asked)) return fail(400, 'Unknown country.');
    // Its tags, the whole list, as the server (utils/photos/photoTags.js)
    const tags = parsePhotoTags(body.tags);
    if (!tags.ok) return fail(400, 'A photo can have up to 20 tags, each a short line of text.');
    const newCode = body.countryCode !== undefined ? asked && placeOnMap(asked, splitUk) : undefined;
    // A new country, or none, that's full on the map (the owner's plan) -> 409; a video
    // moves under the videos' own cap
    if (newCode !== undefined && newCode !== (photo.countryCode || null)) {
      const target = db.maps.find((m) => m.id === photo.mapId);
      const full = countryCapProblem(target, newCode, photo.kind || 'PHOTO');
      if (full) return fail(409, full, countryCapDetails(target, newCode, photo.kind || 'PHOTO'));
    }
    if (body.tripId !== undefined) {
      // Moving a photo between trips needs editor on the map, not just the trip
      if (!atLeast(mapRole(db.maps.find((m) => m.id === photo.mapId)), 'EDITOR')) return fail(403, 'Only the map’s editors can move photos between trips.');
      if (body.tripId && !db.trips.some((t) => t.id === body.tripId && t.mapId === photo.mapId)) return fail(400, 'That trip is not on this map.');
    }
    // The day it was taken dates its country's first visit, when it comes to a country or its
    // date changes, as the server (../photoDay.js; 22 Dec 2026)
    const newDate = body.takenAt !== undefined && Boolean(body.takenAt);
    const newCountry = Boolean(newCode) && newCode !== (photo.countryCode || null);
    const day = newCountry || newDate ? photoDay({ takenOn: body.takenOn, takenAt: body.takenAt !== undefined ? body.takenAt || null : photo.takenAt }) : null;
    let newPlace = null;
    if (body.caption !== undefined) photo.caption = typeof body.caption === 'string' && body.caption.trim() ? body.caption.trim().slice(0, 500) : null;
    if (tags.value) photo.tags = tags.value;
    if (body.takenAt !== undefined) {
      photo.takenAt = body.takenAt || null;
      // shotAt follows takenAt; a date taken away falls back to the upload time
      setShotAt(photo);
    }
    if (body.hidden !== undefined) photo.hidden = Boolean(body.hidden);
    if (body.countryCode !== undefined) {
      const code = newCode;
      // A new gallery (another country, or none): it goes first there, as on the server
      if (code !== (photo.countryCode || null)) {
        photo.countryCode = code;
        // Placed by hand: the nation it had before the UK split was turned off no longer applies
        photo.ukNation = null;
        photo.countryPosition = firstPosition(db.photos, 'country', photo);
      }
      newPlace = markPhotoPlace(photo.mapId, code, day);
    } else if (day) {
      // A new date on a photo that stays in its country dates that one's visit, never marking it
      datePhotoPlace(photo.mapId, photo.countryCode, day);
    }
    if (body.tripId !== undefined) {
      const moved = (body.tripId || null) !== (photo.tripId || null);
      photo.tripId = body.tripId || null;
      if (moved && photo.tripId) photo.tripPosition = firstPosition(db.photos, 'trip', photo);
    }
    return ok({ photo: photoDetail(photo, role), newPlace });
  });

  // Rearranging a gallery, as the server: the country's gallery needs editor on the map,
  // the trip's an editor of the trip (a trip-only editor too)
  route('POST', '/api/photos/:photoId/move', ({ params, body }) => {
    const db = getDb();
    const { photo, role, reply } = loadPhoto(params.photoId, 'VIEWER');
    if (reply) return reply;
    const { gallery } = body || {};
    if (!POSITION_FIELD[gallery] || (gallery === 'trip' && !photo.tripId)) {
      return fail(400, 'Say which gallery to rearrange: "country", or "trip" for a photo on a trip.');
    }
    const galleryRole = gallery === 'trip' ? role : mapRole(db.maps.find((m) => m.id === photo.mapId));
    if (!atLeast(galleryRole, 'EDITOR')) return fail(403, 'You don’t have permission to do that.');
    const afterId = body.afterId ?? null;
    if (afterId !== null && (typeof afterId !== 'string' || afterId === photo.id)) return fail(400, 'Malformed data.');
    if (!movePhotoAfter(db.photos, gallery, photo, afterId)) {
      return fail(409, 'The photo it was dropped next to has moved or gone. Reload and try again.');
    }
    return ok({ message: 'Photo moved.' });
  });

  route('DELETE', '/api/photos/:photoId', ({ params }) => {
    const db = getDb();
    const { photo, reply } = loadPhoto(params.photoId, 'EDITOR');
    if (reply) return reply;
    db.photos = db.photos.filter((p) => p.id !== photo.id);
    db.photoLandmarks = db.photoLandmarks.filter((pl) => pl.photoId !== photo.id);
    // A passport stamp's picked photo goes with it (back to the landmark's earliest)
    db.landmarkCovers = db.landmarkCovers.filter((c) => c.photoId !== photo.id);
    db.trips.forEach((t) => {
      if (t.coverPhotoId === photo.id) t.coverPhotoId = null;
    });
    // A deleted photo leaves its moments
    db.moments.forEach((m) => {
      m.photoIds = m.photoIds.filter((id) => id !== photo.id);
    });
    return ok({ message: 'Photo deleted.' });
  });

  route('POST', '/api/photos/:photoId/landmarks', ({ params, body }) => {
    const db = getDb();
    const { photo, role, reply } = loadPhoto(params.photoId, 'EDITOR');
    if (reply) return reply;
    // Landmark stamps come from photos, never videos (docs/API.md, "Videos")
    if (photo.kind === 'VIDEO') return fail(400, VIDEO_MESSAGES.landmark);
    if (!landmarkById(body.landmarkId)) return fail(400, 'Unknown landmark.');
    // As the server: each match records its map, and when it was confirmed (null while it
    // isn't). Confirming one stamps the landmark in the map's passport.
    const existing = db.photoLandmarks.find((pl) => pl.photoId === photo.id && pl.landmarkId === body.landmarkId);
    if (existing) confirmMatch(existing);
    else {
      db.photoLandmarks.push({
        photoId: photo.id,
        mapId: photo.mapId,
        landmarkId: body.landmarkId,
        source: 'MANUAL',
        distanceM: null,
        confirmed: true,
        confirmedAt: new Date().toISOString(),
      });
    }
    return ok({ photo: photoDetail(photo, role) }, 201);
  });

  // Like the server: both answer with the whole photo, and 404 when there's no such match
  route('PATCH', '/api/photos/:photoId/landmarks/:landmarkId', ({ params, body }) => {
    const { photo, role, reply } = loadPhoto(params.photoId, 'EDITOR');
    if (reply) return reply;
    if (body.confirmed !== true) return fail(400, 'Malformed data.');
    const match = getDb().photoLandmarks.find((pl) => pl.photoId === photo.id && pl.landmarkId === params.landmarkId);
    if (!match) return fail(404, 'That landmark match could not be found.');
    confirmMatch(match);
    return ok({ photo: photoDetail(photo, role) });
  });

  route('DELETE', '/api/photos/:photoId/landmarks/:landmarkId', ({ params }) => {
    const db = getDb();
    const { photo, role, reply } = loadPhoto(params.photoId, 'EDITOR');
    if (reply) return reply;
    const matches = (pl) => pl.photoId === photo.id && pl.landmarkId === params.landmarkId;
    if (!db.photoLandmarks.some(matches)) return fail(404, 'That landmark match could not be found.');
    db.photoLandmarks = db.photoLandmarks.filter((pl) => !matches(pl));
    // The stamp's picked photo points at the match itself (ON DELETE CASCADE on the server)
    db.landmarkCovers = db.landmarkCovers.filter(
      (c) => !(c.mapId === photo.mapId && c.landmarkId === params.landmarkId && c.photoId === photo.id),
    );
    return ok({ photo: photoDetail(photo, role) });
  });
}
