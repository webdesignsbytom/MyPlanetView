// The travel endpoints from docs/API.md. Each function returns the payload (`res.data.data`);
// errors keep the client's `friendlyMessage`.
import client from './client';
import {
  ACCEPT_INVITE_API,
  inviteApi,
  GOALS_API,
  LANDMARKS_API,
  MAPS_API,
  MAP_SETTINGS_API,
  MOMENTS_API,
  PHOTOS_API,
  PINS_API,
  SHARED_API,
  TRIPS_API,
} from '@/utils/constants/apiRoutes';

const data = (promise) => promise.then((res) => res.data?.data ?? {});
const query = (params) => {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== '') search.set(key, value);
  }
  const text = search.toString();
  return text ? `?${text}` : '';
};
const enc = encodeURIComponent;

// Reference data
// (The country list is static in the client: utils/map/countries.js mirrors GET /countries.)
export const getLandmarks = (countryCode) => data(client.get(`${LANDMARKS_API}${query({ country: countryCode })}`, false));

// Map settings (the viewer's own)
export const getMapSettings = () => data(client.get(MAP_SETTINGS_API));
export const putMapSettings = (mapSettings) => data(client.put(MAP_SETTINGS_API, { mapSettings }));

// Maps
export const getMyMaps = () => data(client.get(MAPS_API));
export const createMap = (body) => data(client.post(MAPS_API, body));
export const getMap = (mapId) => data(client.get(`${MAPS_API}/${enc(mapId)}`));
export const updateMap = (mapId, body) => data(client.patch(`${MAPS_API}/${enc(mapId)}`, body));
// Deleting puts the map in the bin for 30 days -> { message, deletedAt, purgeAt } (docs/API.md
// "Deleting a map"); the bin's maps you own or co-own -> { maps, days }; its owner restores one
// (402 with no free map slot), a co-owner keeps it (it becomes theirs) -> { map }
export const deleteMap = (mapId) => data(client.delete(`${MAPS_API}/${enc(mapId)}`));
export const getDeletedMaps = () => data(client.get(`${MAPS_API}/deleted`));
export const restoreMap = (mapId) => data(client.post(`${MAPS_API}/${enc(mapId)}/restore`, {}));
export const keepMap = (mapId) => data(client.post(`${MAPS_API}/${enc(mapId)}/keep`, {}));
export const getMapStats = (mapId) => data(client.get(`${MAPS_API}/${enc(mapId)}/stats`));
// A landmark ticked "been here", or not (docs/API.md "Collecting")
export const tickLandmark = (mapId, landmarkId) => data(client.put(`${MAPS_API}/${enc(mapId)}/landmarks/${enc(landmarkId)}/been`, {}));
export const untickLandmark = (mapId, landmarkId) => data(client.delete(`${MAPS_API}/${enc(mapId)}/landmarks/${enc(landmarkId)}/been`));
// The day a tick was there, set or cleared (2 Jan 2027: the year in travel counts it) -> { landmarkId, beenOn }
export const setLandmarkBeenOn = (mapId, landmarkId, beenOn) =>
  data(client.patch(`${MAPS_API}/${enc(mapId)}/landmarks/${enc(landmarkId)}/been`, { beenOn: beenOn || null }));
