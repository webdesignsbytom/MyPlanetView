// What the travel routes send back, shaped by the caller's role.
import {
  canDeleteTrip,
  canEdit,
  canManage,
  canManageSharing,
  canSeeLocation,
  canSeeMomentPhoto,
  canSeePhoto,
  canView,
} from '../../utils/access.js';
import { toDateOnly } from '../../utils/travelValidation.js';
import { buildMapStats } from '../../utils/mapStats.js';
import { homeOf } from '../../utils/travelStats.js';
import { bestCopySize } from '../../utils/planLimits.js';
import { signPhotoUrl } from '../../services/s3/mediaService.js';
import { videoPlayback } from '../../services/stream/videos.js';
import {
  countMapPhotos,
  countMapTrips,
  findCompletedTripsForStats,
  findMapStatsRow,
  findMapStampedLandmarkIds,
  findMapTravellers,
  findMapVisitsForStats,
} from '../../domain/maps.js';
import { findTickedLandmarks } from '../../domain/landmarkVisits.js';
import { findFlightsForDistance } from '../../domain/flights.js';
import { continentsByCode, placePositions, worldCountryTotals } from './countries.js';
import { spotView } from '../../utils/momentSpots.js';
import { mapOwnTravellerIds } from '../../utils/mapPeople.js';
import { photoFileName } from '../../utils/dataExport.js';

const keyOf = (photo, size) => photo.variants?.find((v) => v.size === size)?.media?.key ?? null;
const signed = async (key) => (key ? signPhotoUrl(key) : null);
// The viewer's download: signed to be saved ("attachment"), not opened, as a link's
// `download` is ignored across sites; named by the key's extension (buildPhotoKey's type)
const signedDownload = async (photo, key) => {
  if (!key) return null;
  const ext = /\.([a-z0-9]+)$/i.exec(key)?.[1]?.toLowerCase();
  return signPhotoUrl(key, { downloadAs: photoFileName(photo, ext) });
};

/**
 * The best copy kept, for the download lists (`best=1`, editors only; docs/API.md
 * "Downloads"): `{ copy: 'ORIGINAL'|'PRINT', url, contentType, bytes, width, height }`,
 * or null (a video: Mux keeps no file to hand back; an old photo saved with neither).
 */
async function bestFile(photo) {
  if (photo.kind === 'VIDEO') return null;
  const copy = bestCopySize((photo.variants ?? []).map((v) => v.size));
  const variant = copy ? photo.variants.find((v) => v.size === copy) : null;
  if (!variant?.media?.key) return null;
  return {
    copy,
    url: await signPhotoUrl(variant.media.key),
    contentType: variant.media.contentType,
    bytes: variant.media.bytes ?? null,
    width: variant.width,
    height: variant.height,
  };
}

/**
 * A photo in a list: thumbnail only, unless the list asked for the DISPLAY copy too
 * (the slideshows) or the best copy (`withBest`, the download lists); viewers see
 * confirmed landmarks only.
 */
export async function photoListItem(photo, role) {
  const editor = canEdit(role);
  const best = photo.withBest && editor ? { best: await bestFile(photo) } : {};
  if (photo.kind === 'VIDEO') return { ...videoListItem(photo, role), ...best };
  const displayKey = keyOf(photo, 'DISPLAY');
  return {
    id: photo.id,
    kind: 'PHOTO',
    durationS: null,
    caption: photo.caption,
    // Its tags, for everyone who sees it, as its caption (15 Dec 2026)
    tags: photo.tags ?? [],
    takenAt: photo.takenAt,
    // When it was added (the photo album's "Today", "Last 7 days"; 17 Dec 2026)
    addedAt: photo.createdAt ?? null,
    countryCode: photo.countryCode,
    tripId: photo.tripId,
    width: photo.width,
    height: photo.height,
    thumbUrl: await signed(keyOf(photo, 'THUMB')),
    ...(displayKey ? { displayUrl: await signed(displayKey) } : {}),
    landmarks: photo.landmarks
      .filter((l) => editor || l.confirmed)
      .map((l) => ({ id: l.landmark.id, name: l.landmark.name, confirmed: l.confirmed })),
    ...(editor ? { hidden: photo.hidden } : {}),
    ...best,
  };
}

