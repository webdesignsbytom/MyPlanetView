import { describe, it, expect } from 'vitest';
import {
  mapRoleFor,
  tripRoleFor,
  linkRoleFor,
  higherRole,
  canView,
  roleAsAsked,
  canEdit,
  canManage,
  isOwner,
  canChangeMapLook,
  canChangeMapFields,
  MAP_LOOK_FIELDS,
  canSetMemberRole,
  canManageSharing,
  canCancelInvite,
  canSeePhoto,
  canSeeLocation,
  canRemoveMember,
  canDeleteTrip,
  canAddTripToMap,
  canRemoveTripFromMap,
  momentRoleFor,
  canSeeMoment,
  momentPhotoScope,
  canSeeMomentPhoto,
} from '../src/utils/access.js';

const map = { ownerId: 'owner' };

describe('mapRoleFor', () => {
  it('makes the owner OWNER', () => {
    expect(mapRoleFor(map, 'owner', null)).toBe('OWNER');
  });

  it('uses the member row for everyone else', () => {
    expect(mapRoleFor(map, 'friend', { role: 'VIEWER' })).toBe('VIEWER');
    expect(mapRoleFor(map, 'partner', { role: 'EDITOR' })).toBe('EDITOR');
  });

  it('gives no role to strangers, anonymous visitors or a missing map', () => {
    expect(mapRoleFor(map, 'stranger', null)).toBeNull();
    expect(mapRoleFor(map, null, null)).toBeNull();
    expect(mapRoleFor(null, 'owner', null)).toBeNull();
  });
});

describe('tripRoleFor', () => {
  it('takes the higher of the map role and the trip role', () => {
    expect(tripRoleFor('VIEWER', { role: 'EDITOR' })).toBe('EDITOR');
    expect(tripRoleFor('OWNER', { role: 'VIEWER' })).toBe('OWNER');
    expect(tripRoleFor(null, { role: 'VIEWER' })).toBe('VIEWER');
    expect(tripRoleFor('EDITOR', null)).toBe('EDITOR');
    expect(tripRoleFor(null, null)).toBeNull();
  });
});

describe('links', () => {
  it('only "anyone with the link" gives a role, and only VIEWER', () => {
    expect(linkRoleFor('ANYONE_WITH_LINK')).toBe('VIEWER');
    expect(linkRoleFor('RESTRICTED')).toBeNull();
  });

  it('a link never lowers a member', () => {
    expect(higherRole('EDITOR', linkRoleFor('ANYONE_WITH_LINK'))).toBe('EDITOR');
  });

  it("gives no one anything while its links are closed (the owner's account deactivated), members keeping theirs", () => {
    expect(linkRoleFor('ANYONE_WITH_LINK', false)).toBeNull();
    expect(linkRoleFor('ANYONE_WITH_LINK', true)).toBe('VIEWER');
    expect(linkRoleFor('RESTRICTED', true)).toBeNull();
    expect(higherRole('VIEWER', linkRoleFor('ANYONE_WITH_LINK', false))).toBe('VIEWER');
  });
});