// A capital city ticked "been here", or not, and the capitals the map's photos say it's been to
// (editors; docs/API.md "Capital cities")
export const tickCapital = (mapId, capitalKey) => data(client.put(`${MAPS_API}/${enc(mapId)}/capitals/${enc(capitalKey)}/been`, {}));
export const untickCapital = (mapId, capitalKey) => data(client.delete(`${MAPS_API}/${enc(mapId)}/capitals/${enc(capitalKey)}/been`));
export const getCapitalSuggestions = (mapId) => data(client.get(`${MAPS_API}/${enc(mapId)}/capitals/suggestions`));
// Strings between places (docs/API.md "Strings"): tie one -> { string }; the automatic ones
// -> { strings, added, full }; untie one -> { removed: id }; untie them all -> { removed: count }.
// Each of a `kind`, VISITED or PLANNED (25 Nov 2026)
export const tieMapString = (mapId, from, to, kind = 'VISITED') => data(client.post(`${MAPS_API}/${enc(mapId)}/strings`, { from, to, kind }));
export const tieAutoMapStrings = (mapId, kind = 'VISITED') => data(client.post(`${MAPS_API}/${enc(mapId)}/strings/auto`, { kind }));
export const untieMapString = (mapId, stringId) => data(client.delete(`${MAPS_API}/${enc(mapId)}/strings/${enc(stringId)}`));
export const untieAllMapStrings = (mapId, kind = 'VISITED') => data(client.delete(`${MAPS_API}/${enc(mapId)}/strings`, true, { params: { kind } }));
// One year of a map (docs/API.md "Year in travel") -> { recap }
export const getYearRecap = (mapId, year) => data(client.get(`${MAPS_API}/${enc(mapId)}/recap/${enc(year)}`));
// ...or between two days, `to` not included (the year since a birthday; 8 Dec 2026) -> { recap }
export const getRangeRecap = (mapId, { from, to }) => data(client.get(`${MAPS_API}/${enc(mapId)}/recap${query({ from, to })}`));
// A map's own design for a map style (docs/API.md "Map designs"):
// { style, shown?, countries?, names?, grid?, hover? } -> { design }
export const updateMapDesign = (mapId, body) => data(client.patch(`${MAPS_API}/${enc(mapId)}/design`, body));
// Its sea picture: presign ({ contentType, bytes } -> { key, upload }), save ({ key, style } ->
// { design }), remove (that style's)
export const presignDesignPicture = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/design/picture/presign`, body));
export const saveDesignPicture = (mapId, style, key) => data(client.put(`${MAPS_API}/${enc(mapId)}/design/picture`, { key, style }));
export const removeDesignPicture = (mapId, style) =>
  data(client.delete(`${MAPS_API}/${enc(mapId)}/design/picture${query({ style })}`));
// The owner's main (included) map; the old one becomes an extra map
export const makeMainMap = (mapId) => data(client.post(`${MAPS_API}/${enc(mapId)}/main`, {}));
// Put a map on the owner's plan (a paid extra map's slot), or take it back -> { map } (its `tier` says where it is)
export const upgradeMap = (mapId) => data(client.post(`${MAPS_API}/${enc(mapId)}/upgrade`, {}));
export const cancelMapUpgrade = (mapId) => data(client.delete(`${MAPS_API}/${enc(mapId)}/upgrade`));
// Hand the map to someone already on it -> { map } (as an editor sees it when you stay)
export const transferMap = (mapId, { userId, stayAsEditor = true }) =>
  data(client.post(`${MAPS_API}/${enc(mapId)}/transfer`, { userId, stayAsEditor }));

// Travellers
export const createTraveller = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/travellers`, body));
export const updateTraveller = (mapId, travellerId, body) =>
  data(client.patch(`${MAPS_API}/${enc(mapId)}/travellers/${enc(travellerId)}`, body));
export const deleteTraveller = (mapId, travellerId) =>
  data(client.delete(`${MAPS_API}/${enc(mapId)}/travellers/${enc(travellerId)}`));

// Countries visited
export const putVisit = (mapId, countryCode, body) =>
  data(client.put(`${MAPS_API}/${enc(mapId)}/visits/${enc(countryCode)}`, body));
export const deleteVisit = (mapId, countryCode) =>
  data(client.delete(`${MAPS_API}/${enc(mapId)}/visits/${enc(countryCode)}`));

