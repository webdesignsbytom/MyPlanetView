// Opening a share link (/shared/<code>): anyone, signed in or not.
// Reads only, so nothing is logged; lookups are rate limited per IP.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse } from '../utils/responses/responses.js';
import { canEdit, canSeePhoto, canView, higherRole, linkRoleFor, mapRoleFor, tripRoleFor } from '../utils/access.js';
import { normaliseShareCode } from '../utils/shareCodes.js';
import { isUuid } from '../utils/travelValidation.js';
import { findMapAccessByShareCode } from '../domain/maps.js';
import { findTripAccessByShareCode } from '../domain/trips.js';
import { findPhotoAccess, findPhotoDetail } from '../domain/photos.js';
import { badRequest, forbidden, handler, notFound } from './helpers/travel.js';
import { photoDetailView } from './helpers/views.js';
import { mapDetailView } from './maps.js';
import { mapTripsView, tripView } from './trips.js';
import { photoBucketItems, photoPage } from './photos.js';
import { photoGroupsView, tripSeenView } from './photoGroups.js';
import { photoSearchView, photoTagsView } from './photoTags.js';
import { cleanSearchText } from '../utils/photoSearch.js';
import { momentPage } from './moments.js';
import { countryListPages } from './countryLists.js';
import { adsFor } from '../services/offers.js';
import { shareLinkInvite } from '../services/billing/referrals.js';
import { buildPassport } from '../services/travel/passport.js';
import { sendBadgeStories, sendBadgeStory } from './passport.js';
import { mapBadges, mapGoals } from '../services/travel/achievements.js';
import { mapOneShots } from '../services/travel/oneShots.js';
import { mapThemesView, themeAlbumPage } from './themes.js';
import { countryMapOf, pinDetail, pinDetails, pinList, subdivisionStatuses } from './countryMaps.js';

const D = DOMAINS.sharing;

/**
 * The map or trip a code opens, with the caller's role: a member keeps their
 * own role, anyone else gets VIEWER when the link is on. Null when neither.
 */
async function resolveCode(req) {
  const code = normaliseShareCode(req.params.code);
  if (!code) return null;
  const userId = req.user?.id;

  const map = await findMapAccessByShareCode(code, userId);
  if (map) {
    const role = higherRole(mapRoleFor(map, userId, map.members?.[0]), linkRoleFor(map.linkAccess));
    return role ? { kind: 'map', map, role } : null;
  }

  const trip = await findTripAccessByShareCode(code, userId);
  if (trip) {
    const memberRole = tripRoleFor(mapRoleFor(trip.map, userId, trip.map.members?.[0]), trip.members?.[0]);
    const role = higherRole(memberRole, linkRoleFor(trip.linkAccess));
    return role ? { kind: 'trip', trip, role } : null;
  }
  return null;
}

/**
 * The owner's first name and free month for someone signed out who opens their link
 * (docs/API.md "Where sign-ups come from"): `{ from, code }` or null. Never for a signed-in
 * caller, and a failure only leaves it out: the link still opens.
 */
const inviteFor = (req, ownerId) =>
  req.user ? null : shareLinkInvite(ownerId).catch((err) => {
    console.error('[SHARED] invite code not made:', err.message);
    return null;
  });

export const getSharedHandler = handler(D, 'Open share link', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared) return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);

  if (shared.kind === 'map') {
    // Group trips added to the map are listed with their limited fields only: a share
    // link never opens another map's trip
    const [map, trips, ads, invite] = await Promise.all([
      mapDetailView(shared.map.id, shared.role),
      mapTripsView(shared.map.id, shared.role, req.user?.id ?? null, { viaShareLink: true }),
      adsFor({ mapId: shared.map.id, viewerId: req.user?.id ?? null }),
      inviteFor(req, shared.map.ownerId),
    ]);
    return sendDataResponse(res, 200, { resource: 'map', id: shared.map.id, role: shared.role, map: { ...map, ads }, trips, invite });
  }
  const [trip, ads, invite] = await Promise.all([
    tripView(shared.trip.id, shared.role),
    adsFor({ mapId: shared.trip.mapId, viewerId: req.user?.id ?? null }),
    inviteFor(req, shared.trip.map.ownerId),
  ]);
  return sendDataResponse(res, 200, { resource: 'trip', id: shared.trip.id, role: shared.role, trip: { ...trip, ads }, invite });
});