describe('permissions', () => {
  it('ranks view < edit < manage', () => {
    expect([canView('VIEWER'), canEdit('VIEWER'), canManage('VIEWER')]).toEqual([true, false, false]);
    expect([canView('EDITOR'), canEdit('EDITOR'), canManage('EDITOR')]).toEqual([true, true, false]);
    expect([canView('OWNER'), canEdit('OWNER'), canManage('OWNER')]).toEqual([true, true, true]);
    expect([canView(null), canEdit(null), canManage(null)]).toEqual([false, false, false]);
  });

  it("gives a co-owner the owner's powers on the map except the owner's own", () => {
    expect([canView('CO_OWNER'), canEdit('CO_OWNER'), canManage('CO_OWNER')]).toEqual([true, true, true]);
    expect([isOwner('OWNER'), isOwner('CO_OWNER'), isOwner('EDITOR'), isOwner(null)]).toEqual([true, false, false, false]);
    expect(higherRole('CO_OWNER', 'EDITOR')).toBe('CO_OWNER');
    expect(higherRole('CO_OWNER', 'OWNER')).toBe('OWNER');
    // A map's co-owner is a co-owner of its trips too (their sharing included)
    expect(tripRoleFor('CO_OWNER', { role: 'EDITOR' })).toBe('CO_OWNER');
  });

  it('lets a co-owner share, but only the owner take a co-owner away', () => {
    expect(canSetMemberRole({ actorRole: 'OWNER', currentRole: 'CO_OWNER', newRole: 'EDITOR' })).toBe(true);
    expect(canSetMemberRole({ actorRole: 'CO_OWNER', currentRole: null, newRole: 'CO_OWNER' })).toBe(true);
    expect(canSetMemberRole({ actorRole: 'CO_OWNER', currentRole: 'VIEWER', newRole: 'EDITOR' })).toBe(true);
    expect(canSetMemberRole({ actorRole: 'CO_OWNER', currentRole: 'CO_OWNER', newRole: 'EDITOR' })).toBe(false);
    expect(canSetMemberRole({ actorRole: 'CO_OWNER', currentRole: 'CO_OWNER', newRole: 'CO_OWNER' })).toBe(true);
    // Editors share too since 2 Jan 2027, within their own role (the table below); viewers never
    expect(canSetMemberRole({ actorRole: 'EDITOR', currentRole: null, newRole: 'VIEWER' })).toBe(true);
    expect(canSetMemberRole({ actorRole: 'VIEWER', currentRole: null, newRole: 'VIEWER' })).toBe(false);

    expect(canRemoveMember({ actorRole: 'CO_OWNER', actorId: 'partner', targetUserId: 'friend', targetRole: 'EDITOR' })).toBe(true);
    expect(canRemoveMember({ actorRole: 'CO_OWNER', actorId: 'partner', targetUserId: 'mum', targetRole: 'CO_OWNER' })).toBe(false);
    expect(canRemoveMember({ actorRole: 'OWNER', actorId: 'owner', targetUserId: 'mum', targetRole: 'CO_OWNER' })).toBe(true);
    // Leaving is always allowed
    expect(canRemoveMember({ actorRole: 'CO_OWNER', actorId: 'mum', targetUserId: 'mum', targetRole: 'CO_OWNER' })).toBe(true);
  });

  it('hides hidden photos and locations from viewers only', () => {
    expect(canSeePhoto('VIEWER', { hidden: true })).toBe(false);
    expect(canSeePhoto('VIEWER', { hidden: false })).toBe(true);
    expect(canSeePhoto('EDITOR', { hidden: true })).toBe(true);
    expect(canSeePhoto(null, { hidden: false })).toBe(false);
    expect(canSeeLocation('VIEWER')).toBe(false);
    expect(canSeeLocation('EDITOR')).toBe(true);
  });

  it('lets the owner remove anyone and a viewer remove only themselves', () => {
    expect(canRemoveMember({ actorRole: 'OWNER', actorId: 'owner', targetUserId: 'friend' })).toBe(true);
    expect(canRemoveMember({ actorRole: 'VIEWER', actorId: 'friend', targetUserId: 'friend' })).toBe(true);
    expect(canRemoveMember({ actorRole: 'VIEWER', actorId: 'partner', targetUserId: 'friend', targetRole: 'VIEWER' })).toBe(false);
  });

  it("lets only the map's owner and editors delete a trip, not someone added to the trip alone", () => {
    // The argument is the role on the trip's map: a trip-only member has none
    expect(canDeleteTrip('OWNER')).toBe(true);
    expect(canDeleteTrip('EDITOR')).toBe(true);
    expect(canDeleteTrip('VIEWER')).toBe(false);
    expect(canDeleteTrip(null)).toBe(false);
    // A map viewer who edits the trip still can't delete it
    expect(canDeleteTrip(mapRoleFor(map, 'friend', { role: 'VIEWER' }))).toBe(false);
    expect(tripRoleFor(mapRoleFor(map, 'friend', { role: 'VIEWER' }), { role: 'EDITOR' })).toBe('EDITOR');
  });
});