// Trips
export const getMapTrips = (mapId) => data(client.get(`${MAPS_API}/${enc(mapId)}/trips`));
export const createTrip = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/trips`, body));
export const getTripsSharedWithMe = () => data(client.get(`${TRIPS_API}/shared-with-me`));
export const getTrip = (tripId) => data(client.get(`${TRIPS_API}/${enc(tripId)}`));
export const updateTrip = (tripId, body) => data(client.patch(`${TRIPS_API}/${enc(tripId)}`, body));
export const deleteTrip = (tripId) => data(client.delete(`${TRIPS_API}/${enc(tripId)}`));
export const putTripTravellers = (tripId, travellerIds) =>
  data(client.put(`${TRIPS_API}/${enc(tripId)}/travellers`, { travellerIds }));
export const createStop = (tripId, body) => data(client.post(`${TRIPS_API}/${enc(tripId)}/stops`, body));
export const updateStop = (tripId, stopId, body) =>
  data(client.patch(`${TRIPS_API}/${enc(tripId)}/stops/${enc(stopId)}`, body));
export const deleteStop = (tripId, stopId) => data(client.delete(`${TRIPS_API}/${enc(tripId)}/stops/${enc(stopId)}`));
export const reorderStops = (tripId, stopIds) => data(client.put(`${TRIPS_API}/${enc(tripId)}/stops/order`, { stopIds }));
// Group trips: show a trip on one of your own maps ("Add to my map") -> { trip }, or take it off
export const addTripToMap = (tripId, mapId) => data(client.post(`${TRIPS_API}/${enc(tripId)}/maps`, { mapId }));
export const removeTripFromMap = (tripId, mapId) =>
  data(client.delete(`${TRIPS_API}/${enc(tripId)}/maps/${enc(mapId)}`));

// Moments: a page of a map's, a trip's or a share link's moments, in date order
// (`country` and, on a map or a share link, `tripId` filter) -> { moments, nextCursor }.
// `anniversary` ("YYYY-MM-DD", the viewer's today): instead, the moments dated to that day in
// an earlier year, newest first (21 Nov 2026)
export const getMomentPage = ({ mapId, tripId, shareCode, country, cursor, limit, anniversary }) => {
  const filters = query({ country, cursor, limit, anniversary, tripId: mapId || shareCode ? tripId : undefined });
  if (shareCode) return data(client.get(`${SHARED_API}/${enc(shareCode)}/moments${filters}`));
  if (mapId) return data(client.get(`${MAPS_API}/${enc(mapId)}/moments${filters}`));
  return data(client.get(`${TRIPS_API}/${enc(tripId)}/moments${filters}`));
};
export const createMoment = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/moments`, body));
export const updateMoment = (momentId, body) => data(client.patch(`${MOMENTS_API}/${enc(momentId)}`, body));
export const deleteMoment = (momentId) => data(client.delete(`${MOMENTS_API}/${enc(momentId)}`));

// Country maps (docs/API.md "Country maps"): one country's states visited and pins, on a map
// or through its share link (`source`: { mapId } or { shareCode }), and the changes
const countryMapBase = ({ mapId, shareCode }) => (shareCode ? `${SHARED_API}/${enc(shareCode)}` : `${MAPS_API}/${enc(mapId)}`);

/**
 * Every country ticket's first pages at once (docs/API.md "Country lists"): `photos` and
 * `moments` are lists of codes, `limit`/`display` the photo list's, `momentLimit` the moment
 * list's. -> `{ photos: { [code]: { photos, nextCursor } }, moments: { [code]: { moments, nextCursor } } }`
 */
export const getCountryLists = (source, { photos = [], moments = [], limit, display, momentLimit }) =>
  data(
    client.get(
      `${countryMapBase(source)}/country-lists${query({
        photos: photos.length ? photos.join(',') : undefined,
        moments: moments.length ? moments.join(',') : undefined,
        limit,
        display: display ? 1 : undefined,
        momentLimit,
      })}`,
    ),
  );
