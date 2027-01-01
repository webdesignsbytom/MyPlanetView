// Who may do what on maps, trips and photos (docs/API.md, "Access").
// Pure: callers load the rows, these decide.

export const ROLES = Object.freeze({ OWNER: 'OWNER', CO_OWNER: 'CO_OWNER', EDITOR: 'EDITOR', VIEWER: 'VIEWER' });
// What can be granted on a map, and on a trip. A co-owner (19 Nov 2026, the user's wish:
// couples and families, docs/API.md "Co-owners") is one of a map's travellers with their own
// login and every power the owner has on that map except deleting it, handing it over,
// paying for it and removing a co-owner. Maps only: a trip's people are editors or viewers.
export const SHARE_ROLES = Object.freeze(['VIEWER', 'EDITOR', 'CO_OWNER']);
export const TRIP_SHARE_ROLES = Object.freeze(['VIEWER', 'EDITOR']);
export const LINK_ACCESS = Object.freeze({ RESTRICTED: 'RESTRICTED', ANYONE_WITH_LINK: 'ANYONE_WITH_LINK' });

const RANK = { VIEWER: 1, EDITOR: 2, CO_OWNER: 3, OWNER: 4 };

/** The higher of two roles (null when neither). */
export function higherRole(a, b) {
  if (!a) return b || null;
  if (!b) return a;
  return RANK[a] >= RANK[b] ? a : b;
}

/** Does `role` reach `needed`? */
export function hasAtLeast(role, needed) {
  return Boolean(role && RANK[role] >= RANK[needed]);
}

/**
 * A user's role on a map: owner, else their MapMember row, else none.
 * @param {{ ownerId: string } | null} map
 * @param {string | null | undefined} userId
 * @param {{ role: 'VIEWER' | 'EDITOR' | 'CO_OWNER' } | null | undefined} membership the user's MapMember row
 */
export function mapRoleFor(map, userId, membership) {
  if (!map) return null;
  if (userId && map.ownerId === userId) return ROLES.OWNER;
  return membership?.role ?? null;
}

/** A user's role on a trip: the higher of their map role and the trip's own TripMember row. */
export function tripRoleFor(mapRole, tripMembership) {
  return higherRole(mapRole, tripMembership?.role ?? null);
}

/**
 * The role a share code gives anyone holding it: none while the link is off, or while its
 * links are closed (`linksOpen` false: the owner's account is deactivated, 1 Jan 2027).
 */
export function linkRoleFor(linkAccess, linksOpen = true) {
  return linkAccess === LINK_ACCESS.ANYONE_WITH_LINK && linksOpen !== false ? ROLES.VIEWER : null;
}

export const canView = (role) => hasAtLeast(role, ROLES.VIEWER);
/**
 * The role a read is answered as: `as` 'viewer' (`?as=viewer`; 10 Dec 2026, job 8: the passport
 * video) asks for what a viewer sees, never more than the caller's own; anything else the
 * caller's own.
 */
export const roleAsAsked = (role, as) => (as === 'viewer' && canView(role) ? ROLES.VIEWER : role);
export const canEdit = (role) => hasAtLeast(role, ROLES.EDITOR);
/** The map's settings (name, kind, UK split, travellers): the owner or a co-owner. */
export const canManage = (role) => hasAtLeast(role, ROLES.CO_OWNER);
/**
 * Managing who has a map or a trip: inviting people by email, changing their roles, removing them,
 * cancelling invites, and turning "anyone with the link" on or off or making a new link. The owner,
 * a co-owner and, since 2 Jan 2027, an editor (the user: "editors and owners should have pretty much
 * the same powers … give editors sharing too"), each giving or taking no more than their own role
 * (canSetMemberRole, canRemoveMember, canCancelInvite). On a trip `role` is the caller's role on its
 * map: someone added to the trip alone still doesn't manage it.
 */
export const canManageSharing = (role) => canEdit(role);
/** Deleting the map, handing it to someone, making it the main map, paying for it: the owner alone. */
export const isOwner = (role) => role === ROLES.OWNER;

/**
 * How the map looks to everyone who opens it: its style, a seasonal style and the Christmas map's
 * swap, the visited look, and its designs. Its editors change these too, as the owner and co-owners
 * do (2 Jan 2027, the user: "editors and owners should have pretty much the same powers"; a child
 * added to a family's map as an editor can). Everything else a map change names stays canManage's.
 */
export const canChangeMapLook = (role) => canEdit(role);
/** The fields of PATCH /maps/:mapId that are the map's look (canChangeMapLook). */
export const MAP_LOOK_FIELDS = Object.freeze(['style', 'seasonStyle', 'christmasSwapped', 'visitedLook', 'visitedColour', 'visitedFinish']);
/**
 * Whether `role` may make a map change naming `fields` (the body's keys that are set): the look
 * alone needs an editor, anything else (its name, kind, home, passport, scrapbook, the UK's
 * nations) the owner or a co-owner.
 */
export const canChangeMapFields = (role, fields) =>
  fields.every((field) => MAP_LOOK_FIELDS.includes(field)) ? canChangeMapLook(role) : canManage(role);

