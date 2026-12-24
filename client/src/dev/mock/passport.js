// Mock mode only: the passport (docs/API.md, "Passport"), as the server builds it
// (server/src/services/travel/passport.js and domain/passport.js). A landmark is stamped
// by a confirmed photo of it on the map (below editor, hidden photos neither stamp nor
// count), or by a tick "been here" with no photo (23 Nov 2026, the user's decision).
import { COUNTRIES } from '@/utils/map/countries';
import { landmarkPlace } from '@/utils/map/ukNations';
import { isSpecialPlace } from '@/utils/map/specialPlaces';
import { isRegion } from '@/utils/map/regionPlaces';
import { getDb, session } from './store';
import { LANDMARK_ROWS, atLeast, landmarkById, mapStats, photoThumbUrl, photoUrls, userName } from './views';
import { tickedCapitalKeys } from './capitals';
import { capitalCounts } from '@/utils/map/capitalRules';
import { homeOf } from './travelStats';
import { passportTravellerOrder, travellingSince } from '@/utils/passport/travellerDetails';
import { mapPlanId } from './plans';
import { planOf } from '@/utils/constants/plans';
import { earliestOf, passportPageOrder } from '@/utils/passport/passportOrder';

const CONTINENT_BY_CODE = new Map(COUNTRIES.map((c) => [c.code, c.continent]));
const COUNTED = new Set(['VISITED', 'LIVED']);

// When a photo was taken, or uploaded when its file had no date (the server's shotAt)
const shotAt = (photo) => photo.shotAt || photo.takenAt || photo.createdAt;
const time = (value) => (value ? new Date(value).getTime() : Infinity);
const dateOnly = (value) => (value ? new Date(value).toISOString().slice(0, 10) : null);
const byShot = (a, b) => time(shotAt(a)) - time(shotAt(b)) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
// When a stamp was made: its photo's day, or a tick's
const stampAt = (stamp) => (stamp.photo ? shotAt(stamp.photo) : stamp.tickedAt);

/**
 * Each stamped landmark on a map: its earliest confirmed photo (by when it was taken), how
 * many confirmed photos it has, and when it was first confirmed. `includeHidden` for the
 * owner and editors. A landmark ticked "been here" with no such photo is a stamp with none
 * (`photo` null, `tickedAt`).
 * -> `[{ landmark, photo, photoCount, confirmedAt, tickedAt }]`
 */
export function mapStamps(mapId, { includeHidden }) {
  const db = getDb();
  const photoById = new Map(db.photos.map((p) => [p.id, p]));
  const byLandmark = new Map();
  for (const match of db.photoLandmarks) {
    const photo = photoById.get(match.photoId);
    if (!photo || !match.confirmed || (match.mapId ?? photo.mapId) !== mapId) continue;
    if (photo.hidden && !includeHidden) continue;
    const landmark = landmarkById(match.landmarkId);
    if (!landmark) continue;
    if (!byLandmark.has(landmark.id)) byLandmark.set(landmark.id, { landmark, photos: [], confirmedAt: null });
    const stamp = byLandmark.get(landmark.id);
    stamp.photos.push(photo);
    if (match.confirmedAt && (!stamp.confirmedAt || match.confirmedAt < stamp.confirmedAt)) stamp.confirmedAt = match.confirmedAt;
  }
  const stamps = [...byLandmark.values()].map(({ landmark, photos, confirmedAt }) => ({
    landmark,
    photo: photos.sort(byShot)[0],
    photoCount: photos.length,
    confirmedAt,
    tickedAt: null,
  }));
  for (const tick of db.landmarkVisits || []) {
    if (tick.mapId !== mapId || byLandmark.has(tick.landmarkId)) continue;
    const landmark = landmarkById(tick.landmarkId);
    if (landmark) stamps.push({ landmark, photo: null, photoCount: 0, confirmedAt: tick.createdAt, tickedAt: tick.createdAt });
  }
  return stamps;
}

/**
 * A traveller as their passport page shows them (the server's passportTravellerView; 25 Nov
 * 2026): a picture uploaded for it (11 Dec 2026; the session's blob, gone after a reload as every
 * mock upload), or the map photo chosen for it, each with its crop (a hidden one for editors
 * only), else their account's picture, else none; their own home (11 Dec 2026); the date of
 * birth for editors only; the day of issue (when they
 * were added: the map's day for the seed's, which have none); their first trip that isn't still
 * planned; their signature.
 */