export const getSharedPhotosHandler = handler(D, 'Open share link photos', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared) return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  const scope =
    shared.kind === 'map'
      ? { mapId: shared.map.id }
      : { mapId: shared.trip.mapId, tripId: shared.trip.id };
  // Never the best copies (`best=1`): those are for the map's own editors, on its own routes
  const result = await photoPage({ query: req.query || {}, ...scope, role: shared.role, allowBest: false });
  if (result.forbidden) return forbidden(req, res, D);
  if (result.error) return badRequest(req, res, D, result.error);
  return sendDataResponse(res, 200, result);
});

// A map link's photo folders (docs/API.md "Photo folders"): map links only, as a trip's page has
// no album of folders
export const getSharedPhotoGroupsHandler = handler(D, 'Open share link photo folders', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared || shared.kind !== 'map') return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  return sendDataResponse(res, 200, await photoGroupsView({ map: shared.map, role: shared.role }));
});

// A map link's photo tags and search (docs/API.md "Photo tags and search"): map links only, as
// the photo album is the map's; never a change
export const getSharedPhotoTagsHandler = handler(D, 'Open share link photo tags', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared || shared.kind !== 'map') return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  return sendDataResponse(res, 200, await photoTagsView({ map: shared.map, role: shared.role }));
});

export const getSharedPhotoSearchHandler = handler(D, 'Search share link photos', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared || shared.kind !== 'map') return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  const q = cleanSearchText(req.query?.q);
  if (!q) return badRequest(req, res, D, EVENT_MESSAGES.invalidPhotoSearch);
  return sendDataResponse(res, 200, await photoSearchView({ map: shared.map, role: shared.role, q }));
});

// A trip link's landmarks and One Shots seen (docs/API.md "Seen on a trip"): trip links only
export const getSharedTripSeenHandler = handler(D, 'Open share link trip seen', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared || shared.kind !== 'trip') return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  return sendDataResponse(res, 200, await tripSeenView({ tripId: shared.trip.id, role: shared.role }));
});

// A map link's country tickets, every first page in one reply (controllers/countryLists.js):
// one request against the link's browse limit instead of one per country. Map links only:
// a trip's page has no country tickets
export const getSharedCountryListsHandler = handler(D, 'Open share link country lists', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared || shared.kind !== 'map') return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  const result = await countryListPages({
    query: req.query || {},
    mapId: shared.map.id,
    role: shared.role,
    photoAccess: { mapRole: shared.role, trip: null },
  });
  if (result.error) return badRequest(req, res, D, result.error);
  return sendDataResponse(res, 200, result);
});

// The map's moments, or the trip's (with that trip's photos only); never hidden ones
// below editor
export const getSharedMomentsHandler = handler(D, 'Open share link moments', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared) return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  const scope =
    shared.kind === 'map'
      ? { mapId: shared.map.id, photoAccess: { mapRole: shared.role, trip: null } }
      : {
          mapId: shared.trip.mapId,
          tripId: shared.trip.id,
          photoAccess: { mapRole: null, trip: { id: shared.trip.id, role: shared.role } },
        };
  const result = await momentPage({ query: req.query || {}, ...scope, role: shared.role });
  if (result.error) return badRequest(req, res, D, result.error);
  return sendDataResponse(res, 200, result);
});

export const getSharedPhotoHandler = handler(D, 'Open share link photo', async (req, res) => {
  const shared = await resolveCode(req);
  if (!shared) return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  const photo = isUuid(req.params.photoId) ? await findPhotoAccess(req.params.photoId, null) : null;
  const inScope =
    photo &&
    (shared.kind === 'map' ? photo.mapId === shared.map.id : photo.tripId === shared.trip.id);
  if (!inScope || !canView(shared.role) || !canSeePhoto(shared.role, photo)) {
    return notFound(req, res, D, EVENT_MESSAGES.photoNotFound);
  }
  const view = await photoDetailView(await findPhotoDetail(photo.id), shared.role);
  // The bucket list items it's a photo of, through a map's link as on the map (a trip's link has
  // none: the list is the map's)
  view.bucketItems = await photoBucketItems(photo.id, shared.kind === 'map' ? shared.role : null);
  return sendDataResponse(res, 200, { photo: view });
});