/**
 * A video in a list (docs/API.md "Videos"): it lives in Mux, so its pictures
 * are Mux's thumbnails and it plays from Mux's HLS link, each signed for the hour.
 * Only a READY video has them (viewers never get any other); editors also get `videoState`.
 * `displayUrl` and `videoUrl` come with the slideshow lists' DISPLAY copy, as for photos.
 */
function videoListItem(photo, role) {
  const editor = canEdit(role);
  const playback = photo.videoState === 'READY' ? videoPlayback(photo) : null;
  // Set by photoPage for the slideshows' lists (`display=1`)
  const withDisplay = Boolean(photo.withDisplay);
  return {
    id: photo.id,
    kind: 'VIDEO',
    durationS: photo.durationS ?? null,
    caption: photo.caption,
    tags: photo.tags ?? [],
    takenAt: photo.takenAt,
    addedAt: photo.createdAt ?? null,
    countryCode: photo.countryCode,
    tripId: photo.tripId,
    width: photo.width,
    height: photo.height,
    thumbUrl: playback ? playback.thumbnail(400) : null,
    ...(withDisplay && playback ? { displayUrl: playback.thumbnail(1080), videoUrl: playback.hls } : {}),
    landmarks: [],
    ...(editor ? { hidden: photo.hidden, videoState: photo.videoState } : {}),
  };
}

/** One opened video: its poster and playback link (READY only), never coordinates or files. */
function videoDetailView(photo, role) {
  const playback = photo.videoState === 'READY' ? videoPlayback(photo) : null;
  return {
    ...videoListItem(photo, role),
    displayUrl: playback ? playback.thumbnail(1080) : null,
    videoUrl: playback ? playback.hls : null,
    ...(canSeeLocation(role) ? { latitude: null, longitude: null, originalUrl: null, bestCopy: null } : {}),
  };
}

/**
 * One opened photo: display size, plus for editors the best copy kept and its position.
 * `originalUrl` is the ORIGINAL (Business and First Class maps), else the PRINT copy
 * (Economy), and `bestCopy` says which (null when the photo has neither).
 */
export async function photoDetailView(photo, role) {
  if (photo.kind === 'VIDEO') return videoDetailView(photo, role);
  const base = await photoListItem(photo, role);
  const view = { ...base, displayUrl: await signed(keyOf(photo, 'DISPLAY')) };
  if (canSeeLocation(role)) {
    const bestCopy = bestCopySize((photo.variants ?? []).map((v) => v.size));
    view.originalUrl = await signedDownload(photo, bestCopy ? keyOf(photo, bestCopy) : null);
    view.bestCopy = bestCopy;
    view.latitude = photo.latitude;
    view.longitude = photo.longitude;
    view.landmarks = photo.landmarks.map((l) => ({
      id: l.landmark.id,
      name: l.landmark.name,
      confirmed: l.confirmed,
      source: l.source,
      distanceM: l.distanceM,
    }));
  }
  return view;
}

/** Hidden photos are left out of a page for viewers (the query already does it; this is a second check). */
export const visiblePhotos = (photos, role) => photos.filter((p) => canSeePhoto(role, p));

// A trip's map's travellers for its page: names, and whether each is one of the map's own people
const travellersOfMap = (map) => {
  const own = mapOwnTravellerIds(map.travellers, map);
  return map.travellers.map((t) => ({ id: t.id, name: t.name, ownsMap: own.has(t.id) }));
};

const coverThumb = async (trip, role) =>
  trip.coverPhoto && canSeePhoto(role, trip.coverPhoto) ? signed(trip.coverPhoto.variants?.[0]?.media?.key) : null;