export function passportTravellerView(traveller, map, { editor }) {
  const db = getDb();
  const photo = traveller.portraitPhotoId ? db.photos.find((p) => p.id === traveller.portraitPhotoId && p.mapId === map.id) : null;
  const account = traveller.userId ? db.users.find((u) => u.id === traveller.userId) : null;
  let shown = null;
  const uploaded = traveller.portraitPictureKey ? session.blobs.get(traveller.portraitPictureKey) : null;
  if (uploaded) {
    shown = {
      source: 'UPLOAD',
      photoId: null,
      url: uploaded,
      width: null,
      height: null,
      focusX: traveller.portraitFocusX ?? 0.5,
      focusY: traveller.portraitFocusY ?? 0.5,
      zoom: traveller.portraitZoom ?? 1,
    };
  } else if (photo && (photo.kind || 'PHOTO') === 'PHOTO' && (editor || !photo.hidden)) {
    shown = {
      source: 'MAP',
      photoId: photo.id,
      url: photoUrls(photo).display,
      width: photo.width ?? null,
      height: photo.height ?? null,
      focusX: traveller.portraitFocusX ?? 0.5,
      focusY: traveller.portraitFocusY ?? 0.5,
      zoom: traveller.portraitZoom ?? 1,
    };
  } else if (account?.image) {
    shown = { source: 'ACCOUNT', photoId: null, url: account.image, width: null, height: null, focusX: 0.5, focusY: 0.5, zoom: 1 };
  }
  const trips = db.trips.filter((t) => t.mapId === map.id && (t.travellerIds || []).includes(traveller.id));
  return {
    id: traveller.id,
    name: traveller.name,
    lastName: traveller.lastName ?? null,
    nationalityCode: traveller.nationalityCode ?? null,
    birthCountryCode: traveller.birthCountryCode ?? null,
    favouriteCountryCode: traveller.favouriteCountryCode ?? null,
    homeCountryCode: traveller.homeCountryCode ?? null,
    ...(editor ? { birthDate: traveller.birthDate ?? null } : {}),
    issuedOn: String(traveller.createdAt ?? map.createdAt ?? '').slice(0, 10) || null,
    travellingSince: travellingSince(trips),
    photo: shown,
    signature: traveller.signature ?? null,
  };
}

/**
 * The whole passport, as `role` may see it (the server's buildPassport): one per map, everyone
 * on it in the one book, the owner and co-owners' pages first (29 Nov 2026)
 */