// -> { subdivisions: [{ code, status }] }
export const getSubdivisions = (source, country) => data(client.get(`${countryMapBase(source)}/subdivisions${query({ country })}`));
// -> { subdivision, implied }: the visits it brought (its country, a region)
export const setSubdivision = (mapId, code, status) => data(client.put(`${MAPS_API}/${enc(mapId)}/subdivisions/${enc(code)}`, { status }));
export const clearSubdivision = (mapId, code) => data(client.delete(`${MAPS_API}/${enc(mapId)}/subdivisions/${enc(code)}`));
// -> { pins: [{ id, name, countryCode, latitude, longitude, visitCount, latestVisit, hidden? }] }
export const getPins = (source, country) => data(client.get(`${countryMapBase(source)}/pins${query({ country })}`));
// -> { pin } with its visits, newest first
export const getPin = (source, pinId) =>
  data(client.get(source.shareCode ? `${SHARED_API}/${enc(source.shareCode)}/pins/${enc(pinId)}` : `${PINS_API}/${enc(pinId)}`));
// -> { pins: [pin] }: every pin on the map with its visits, each as getPin gives it (8 Dec 2026)
export const getPinDetails = (source) => data(client.get(`${countryMapBase(source)}/pin-details`));
export const createPin = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/pins`, body));
export const updatePin = (pinId, body) => data(client.patch(`${PINS_API}/${enc(pinId)}`, body));
export const deletePin = (pinId) => data(client.delete(`${PINS_API}/${enc(pinId)}`));
export const addPinVisit = (pinId, body) => data(client.post(`${PINS_API}/${enc(pinId)}/visits`, body));
export const updatePinVisit = (pinId, visitId, body) => data(client.patch(`${PINS_API}/${enc(pinId)}/visits/${enc(visitId)}`, body));
export const deletePinVisit = (pinId, visitId) => data(client.delete(`${PINS_API}/${enc(pinId)}/visits/${enc(visitId)}`));

// Photos: a page of a map's, a trip's or a share link's photos (`unplaced`: only those with no
// country). The slideshows (docs/API.md, "Slideshows") pass `order` ('taken', or 'shuffle'
// with a `seed`) and `display` (each photo also carries its displayUrl). "Print or download"
// passes `best` (editors only, never a share link; docs/API.md "Downloads"): each photo
// carries its best copy's link, type and size. `landmark` lists only the photos confirmed
// as that landmark, in any country (the passport's stamp photo picker). The photo album
// (docs/API.md "Photo folders") passes `order: 'recent'` (newest taken first) and `tripId: 'none'`
// (the photos on no trip), on a map or through its link.
// The album's search (docs/API.md "Photo tags and search"; 15 Dec 2026) narrows any of them by a
// `tag` (any capitals), words in a caption (`q`), a moment's kind (`momentKind`) or a One Shot (`oneShot`).
export const getPhotoPage = ({ mapId, tripId, shareCode, country, unplaced, landmark, cursor, limit, order, seed, display, best, shotFrom, shotTo, tag, q, momentKind, oneShot }) => {
  const filters = query({
    country,
    tag,
    q,
    momentKind,
    oneShot,
    // Shot between two days, `shotTo` not included (a year's slideshow; 8 Dec 2026)
    shotFrom,
    shotTo,
    unplaced: unplaced ? 1 : undefined,
    landmark,
    cursor,
    limit,
    tripId: (mapId || shareCode) && tripId ? tripId : undefined,
    order,
    seed: order === 'shuffle' ? seed : undefined,
    display: display ? 1 : undefined,
    best: best ? 1 : undefined,
  });
  if (shareCode) return data(client.get(`${SHARED_API}/${enc(shareCode)}/photos${filters}`));
  if (mapId) return data(client.get(`${MAPS_API}/${enc(mapId)}/photos${filters}`));
  return data(client.get(`${TRIPS_API}/${enc(tripId)}/photos${filters}`));
};
// The photo album's folders (docs/API.md "Photo folders"): a map's photos counted by country and
// trip -> { total, countries, unplaced, trips, noTrip, groups }, on a map or through its link
export const getPhotoGroups = ({ mapId, shareCode }) =>
  shareCode
    ? data(client.get(`${SHARED_API}/${enc(shareCode)}/photo-groups`))
    : data(client.get(`${MAPS_API}/${enc(mapId)}/photo-groups`));
// A map's photo tags with how many photos have each (docs/API.md "Photo tags and search") ->
// { tags: [{ tag, count }] }, on a map or through its link; what a search finds -> { results:
// [{ kind, value, label, count }] }; and the map's editors tagging many photos at once, renaming
// and deleting a tag across the map (each answering the map's tags as they are now)
const tagsPath = ({ mapId, shareCode }) => (shareCode ? `${SHARED_API}/${enc(shareCode)}/tags` : `${MAPS_API}/${enc(mapId)}/tags`);
export const getPhotoTags = (source) => data(client.get(tagsPath(source)));
export const searchPhotos = ({ mapId, shareCode }, q) =>
  data(client.get(`${shareCode ? `${SHARED_API}/${enc(shareCode)}` : `${MAPS_API}/${enc(mapId)}`}/photo-search${query({ q })}`));
export const tagPhotos = (mapId, tag, photoIds) => data(client.post(tagsPath({ mapId }), { tag, photoIds }));
export const renamePhotoTag = (mapId, from, to) => data(client.patch(tagsPath({ mapId }), { from, to }));
export const deletePhotoTag = (mapId, tag) => data(client.delete(`${tagsPath({ mapId })}${query({ tag })}`));
// The landmarks and One Shots seen on a trip (docs/API.md "Seen on a trip") -> { landmarks, oneShots }
export const getTripSeen = ({ tripId, shareCode }) =>
  shareCode ? data(client.get(`${SHARED_API}/${enc(shareCode)}/seen`)) : data(client.get(`${TRIPS_API}/${enc(tripId)}/seen`));
export const getPhoto = (photoId, { shareCode } = {}) =>
  shareCode
    ? data(client.get(`${SHARED_API}/${enc(shareCode)}/photos/${enc(photoId)}`))
    : data(client.get(`${PHOTOS_API}/${enc(photoId)}`));
// Which of the chosen files are on the map already ({ hashes, tripId? } -> { hashes }; docs/API.md
// "Uploading"; 2 Jan 2027, finding 33: utils/photos/duplicatePhotos.js)
export const checkPhotoDuplicates = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/photos/duplicates`, body));
export const presignPhoto = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/photos/presign`, body));
export const createPhoto = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/photos`, body));
// Videos (First Class; docs/API.md "Videos"): start an upload to Mux
// ({ bytes, contentType, durationS, tripId?, countryCode? } -> { photoId, uploadUrl, ticket,
// expiresAt }), then, once the file is there, save it ({ ticket, countryCode?, caption?, takenAt? })
export const startVideoUpload = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/videos/upload`, body));
export const saveVideo = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/videos`, body));
export const updatePhoto = (photoId, body) => data(client.patch(`${PHOTOS_API}/${enc(photoId)}`, body));
export const deletePhoto = (photoId) => data(client.delete(`${PHOTOS_API}/${enc(photoId)}`));
// Rearranging: put the photo straight after `afterId` in its country's ('country') or its
// trip's ('trip') gallery, or first there when `afterId` is null
export const movePhoto = (photoId, { gallery, afterId }) =>
  data(client.post(`${PHOTOS_API}/${enc(photoId)}/move`, { gallery, afterId: afterId ?? null }));