/**
 * A trip in a list. `trip.counts` comes from domain/trips.js, which already left
 * hidden photos out for callers below editor.
 */
export async function tripSummary(trip, role) {
  return {
    id: trip.id,
    mapId: trip.mapId,
    title: trip.title,
    status: trip.status,
    startDate: toDateOnly(trip.startDate),
    endDate: toDateOnly(trip.endDate),
    coverThumbUrl: await coverThumb(trip, role),
    stopCount: trip.counts?.stops ?? 0,
    photoCount: trip.counts?.photos ?? 0,
    travellerIds: trip.travellers.map((t) => t.travellerId),
  };
}

/**
 * A group trip from another map in this map's list (docs/API.md "Group trips"). Someone
 * with a role on the trip (`canOpen`) gets its summary as well; anyone else only its
 * title, dates, status and countries: no cover, counts or travellers.
 */
export async function linkedTripSummary(trip, { canOpen, role = null }) {
  const limited = {
    id: trip.id,
    title: trip.title,
    status: trip.status,
    startDate: toDateOnly(trip.startDate),
    endDate: toDateOnly(trip.endDate),
    countryCodes: trip.countryCodes,
    linked: true,
    organiserMapName: trip.map.name,
    canOpen,
  };
  return canOpen ? { ...(await tripSummary(trip, role)), ...limited } : limited;
}

/**
 * One trip. `mapRole` is the caller's role on the trip's map: `canOpenMap` tells the
 * client whether to link back to it (a trip-only member can't open it), `canDelete`
 * whether to offer deleting the trip (the map's owner and editors only). Left out (a
 * share link), both are false. `uploadRules` (services/travel/plans.js) is added when
 * given: the trip routes give it to the trip's editors only. `myMaps` (`{ links:
 * [{ mapId, name, canRemove }], canAdd }`, the trip routes only) says which of the
 * caller's own maps show the trip, and whether they have one to add it to. `tripMember` (the
 * caller's own TripMember row, the trip routes only) sets `canLeave`.
 */
export async function tripDetailView(trip, role, { mapRole = null, uploadRules = null, myMaps = null, tripMember = null } = {}) {
  return {
    ...(uploadRules ? { uploadRules } : {}),
    id: trip.id,
    mapId: trip.mapId,
    mapName: trip.map.name,
    // The trip's map shows the UK as its four nations (its stops' places and the mini map)
    splitUk: Boolean(trip.map.splitUk),
    canOpenMap: canView(mapRole),
    canDelete: canDeleteTrip(mapRole),
    // Whether the caller is on the trip itself, so can take themselves off it (1 Jan 2027, the
    // browser test run's finding 39: a viewer of the map, not on the trip, was offered "Remove me
    // from this trip", which could only answer "That person doesn't have access"). Their own row
    // only: it says nothing about anyone else
    canLeave: Boolean(tripMember),
    // Whether the caller manages who has the trip: its map's owner, co-owners and, since 2 Jan 2027,
    // editors (canManageSharing; the user: "give editors sharing too"), never someone on the trip
    // alone, whose trip role can be EDITOR too, so the share box can't go by the role
    canManageSharing: canManageSharing(mapRole),
    // Its map's owner and co-owners can send a copy to someone who was there (docs/API.md "Sending a trip")
    canSendCopy: canManage(mapRole),
    onMyMaps: myMaps?.links ?? [],
    canAddToMyMap: myMaps?.canAdd ?? false,
    title: trip.title,
    description: trip.description,
    status: trip.status,
    startDate: toDateOnly(trip.startDate),
    endDate: toDateOnly(trip.endDate),
    coverPhotoId: trip.coverPhoto && canSeePhoto(role, trip.coverPhoto) ? trip.coverPhotoId : null,
    coverThumbUrl: await coverThumb(trip, role),
    role,
    travellerIds: trip.travellers.map((t) => t.travellerId),
    // Names for display (the trip's map's travellers), each saying whether it's one of the map's
    // own people (utils/mapPeople.js), never the account it's linked to
    travellers: travellersOfMap(trip.map),
    // People who came along who aren't on the map: names as typed (21 Dec 2026), for everyone who
    // sees the trip, as a moment's people met
    companions: trip.companions ?? [],
    stops: trip.stops.map((s) => ({
      id: s.id,
      position: s.position,
      countryCode: s.countryCode,
      landmarkId: s.landmarkId,
      landmarkName: s.landmark?.name ?? null,
      placeName: s.placeName,
      // The exact spot is GPS, so as a photo's location: editors only (2 Jan 2027). Left out, not
      // null, below that, so a viewer can't tell a stop has one
      ...(canSeeLocation(role) ? { latitude: s.latitude ?? null, longitude: s.longitude ?? null } : {}),
      arriveOn: toDateOnly(s.arriveOn),
      leaveOn: toDateOnly(s.leaveOn),
      notes: s.notes,
    })),
  };
}