describe('group trips', () => {
  it('lets anyone on the trip add it to a map they own or edit', () => {
    for (const tripRole of ['VIEWER', 'EDITOR', 'OWNER']) {
      expect(canAddTripToMap({ tripRole, targetMapRole: 'OWNER' })).toBe(true);
      expect(canAddTripToMap({ tripRole, targetMapRole: 'EDITOR' })).toBe(true);
      expect(canAddTripToMap({ tripRole, targetMapRole: 'VIEWER' })).toBe(false);
      expect(canAddTripToMap({ tripRole, targetMapRole: null })).toBe(false);
    }
    // Someone not on the trip can't, even onto their own map
    expect(canAddTripToMap({ tripRole: null, targetMapRole: 'OWNER' })).toBe(false);
  });

  it('lets whoever added it, or the map owner, take it off', () => {
    expect(canRemoveTripFromMap({ userId: 'adder', addedById: 'adder', targetMapOwnerId: 'owner' })).toBe(true);
    expect(canRemoveTripFromMap({ userId: 'owner', addedById: 'adder', targetMapOwnerId: 'owner' })).toBe(true);
    expect(canRemoveTripFromMap({ userId: 'editor', addedById: 'adder', targetMapOwnerId: 'owner' })).toBe(false);
    // Added by an account since deleted: only the owner
    expect(canRemoveTripFromMap({ userId: 'editor', addedById: null, targetMapOwnerId: 'owner' })).toBe(false);
    expect(canRemoveTripFromMap({ userId: null, addedById: null, targetMapOwnerId: null })).toBe(false);
  });
});

describe('moments', () => {
  it('gives the trip role on a trip, else the map role', () => {
    // A trip-only editor edits the moments of their trip...
    expect(momentRoleFor(null, { role: 'EDITOR' }, 'trip-1')).toBe('EDITOR');
    // ...but has no role on the map's other moments
    expect(momentRoleFor(null, { role: 'EDITOR' }, null)).toBeNull();
    expect(momentRoleFor('VIEWER', { role: 'EDITOR' }, 'trip-1')).toBe('EDITOR');
    expect(momentRoleFor('VIEWER', null, null)).toBe('VIEWER');
    expect(momentRoleFor('EDITOR', null, 'trip-1')).toBe('EDITOR');
    expect(momentRoleFor(undefined, undefined, null)).toBeNull();
  });

  it('hides hidden moments from viewers only', () => {
    expect(canSeeMoment('VIEWER', { hidden: true })).toBe(false);
    expect(canSeeMoment('VIEWER', { hidden: false })).toBe(true);
    expect(canSeeMoment('EDITOR', { hidden: true })).toBe(true);
    expect(canSeeMoment(null, { hidden: false })).toBe(false);
  });

  it("limits a trip-only editor's photos to the moment's trip", () => {
    expect(momentPhotoScope('OWNER', 'trip-1')).toBeNull();
    expect(momentPhotoScope('EDITOR', null)).toBeNull();
    expect(momentPhotoScope(null, 'trip-1')).toBe('trip-1');
    expect(momentPhotoScope('VIEWER', 'trip-1')).toBe('trip-1');
  });

  describe('photos shown inside a moment', () => {
    const onTrip = { tripId: 'trip-1', hidden: false };
    const onTripHidden = { tripId: 'trip-1', hidden: true };
    const elsewhere = { tripId: null, hidden: false };
    const elsewhereHidden = { tripId: 'trip-2', hidden: true };

    it('shows map viewers the visible ones, and map editors every one', () => {
      const viewer = { mapRole: 'VIEWER' };
      expect([onTrip, onTripHidden, elsewhere, elsewhereHidden].map((p) => canSeeMomentPhoto(p, viewer))).toEqual([true, false, true, false]);
      const editor = { mapRole: 'EDITOR' };
      expect([onTrip, onTripHidden, elsewhere, elsewhereHidden].map((p) => canSeeMomentPhoto(p, editor))).toEqual([true, true, true, true]);
    });

    it('shows someone on the trip alone only its photos (hidden ones to its editors)', () => {
      const tripViewer = { mapRole: null, trip: { id: 'trip-1', role: 'VIEWER' } };
      expect([onTrip, onTripHidden, elsewhere, elsewhereHidden].map((p) => canSeeMomentPhoto(p, tripViewer))).toEqual([true, false, false, false]);
      const tripEditor = { mapRole: null, trip: { id: 'trip-1', role: 'EDITOR' } };
      expect([onTrip, onTripHidden, elsewhere, elsewhereHidden].map((p) => canSeeMomentPhoto(p, tripEditor))).toEqual([true, true, false, false]);
    });

    it("lets a map viewer who edits the trip see the trip's hidden photos, not the map's", () => {
      const access = { mapRole: 'VIEWER', trip: { id: 'trip-1', role: 'EDITOR' } };
      expect([onTrip, onTripHidden, elsewhere, elsewhereHidden].map((p) => canSeeMomentPhoto(p, access))).toEqual([true, true, true, false]);
    });

    it('shows nothing to someone with no role', () => {
      expect(canSeeMomentPhoto(onTrip, {})).toBe(false);
      expect(canSeeMomentPhoto(onTrip, { mapRole: null, trip: { id: 'trip-1', role: null } })).toBe(false);
      expect(canSeeMomentPhoto(null, { mapRole: 'OWNER' })).toBe(false);
    });
  });
});