// A map's passport, badges and goals through its link (a trip link has none: 404). Viewers
// see them as they see the map: no hidden photos; a member who edits it still awards.
async function sharedMap(req, res) {
  const shared = await resolveCode(req);
  if (!shared || shared.kind !== 'map') {
    notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
    return null;
  }
  return shared;
}

// A country map through a map's share link (docs/API.md "Country maps"): its states visited
// and its pins, as a viewer sees them (never a hidden pin, or a hidden photo in a visit)
async function sharedCountryMap(req, res) {
  const shared = await sharedMap(req, res);
  if (!shared) return null;
  const country = await countryMapOf(req.query?.country, shared.map.splitUk);
  if (!country) {
    badRequest(req, res, D, EVENT_MESSAGES.countryMapNotFound);
    return null;
  }
  return { shared, country };
}

export const getSharedSubdivisionsHandler = handler(D, 'Open share link states', async (req, res) => {
  const found = await sharedCountryMap(req, res);
  if (!found) return undefined;
  return sendDataResponse(res, 200, { subdivisions: await subdivisionStatuses(found.shared.map.id, found.country) });
});

export const getSharedPinsHandler = handler(D, 'Open share link pins', async (req, res) => {
  const found = await sharedCountryMap(req, res);
  if (!found) return undefined;
  return sendDataResponse(res, 200, { pins: await pinList(found.shared.map.id, found.country, found.shared.role) });
});

export const getSharedPinHandler = handler(D, 'Open share link pin', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  const pin = isUuid(req.params.pinId) ? await pinDetail(req.params.pinId, shared.role, { mapId: shared.map.id }) : null;
  if (!pin) return notFound(req, res, D, EVENT_MESSAGES.pinNotFound);
  return sendDataResponse(res, 200, { pin });
});

// Every pin a viewer may see, with its visits (8 Dec 2026): what the map page loads behind its
// loading screen through a share link
export const getSharedPinDetailsHandler = handler(D, 'Open share link pin details', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  return sendDataResponse(res, 200, { pins: await pinDetails(shared.map.id, shared.role) });
});

export const getSharedPassportHandler = handler(D, 'Open share link passport', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  const passport = await buildPassport(shared.map.id, shared.role);
  if (!passport) return notFound(req, res, D, EVENT_MESSAGES.shareCodeNotFound);
  return sendDataResponse(res, 200, { passport });
});

// Life's One Shots through a map's link (docs/API.md "Life's One Shots"): the ticks, never
// a hidden photo, and no suggestions (nothing to tick here)
export const getSharedOneShotsHandler = handler(D, 'Open share link one shots', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  const { oneShots } = await mapOneShots(shared.map.id, { editor: false });
  return sendDataResponse(res, 200, { oneShots, suggestions: [] });
});

export const getSharedBadgesHandler = handler(D, 'Open share link badges', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  return sendDataResponse(res, 200, await mapBadges(shared.map.id, { award: canEdit(shared.role) }));
});

// What earned a badge, through the map's link (as the link's role sees the map)
export const getSharedBadgeStoryHandler = handler(D, 'Open share link badge story', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  return sendBadgeStory(req, res, D, shared.map.id, shared.role);
});

// Every earned badge's story at once, through the map's link (as the link's role sees the map)
export const getSharedBadgeStoriesHandler = handler(D, 'Open share link badge stories', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  return sendBadgeStories(res, shared.map.id, shared.role);
});

// A map's theme albums through its link (docs/API.md, "Photo themes"): as its viewers see
// them; never how many more an editor may enter (the link is for looking)
export const getSharedThemesHandler = handler(D, 'Open share link themes', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  const view = await mapThemesView(shared.map.id, shared.role);
  if (view.current) delete view.current.entriesLeft;
  return sendDataResponse(res, 200, view);
});

export const getSharedThemeAlbumHandler = handler(D, 'Open share link theme album', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  const result = await themeAlbumPage({ mapId: shared.map.id, themeId: req.params.themeId, role: shared.role, query: req.query || {} });
  if (result.notFound) return notFound(req, res, D, result.notFound);
  if (result.error) return badRequest(req, res, D, result.error);
  return sendDataResponse(res, 200, result);
});

export const getSharedGoalsHandler = handler(D, 'Open share link goals', async (req, res) => {
  const shared = await sharedMap(req, res);
  if (!shared) return undefined;
  return sendDataResponse(res, 200, await mapGoals(shared.map.id, { award: canEdit(shared.role) }));
});
