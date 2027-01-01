// Roles someone can be given on a map or trip (the owner is not one of them). A co-owner
// (19 Nov 2026, docs/API.md "Co-owners") is one of a map's travellers with their own login:
// everything the owner can do on that map but delete it, hand it over, pay for it or remove a
// co-owner. Maps only; a trip's people are viewers or editors.
export const SHARE_ROLE_OPTIONS = [
  { value: 'VIEWER', label: 'Viewer' },
  { value: 'EDITOR', label: 'Editor' },
];

export const MAP_SHARE_ROLE_OPTIONS = [...SHARE_ROLE_OPTIONS, { value: 'CO_OWNER', label: 'Co-owner' }];

export const ROLE_LABELS = { OWNER: 'Owner', CO_OWNER: 'Co-owner', EDITOR: 'Editor', VIEWER: 'Viewer' };

// "a viewer", "an editor", "a co-owner"
export const ROLE_WITH_ARTICLE = { OWNER: 'the owner', CO_OWNER: 'a co-owner', EDITOR: 'an editor', VIEWER: 'a viewer' };

// Who can change who has it, for someone who can't (2 Jan 2027: its editors too; a trip's, its map's)
export const WHO_MANAGES_WORDS = {
  map: 'Only its owner, co-owners and editors can change who has access.',
  trip: 'Only the people who own or edit its map can change who has access.',
};

export const LINK_ACCESS_OPTIONS = [
  { value: 'RESTRICTED', label: 'Restricted', hint: 'Only people added here can open it' },
  { value: 'ANYONE_WITH_LINK', label: 'Anyone with the link', hint: 'Anyone with the link can view it in their browser: no app or account needed' },
];

export const canEditRole = (role) => role === 'OWNER' || role === 'CO_OWNER' || role === 'EDITOR';

/** The map's settings: the owner or a co-owner. They also make, change and remove co-owners. */
export const canManageRole = (role) => role === 'OWNER' || role === 'CO_OWNER';

/**
 * Who has the map or trip (inviting people, changing their roles, removing them, cancelling invites,
 * the link): the owner, a co-owner and, since 2 Jan 2027, an editor (the user: "editors and owners
 * should have pretty much the same powers … give editors sharing too"), each within their own role,
 * as the server's canManageSharing (utils/access.js). On a trip the role alone can't tell: someone
 * on the trip alone can be its editor too, so the trip's reply says (`canManageSharing`, `said`);
 * without it, from the role, its map's owner and co-owners, as before.
 */
export const managesSharing = (resource, role, said = null) =>
  typeof said === 'boolean' ? said : resource === 'trips' ? canManageRole(role) : canEditRole(role);

/**
 * The roles someone with `role` can give (the add form, a member's dropdown): Viewer and Editor; on a
 * map Co-owner too, for its owner and co-owners, never an editor (2 Jan 2027).
 */
export const shareRoleOptionsFor = (resource, role) => (resource === 'maps' && canManageRole(role) ? MAP_SHARE_ROLE_OPTIONS : SHARE_ROLE_OPTIONS);

/**
 * Whether someone with `role` may change or remove a member whose role is `theirs`, as the server's
 * canSetMemberRole and canRemoveMember: the owner anyone's; a co-owner anyone's but another
 * co-owner's; an editor (2 Jan 2027) a viewer's or an editor's only. Your own row is the dialog's.
 */
export function canChangeMemberOf(role, theirs) {
  if (role === 'OWNER') return true;
  if (role === 'CO_OWNER') return theirs !== 'CO_OWNER';
  return role === 'EDITOR' && (theirs === 'VIEWER' || theirs === 'EDITOR');
}

/**
 * Whether someone with `role` may cancel an invite as `theirs`: whoever could have sent it, as the
 * server's canCancelInvite, so the owner and co-owners any, an editor (2 Jan 2027) a viewer's or an
 * editor's only.
 */
export const canCancelInviteOf = (role, theirs) => canManageRole(role) || (role === 'EDITOR' && theirs !== 'CO_OWNER');

/**
 * The travellers a new co-owner could be: no login yet, and not waiting on a co-owner invite.
 * Who has a login comes from the sharing settings once they're in (`takenTravellerIds`), as
 * they're fetched again after every change while the map's list is as the page loaded it: a
 * co-owner made an editor, or removed, frees theirs at once (1 Jan 2027). `room` is how many
 * more co-owners the map takes (one fewer than its travellers, the owner keeping one).
 * -> `{ options: [{ value, label }], room }`
 */
export function coOwnerChoices(travellers = [], sharing = null) {
  const invited = new Set((sharing?.invites || []).map((i) => i.travellerId).filter(Boolean));
  const coOwners =
    (sharing?.members || []).filter((m) => m.role === 'CO_OWNER').length +
    (sharing?.invites || []).filter((i) => i.role === 'CO_OWNER').length;
  const taken = new Set(sharing?.takenTravellerIds ?? travellers.filter((t) => t.userId).map((t) => t.id));
  const options = travellers.filter((t) => !taken.has(t.id) && !invited.has(t.id)).map((t) => ({ value: t.id, label: t.name }));
  return { options, room: Math.max(0, travellers.length - 1 - coOwners) };
}