describe('roleAsAsked (?as=viewer: the passport video, job 8)', () => {
  it('answers an owner, co-owner or editor as a viewer when asked', () => {
    expect(['OWNER', 'CO_OWNER', 'EDITOR', 'VIEWER'].map((role) => roleAsAsked(role, 'viewer'))).toEqual(['VIEWER', 'VIEWER', 'VIEWER', 'VIEWER']);
  });

  it('never gives a role to someone with none, and keeps the caller’s own otherwise', () => {
    expect(roleAsAsked(null, 'viewer')).toBeNull();
    expect(roleAsAsked('EDITOR', undefined)).toBe('EDITOR');
    expect(roleAsAsked('OWNER', 'owner')).toBe('OWNER');
    expect(roleAsAsked('OWNER', ['viewer'])).toBe('OWNER');
  });
});

// Editors manage sharing too (2 Jan 2027, the user: "editors and owners should have pretty much the
// same powers … give editors sharing too"), nobody giving or taking more than their own role
describe('managing sharing', () => {
  const ACTORS = ['OWNER', 'CO_OWNER', 'EDITOR', 'VIEWER', null];
  const CURRENT = [null, 'VIEWER', 'EDITOR', 'CO_OWNER', 'OWNER'];
  const NEW = ['VIEWER', 'EDITOR', 'CO_OWNER'];
  // For each actor and current role (null: someone new), the answers for the new roles in NEW's
  // order: y allowed, n refused
  const SET_ROLE = {
    OWNER: { null: 'yyy', VIEWER: 'yyy', EDITOR: 'yyy', CO_OWNER: 'yyy', OWNER: 'nnn' },
    CO_OWNER: { null: 'yyy', VIEWER: 'yyy', EDITOR: 'yyy', CO_OWNER: 'nny', OWNER: 'nnn' },
    EDITOR: { null: 'yyn', VIEWER: 'yyn', EDITOR: 'yyn', CO_OWNER: 'nnn', OWNER: 'nnn' },
    VIEWER: { null: 'nnn', VIEWER: 'nnn', EDITOR: 'nnn', CO_OWNER: 'nnn', OWNER: 'nnn' },
    null: { null: 'nnn', VIEWER: 'nnn', EDITOR: 'nnn', CO_OWNER: 'nnn', OWNER: 'nnn' },
  };
  // Removing someone else, by their role now (in CURRENT's order; null: no access)
  const REMOVE = { OWNER: 'yyyyn', CO_OWNER: 'yyynn', EDITOR: 'yyynn', VIEWER: 'nnnnn', null: 'nnnnn' };
  // Cancelling an invite, by its role (in NEW's order)
  const CANCEL = { OWNER: 'yyy', CO_OWNER: 'yyy', EDITOR: 'yyn', VIEWER: 'nnn', null: 'nnn' };

  it('lets the owner, a co-owner and an editor manage sharing, never a viewer or no one', () => {
    expect(ACTORS.map(canManageSharing)).toEqual([true, true, true, false, false]);
    expect(canManageSharing(undefined)).toBe(false);
  });

  it('gives and changes roles only within the actor’s own, for every pairing', () => {
    for (const actorRole of ACTORS) {
      for (const currentRole of CURRENT) {
        const answers = NEW.map((newRole) => (canSetMemberRole({ actorRole, currentRole, newRole }) ? 'y' : 'n')).join('');
        expect({ actorRole, currentRole, answers }).toEqual({ actorRole, currentRole, answers: SET_ROLE[actorRole][currentRole] });
      }
    }
  });

  it('never gives the owner’s role, or one that isn’t a role', () => {
    for (const actorRole of ACTORS) {
      for (const newRole of ['OWNER', 'ADMIN', null, undefined]) {
        expect(canSetMemberRole({ actorRole, currentRole: null, newRole })).toBe(false);
        expect(canSetMemberRole({ actorRole, currentRole: 'VIEWER', newRole })).toBe(false);
      }
    }
  });

  it('removes only within the actor’s own role, and never the owner, for every pairing', () => {
    for (const actorRole of ACTORS) {
      const answers = CURRENT.map((targetRole) => (canRemoveMember({ actorRole, actorId: 'actor', targetUserId: 'someone', targetRole }) ? 'y' : 'n')).join('');
      expect({ actorRole, answers }).toEqual({ actorRole, answers: REMOVE[actorRole] });
    }
  });

  it('lets everyone leave, whatever their role', () => {
    for (const role of ['CO_OWNER', 'EDITOR', 'VIEWER']) {
      expect(canRemoveMember({ actorRole: role, actorId: 'me', targetUserId: 'me', targetRole: role })).toBe(true);
    }
  });

  it('cancels only the invites the actor could have sent, for every pairing', () => {
    for (const actorRole of ACTORS) {
      const answers = NEW.map((inviteRole) => (canCancelInvite({ actorRole, inviteRole }) ? 'y' : 'n')).join('');
      expect({ actorRole, answers }).toEqual({ actorRole, answers: CANCEL[actorRole] });
    }
  });

  it('keeps the map’s settings the owner’s and co-owners’: sharing is not settings', () => {
    expect(canManage('EDITOR')).toBe(false);
    expect(canManageSharing('EDITOR')).toBe(true);
  });
});