export const addPhotoLandmark = (photoId, landmarkId) =>
  data(client.post(`${PHOTOS_API}/${enc(photoId)}/landmarks`, { landmarkId }));
export const confirmPhotoLandmark = (photoId, landmarkId) =>
  data(client.patch(`${PHOTOS_API}/${enc(photoId)}/landmarks/${enc(landmarkId)}`, { confirmed: true }));
export const removePhotoLandmark = (photoId, landmarkId) =>
  data(client.delete(`${PHOTOS_API}/${enc(photoId)}/landmarks/${enc(landmarkId)}`));

// Sharing: resource is 'maps' or 'trips'
const resourceBase = (resource, id) => `${resource === 'trips' ? TRIPS_API : MAPS_API}/${enc(id)}`;
export const getSharing = (resource, id) => data(client.get(`${resourceBase(resource, id)}/sharing`));
export const updateSharing = (resource, id, linkAccess) =>
  data(client.patch(`${resourceBase(resource, id)}/sharing`, { linkAccess }));
export const resetShareLink = (resource, id) => data(client.post(`${resourceBase(resource, id)}/sharing/reset-link`, {}));
export const addMember = (resource, id, body) => data(client.post(`${resourceBase(resource, id)}/members`, body));
export const updateMember = (resource, id, userId, role) =>
  data(client.patch(`${resourceBase(resource, id)}/members/${enc(userId)}`, { role }));