export const visitView = (v) => ({
  countryCode: v.countryCode,
  status: v.status,
  source: v.source,
  firstVisitedOn: toDateOnly(v.firstVisitedOn),
  // The country's one note ("I want to visit here"), for everyone who can see the map
  notes: v.notes,
  // When it was marked (24 Nov 2026): with the first visit, the order the places were visited in
  // (the strings tied to a newly visited place, as the passport's pages)
  markedAt: v.createdAt ? new Date(v.createdAt).toISOString() : null,
});

/**
 * One moment (docs/API.md "Moments"). `role` decides `hidden` (editors only); `photoAccess`
 * (`{ mapRole, trip }`, see canSeeMomentPhoto) which of its photos the caller may see:
 * never a hidden one below editor, and only the trip's own through a trip. Never
 * coordinates: a landmark is its id and name.
 */
export async function momentView(moment, { role, photoAccess }) {
  const photos = moment.photos.map((p) => p.photo).filter((photo) => canSeeMomentPhoto(photo, photoAccess));
  return {
    id: moment.id,
    kind: moment.kind,
    title: moment.title,
    text: moment.text,
    happenedOn: toDateOnly(moment.happenedOn),
    datePrecision: moment.datePrecision,
    countryCode: moment.countryCode,
    landmark: moment.landmark ? { id: moment.landmark.id, name: moment.landmark.name } : null,
    placeName: moment.placeName,
    // Its pin: always for editors (with `shared`), else only when shared
    spot: spotView(moment, { canEdit: canEdit(role) }),
    tripId: moment.tripId,
    travellerIds: moment.travellers.map((t) => t.travellerId),
    // People met there who aren't on the map, by name as typed (15 Dec 2026)
    peopleMet: moment.peopleMet ?? [],
    photos: await Promise.all(photos.map(async (p) => ({ id: p.id, thumbUrl: await signed(keyOf(p, 'THUMB')) }))),
    ...(canEdit(role) ? { hidden: moment.hidden } : {}),
    // The bucket list item it ticks off (docs/API.md "Bucket list"), or null
    bucketItemId: moment.bucketItemId ?? null,
    createdAt: moment.createdAt,
  };
}

/**
 * A country map's pin in a list (docs/API.md "Country maps"): where it is, how many visits
 * and the latest one's date; `hidden` for editors only.
 */
export const pinSummaryView = (pin, { role }) => ({
  id: pin.id,
  name: pin.name,
  countryCode: pin.countryCode,
  latitude: pin.latitude,
  longitude: pin.longitude,
  visitCount: pin.visitCount,
  latestVisit: pin.latestVisit ? { visitedOn: toDateOnly(pin.latestVisit.visitedOn), datePrecision: pin.latestVisit.datePrecision } : null,
  ...(canEdit(role) ? { hidden: pin.hidden } : {}),
});

/**
 * One pin with its visits, newest first, each with the photos the caller may see (as a
 * moment's: never a hidden one below editor).
 */