// The map's look is its editors' too (2 Jan 2027, the user: "editors and owners should have pretty
// much the same powers"); the rest of a map change stays the owner's and co-owners'
describe('canChangeMapLook and canChangeMapFields', () => {
  it('lets the owner, a co-owner and an editor change the look, never a viewer or no one', () => {
    for (const role of ['OWNER', 'CO_OWNER', 'EDITOR']) expect(canChangeMapLook(role)).toBe(true);
    for (const role of ['VIEWER', null, undefined]) expect(canChangeMapLook(role)).toBe(false);
  });

  it('names the style, the seasonal style and its swap, and the visited look as the look', () => {
    expect([...MAP_LOOK_FIELDS].sort()).toEqual(['christmasSwapped', 'seasonStyle', 'style', 'visitedColour', 'visitedFinish', 'visitedLook']);
  });

  it('lets an editor make a change of the look alone', () => {
    expect(canChangeMapFields('EDITOR', ['style'])).toBe(true);
    expect(canChangeMapFields('EDITOR', ['seasonStyle'])).toBe(true);
    expect(canChangeMapFields('EDITOR', ['christmasSwapped'])).toBe(true);
    expect(canChangeMapFields('EDITOR', ['visitedLook', 'visitedColour', 'visitedFinish'])).toBe(true);
    expect(canChangeMapFields('VIEWER', ['style'])).toBe(false);
  });

  it('keeps anything else the owner’s and co-owners’, with the look or without it', () => {
    for (const fields of [['name'], ['groupType'], ['homeCountryCode'], ['passportColour'], ['passportLettering'], ['scrapbookDesign'], ['splitUk'], ['style', 'name']]) {
      expect(canChangeMapFields('EDITOR', fields)).toBe(false);
      expect(canChangeMapFields('CO_OWNER', fields)).toBe(true);
      expect(canChangeMapFields('OWNER', fields)).toBe(true);
    }
  });
});