export function buildPassport(map, role) {
  const db = getDb();
  const editor = atLeast(role, 'EDITOR');
  const rows = db.travellers.filter((t) => t.mapId === map.id).sort((a, b) => a.position - b.position);
  const coOwnerIds = (db.mapMembers || []).filter((m) => m.mapId === map.id && m.role === 'CO_OWNER').map((m) => m.userId);
  const travellers = passportTravellerOrder(rows, [map.ownerId, ...coOwnerIds]).map((traveller) => passportTravellerView(traveller, map, { editor }));
  const visits = db.visits.filter((v) => v.mapId === map.id);
  const visitByCode = new Map(visits.map((v) => [v.countryCode, v]));
  // When each was marked (`createdAt`, as the server's; the seed's have none)
  const markedAt = (code) => visitByCode.get(code)?.createdAt ?? null;
  const visited = new Set(visits.filter((v) => COUNTED.has(v.status)).map((v) => v.countryCode));
  const stamps = mapStamps(map.id, { includeHidden: editor });

  // Each country's earliest photo on the map (when it was taken)
  const firstPhotoAt = new Map();
  for (const photo of db.photos) {
    if (photo.mapId !== map.id || !photo.countryCode || (photo.hidden && !editor)) continue;
    const at = shotAt(photo);
    if (!firstPhotoAt.has(photo.countryCode) || time(at) < time(firstPhotoAt.get(photo.countryCode))) firstPhotoAt.set(photo.countryCode, at);
  }
  // The earlier of its first photo and the first visit as set, as the server's
  const enteredOn = (code) => earliestOf(firstPhotoAt.get(code), visitByCode.get(code)?.firstVisitedOn);

  // The pages: every country marked visited or lived, plus any with a stamp, in the order
  // they were visited, an undated one on the day it was marked (utils/passport/passportOrder.js)
  // On a map that splits the UK, a UK landmark's page is its nation's (as the server)
  const placeOf = (landmark) => landmarkPlace(landmark, map.splitUk);
  const codes = new Set([...visited, ...stamps.map((s) => placeOf(s.landmark))]);
  const ordered = passportPageOrder(codes, { enteredOn, markedAt });

  // Each stamp's photo: the one picked (unless it's hidden from this caller), else the earliest
  const photoById = new Map(db.photos.map((p) => [p.id, p]));
  const covers = (db.landmarkCovers || []).filter((c) => c.mapId === map.id && photoById.has(c.photoId));
  const coverOf = new Map(covers.filter((c) => editor || !photoById.get(c.photoId).hidden).map((c) => [c.landmarkId, c.photoId]));
  const chosen = new Set(covers.map((c) => c.landmarkId));

  const pages = ordered.map((code) => {
    const onPage = stamps
      .filter((s) => placeOf(s.landmark) === code)
      .sort((a, b) => time(stampAt(a)) - time(stampAt(b)) || a.landmark.name.localeCompare(b.landmark.name));
    const stamped = new Set(onPage.map((s) => s.landmark.id));
    return {
      countryCode: code,
      // VISITED or LIVED; null on a page that has only stamps (even if marked "want to go")
      status: COUNTED.has(visitByCode.get(code)?.status) ? visitByCode.get(code).status : null,
      enteredOn: dateOnly(enteredOn(code)),
      stamps: onPage.map((s) => {
        const photo = photoById.get(coverOf.get(s.landmark.id)) || s.photo;
        return {
          landmarkId: s.landmark.id,
          name: s.landmark.name,
          isUnesco: s.landmark.isUnesco,
          stampedOn: dateOnly(stampAt(s)),
          photoCount: s.photoCount,
          // Ticked "been here" with no photo: a stamp with no picture
          ticked: !photo,
          photo: photo ? { id: photo.id, thumbUrl: photoThumbUrl(photo) } : null,
          // Editors: whether someone picked the photo (else it's the earliest)
          ...(editor ? { photoChosen: chosen.has(s.landmark.id) } : {}),
          // The map's moments at this landmark, oldest first (hidden ones for editors only)
          moments: (db.moments || [])
            .filter((m) => m.mapId === map.id && m.landmarkId === s.landmark.id && (editor || !m.hidden))
            .sort((a, b) => (a.happenedOn || '9999') < (b.happenedOn || '9999') ? -1 : (a.happenedOn || '9999') > (b.happenedOn || '9999') ? 1 : 0)
            .map((m) => ({ id: m.id, title: m.title, kind: m.kind, happenedOn: m.happenedOn, datePrecision: m.datePrecision })),
        };
      }),
      toStamp: LANDMARK_ROWS.filter((l) => placeOf(l) === code && !stamped.has(l.id)).map((l) => ({
        id: l.id,
        name: l.name,
        isUnesco: l.isUnesco,
      })),
    };
  });

  const counted = [...visited];
  const countries = counted.filter((code) => !isSpecialPlace(code) && !isRegion(code));
  // The back page's travel stats (16 Dec 2026), as the map's statistics count them
  const stats = mapStats(map, role);
  return {
    // The owner's plan picks the cover, as on the server
    map: {
      id: map.id,
      name: map.name,
      groupType: map.groupType,
      ownerName: userName(map.ownerId),
      plan: { id: planOf(mapPlanId(map)).id, name: planOf(mapPlanId(map)).name },
      // Home, on every traveller's page; whether the caller may change their photos and signatures
      homeCountryCode: homeOf({ homeCountryCode: map.homeCountryCode ?? null, ownerId: map.ownerId, travellers: rows }),
      canEdit: editor,
      // The cover's colour (26 Nov 2026) and lettering (27 Nov 2026; null: the plan's own) and
      // whether the caller may choose them
      passportColour: map.passportColour ?? null,
      passportLettering: map.passportLettering ?? null,
      canChooseCover: atLeast(role, 'CO_OWNER'),
      // The scrapbook's book (24 Dec 2026; null: not chosen yet) and whether the caller may choose it
      scrapbookDesign: map.scrapbookDesign ?? null,
      canChooseScrapbook: atLeast(role, 'CO_OWNER'),
    },
    travellers,
    pages,
    totals: {
      countries: countries.length,
      specialPlaces: counted.filter(isSpecialPlace).length,
      regions: counted.filter(isRegion).length,
      continents: new Set(counted.filter((code) => !isRegion(code)).map((code) => CONTINENT_BY_CODE.get(code)).filter(Boolean)).size,
      landmarks: stamps.length,
      unesco: stamps.filter((s) => s.landmark.isUnesco).length,
      unCountries: stats.unCountries,
      capitals: capitalCounts(tickedCapitalKeys(map.id)).capitals,
      flights: (db.flights || []).filter((f) => f.mapId === map.id).length,
      daysAway: stats.daysAway,
      distanceKm: stats.distanceKm,
    },
  };
}