export const removeMember = (resource, id, userId) =>
  data(client.delete(`${resourceBase(resource, id)}/members/${enc(userId)}`));
export const cancelInvite = (resource, id, inviteId) =>
  data(client.delete(`${resourceBase(resource, id)}/invites/${enc(inviteId)}`));
export const acceptInvite = (token) => data(client.post(ACCEPT_INVITE_API, { token }));
// What an invite is for, before signing in: { invite: { email, role, kind, id, name, invitedBy, travellerName, expiresAt } }
export const getInvite = (token) => data(client.get(inviteApi(token)));

// Share links (no sign-in needed; cookies still go, so members get their own role)
export const openShareCode = (code) => data(client.get(`${SHARED_API}/${enc(code)}`));

// The passport, badges and goals (docs/API.md, "Passport", "Badges and goals"). With a
// `shareCode`, through the map's share link (read only).
const mapOrShared = ({ mapId, shareCode }, what) =>
  shareCode ? `${SHARED_API}/${enc(shareCode)}/${what}` : `${MAPS_API}/${enc(mapId)}/${what}`;
// Ticking several countries at once (the map's "Where have you been?"; 22 Nov 2026), those of
// them lived in (`livedCodes`, 14 Dec 2026), and the photo scan's countries with their first
// visits (`firstVisits`: code -> YYYY-MM-DD; job 17) -> { added, dated }
export const quickFillVisits = (mapId, countryCodes, firstVisits, livedCodes) =>
  data(
    client.post(`${MAPS_API}/${enc(mapId)}/visits/quick-fill`, {
      countryCodes,
      ...(livedCodes?.length ? { livedCodes } : {}),
      ...(firstVisits ? { firstVisits } : {}),
    }),
  );
// One per map, everyone on it in the one book (29 Nov 2026)
// `asViewer` (job 8: the passport video): as a viewer sees it, hidden photos neither stamping nor counting
export const getPassport = (where, { asViewer = false } = {}) =>
  asViewer && !where.shareCode
    ? data(client.get(mapOrShared(where, 'passport'), true, { params: { as: 'viewer' } }))
    : data(client.get(mapOrShared(where, 'passport')));
// A traveller's passport photo and signature (25 Nov 2026; docs/API.md "Passport"): any of
// `{ photo: { photoId, focusX, focusY, zoom } | null, signature: path | null }` -> `{ traveller }`
export const updateTravellerPassport = (mapId, travellerId, body) =>
  data(client.patch(`${MAPS_API}/${enc(mapId)}/travellers/${enc(travellerId)}/passport`, body));
// A passport photo uploaded for the traveller alone (11 Dec 2026): { contentType, bytes } -> { key, upload };
// then saved with updateTravellerPassport's `photo: { key, focusX, focusY, zoom }`
export const presignTravellerPortrait = (mapId, travellerId, body) =>
  data(client.post(`${MAPS_API}/${enc(mapId)}/travellers/${enc(travellerId)}/passport/photo/presign`, body));