export async function pinView(pin, { role }) {
  const photoAccess = { mapRole: role, trip: null };
  return {
    id: pin.id,
    name: pin.name,
    notes: pin.notes,
    countryCode: pin.countryCode,
    latitude: pin.latitude,
    longitude: pin.longitude,
    ...(canEdit(role) ? { hidden: pin.hidden } : {}),
    createdAt: pin.createdAt,
    visits: await Promise.all(
      pin.visits.map(async (visit) => ({
        id: visit.id,
        visitedOn: toDateOnly(visit.visitedOn),
        datePrecision: visit.datePrecision,
        notes: visit.notes,
        photos: await Promise.all(
          visit.photos
            .map((p) => p.photo)
            .filter((photo) => canSeeMomentPhoto(photo, photoAccess))
            .map(async (p) => ({ id: p.id, countryCode: p.countryCode, thumbUrl: await signed(keyOf(p, 'THUMB')) })),
        ),
      })),
    ),
  };
}

/**
 * What a map's stats need beyond its visits and travellers, counting only what the
 * caller may see. All side by side; continents come from the cached country list.
 */
export async function loadStatsCounts(mapId, role) {
  const includeHidden = canEdit(role);
  const [photoCount, stampedLandmarkIds, ticks, tripCount, completedTrips, continentByCode, positions, worldTotals, flights] = await Promise.all([
    countMapPhotos(mapId, { includeHidden }),
    findMapStampedLandmarkIds(mapId, { includeHidden }),
    findTickedLandmarks(mapId),
    countMapTrips(mapId),
    findCompletedTripsForStats(mapId),
    continentsByCode(),
    placePositions(),
    worldCountryTotals(),
    // The flight log's part of the distance travelled (2 Jan 2027: one rule on every page)
    findFlightsForDistance(mapId),
  ]);
  // The ids too: the map's reply marks those landmarks' pins (mapDetailView). A tick stamps
  // the passport as a photo does (23 Nov 2026), so the stats count both, each landmark once
  const tickedLandmarkIds = ticks.map((tick) => tick.landmarkId);
  const landmarkCount = new Set([...stampedLandmarkIds, ...tickedLandmarkIds]).size;
  // Each dated tick's day, 'YYYY-MM-DD' by landmark id (2 Jan 2027, the user: a tick gets the day
  // they were there, so the year in travel counts it; the landmark card shows and sets it)
  const tickedLandmarkDates = Object.fromEntries(ticks.filter((tick) => tick.beenOn).map((tick) => [tick.landmarkId, toDateOnly(tick.beenOn)]));
  return { photoCount, landmarkCount, stampedLandmarkIds, tickedLandmarkIds, tickedLandmarkDates, tripCount, completedTrips, continentByCode, positions, worldTotals, flights };
}

/**
 * Stats from a map's visits and travellers (`[{ id, name, userId, birthCountryCode }]`) and
 * loadStatsCounts; `splitUk`: the map counts the UK's nations one each (utils/ukNations.js);
 * `homeCountryCode` and `ownerId` find its home (utils/travelStats.js homeOf).
 */
export const statsFrom = ({ visits, travellers, splitUk = false, homeCountryCode = null, ownerId = null }, counts, { role = null } = {}) =>
  buildMapStats({
    visits,
    travellers,
    splitUk,
    ...counts,
    homeCountryCode: homeOf({ homeCountryCode, ownerId, travellers }),
    // Dates of birth are the editors' (23 Nov 2026): the share of a life away is theirs too
    showBirthDates: canEdit(role),
  });

/** Stats for a map, counting only what the caller may see (GET /maps/:mapId/stats). */
export async function loadMapStats(mapId, role) {
  const [visits, travellers, counts, row] = await Promise.all([
    findMapVisitsForStats(mapId),
    findMapTravellers(mapId),
    loadStatsCounts(mapId, role),
    findMapStatsRow(mapId),
  ]);
  return statsFrom({ visits, travellers, splitUk: Boolean(row?.splitUk), homeCountryCode: row?.homeCountryCode, ownerId: row?.ownerId }, counts, { role });
}