/**
 * Deleting a trip: the map's owner or an editor of the map. Someone added to the trip
 * alone (a TripMember EDITOR) edits it, but can't remove it. `mapRole` is the caller's
 * role on the trip's map.
 */
export const canDeleteTrip = (mapRole) => canEdit(mapRole);

/** Viewers never see hidden photos. */
// A video shows below editor only once Mux has converted it (videoState READY)
export const canSeePhoto = (role, photo) =>
  canView(role) &&
  (!photo?.hidden || canEdit(role)) &&
  (photo?.kind !== 'VIDEO' || photo.videoState === 'READY' || canEdit(role));

/** GPS coordinates and originals: editors and the owner only. */
export const canSeeLocation = (role) => canEdit(role);

/**
 * Removing a member: the member leaving; the owner, anyone; a co-owner, anyone but another
 * co-owner; an editor (2 Jan 2027, canManageSharing), viewers and other editors only. No one
 * removes the owner. `targetRole` is the member's role now (OWNER for the owner, null for someone
 * with no access, answered as not found).
 */
export function canRemoveMember({ actorRole, actorId, targetUserId, targetRole }) {
  if (Boolean(actorId) && actorId === targetUserId) return true;
  if (targetRole === ROLES.OWNER) return false;
  if (isOwner(actorRole)) return true;
  if (canManage(actorRole)) return targetRole !== ROLES.CO_OWNER;
  return canManageSharing(actorRole) && !hasAtLeast(targetRole, ROLES.CO_OWNER);
}

/**
 * Giving someone a role, or changing theirs (`currentRole` null for someone new). Nobody gives or
 * takes more than their own role: the owner, any; a co-owner, any but taking a co-owner's away
 * (only the owner removes a co-owner); an editor (2 Jan 2027, canManageSharing), viewer or editor
 * to someone who is a viewer, an editor or new, so never making, changing or lowering a co-owner.
 * The owner's own role is never given or changed here: handing a map over is its own route.
 */
export function canSetMemberRole({ actorRole, currentRole, newRole }) {
  if (!SHARE_ROLES.includes(newRole) || currentRole === ROLES.OWNER) return false;
  if (isOwner(actorRole)) return true;
  if (canManage(actorRole)) return currentRole !== ROLES.CO_OWNER || newRole === ROLES.CO_OWNER;
  return canManageSharing(actorRole) && !hasAtLeast(currentRole, ROLES.CO_OWNER) && !hasAtLeast(newRole, ROLES.CO_OWNER);
}

/**
 * Cancelling an invite not yet accepted, or replacing it with a new one to the same address:
 * whoever could have sent it (canSetMemberRole for someone new), so an editor never cancels a
 * co-owner's invite (2 Jan 2027).
 */
export const canCancelInvite = ({ actorRole, inviteRole }) => canSetMemberRole({ actorRole, currentRole: null, newRole: inviteRole });

// Group trips (docs/API.md "Group trips")

/**
 * Showing a trip on one of your own maps ("Add to my map"): anyone on the trip (any trip
 * role: a TripMember, or any role on the trip's map), onto a map they own or edit.
 */
export const canAddTripToMap = ({ tripRole, targetMapRole }) => canView(tripRole) && canEdit(targetMapRole);

/** Taking a trip off a map it was added to: whoever added it, or that map's owner. */
export const canRemoveTripFromMap = ({ userId, addedById, targetMapOwnerId }) =>
  Boolean(userId) && (userId === addedById || userId === targetMapOwnerId);

// Moments (docs/API.md "Moments"): the same rules as photos

/**
 * A user's role on a moment: on a trip, their trip role (so a trip-only editor edits the
 * moments of their trip), else their map role. `tripMembership` is their TripMember row
 * on the moment's trip.
 */
export const momentRoleFor = (mapRole, tripMembership, momentTripId) =>
  momentTripId ? tripRoleFor(mapRole, tripMembership) : mapRole ?? null;

/** Viewers never see hidden moments (as hidden photos). */
export const canSeeMoment = (role, moment) => canSeePhoto(role, moment);

/**
 * Which photos someone writing a moment may attach: a map editor any photo on the map
 * (null), a trip-only editor only those of the moment's trip (its id).
 */
export const momentPhotoScope = (mapRole, momentTripId) => (canEdit(mapRole) ? null : momentTripId ?? null);

/**
 * A photo shown inside a moment, for someone who reached it with `mapRole` on the map,
 * and through `trip` (`{ id, role }`, the trip's list or a trip's share link) or not.
 * Someone with no role on the map sees only that trip's photos; hidden photos only show
 * to an editor of the map, or of the trip for the trip's own photos.
 */
export function canSeeMomentPhoto(photo, { mapRole = null, trip = null } = {}) {
  if (!photo) return false;
  const onTrip = Boolean(trip?.id) && photo.tripId === trip.id;
  if (!canView(mapRole) && !(onTrip && canView(trip.role))) return false;
  const editor = canEdit(mapRole) || (onTrip && canEdit(trip.role));
  // A video still converting (or failed) is the editors' only, as in canSeePhoto (19 Nov
  // 2026, the audit: a moment or pin visit gave link visitors its id)
  if (photo.kind === 'VIDEO' && photo.videoState !== 'READY' && !editor) return false;
  return !photo.hidden || editor;
}