// Pets on the passport (1 Jan 2027; docs/API.md "Passport"): { name, animal, breed?, birthDate?,
// birthCountryCode?, homeCountryCode? } -> { pet }, as the passport shows it
export const createPet = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/pets`, body));
// Any of those, or `photo` as a traveller's passport photo -> { pet }
export const updatePet = (mapId, petId, body) => data(client.patch(`${MAPS_API}/${enc(mapId)}/pets/${enc(petId)}`, body));
export const deletePet = (mapId, petId) => data(client.delete(`${MAPS_API}/${enc(mapId)}/pets/${enc(petId)}`));
// A passport photo uploaded for the pet alone: { contentType, bytes } -> { key, upload }; then saved
// with updatePet's `photo: { key, focusX, focusY, zoom }`
export const presignPetPhoto = (mapId, petId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/pets/${enc(petId)}/photo/presign`, body));
// A stamp's photo isn't chosen in the passport any more (24 Nov 2026, the user's wish): the
// server's PUT|DELETE …/passport/stamps/:landmarkId/photo stay, unused by the site
// -> { badges, newlyEarned } (the owner and editors award as they load)
export const getBadges = (where) => data(client.get(mapOrShared(where, 'badges')));
// What earned a badge (27 Nov 2026): `{ story }`, the things it counts in order and the one that
// earned it; `travellerId`: one traveller's travel badge, from their trips
export const getBadgeStory = (where, key, { travellerId = null } = {}) =>
  data(client.get(`${mapOrShared(where, `badges/${enc(key)}`)}${query({ traveller: travellerId || undefined })}`));
// Every earned badge's story at once (8 Dec 2026): `{ stories: { key: story }, travellers: { id: { key: story } } }`
export const getBadgeStories = (where) => data(client.get(mapOrShared(where, 'badge-stories')));
// Life's One Shots (docs/API.md "Life's One Shots"): the ticks (and, for editors, what the
// flights suggest), one ticked or changed (`{ oneShot, created, countryCode }`), one taken off
export const getOneShots = (where) => data(client.get(mapOrShared(where, 'one-shots')));
export const saveOneShot = (mapId, itemKey, body) => data(client.put(`${MAPS_API}/${enc(mapId)}/one-shots/${enc(itemKey)}`, body));
export const deleteOneShot = (mapId, itemKey) => data(client.delete(`${MAPS_API}/${enc(mapId)}/one-shots/${enc(itemKey)}`));
// The bucket list (docs/API.md "Bucket list"): -> { items, progress }; an item ticked off by a
// moment (createMoment with `bucketItemId`), the tick taken off by deleting it
const bucketListUrl = (mapId, rest = '') => `${MAPS_API}/${enc(mapId)}/bucket-list${rest}`;
export const getBucketList = (mapId) => data(client.get(bucketListUrl(mapId)));
export const addBucketItem = (mapId, body) => data(client.post(bucketListUrl(mapId), body));
export const updateBucketItem = (mapId, itemId, body) => data(client.patch(bucketListUrl(mapId, `/${enc(itemId)}`), body));
export const deleteBucketItem = (mapId, itemId) => data(client.delete(bucketListUrl(mapId, `/${enc(itemId)}`)));
export const reorderBucketList = (mapId, itemIds) => data(client.put(bucketListUrl(mapId, '/order'), { itemIds }));
// -> { goals, newlyAchieved }
export const getGoals = (where) => data(client.get(mapOrShared(where, 'goals')));
export const createGoal = (mapId, body) => data(client.post(`${MAPS_API}/${enc(mapId)}/goals`, body));
export const updateGoal = (goalId, body) => data(client.patch(`${GOALS_API}/${enc(goalId)}`, body));
export const deleteGoal = (goalId) => data(client.delete(`${GOALS_API}/${enc(goalId)}`));
