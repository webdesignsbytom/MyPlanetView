import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('@/api/travelApi', () => ({ getSharing: vi.fn() }));

import { getSharing } from '@/api/travelApi';
import { clearPanelCache, recall } from '@/utils/data/panelCache';
import { preloadSharing, sharingKey } from '@/utils/sharing/sharingCache';
import {
  LINK_ACCESS_OPTIONS,
  MAP_SHARE_ROLE_OPTIONS,
  ROLE_LABELS,
  ROLE_WITH_ARTICLE,
  SHARE_ROLE_OPTIONS,
  WHO_MANAGES_WORDS,
  canCancelInviteOf,
  canChangeMemberOf,
  canEditRole,
  canManageRole,
  coOwnerChoices,
  managesSharing,
  shareRoleOptionsFor,
} from '@/utils/sharing/shareRoles';

describe('shareRoles', () => {
  it('offers viewer and editor on trips, and co-owner on maps too', () => {
    expect(SHARE_ROLE_OPTIONS.map((o) => o.value)).toEqual(['VIEWER', 'EDITOR']);
    expect(MAP_SHARE_ROLE_OPTIONS.map((o) => o.value)).toEqual(['VIEWER', 'EDITOR', 'CO_OWNER']);
    expect(ROLE_LABELS.CO_OWNER).toBe('Co-owner');
    expect(ROLE_WITH_ARTICLE.EDITOR).toBe('an editor');
    expect(LINK_ACCESS_OPTIONS.map((o) => o.value)).toEqual(['RESTRICTED', 'ANYONE_WITH_LINK']);
  });

  it('lets the owner, co-owners and editors edit, and only the owner and co-owners manage', () => {
    expect(['OWNER', 'CO_OWNER', 'EDITOR', 'VIEWER', null].map(canEditRole)).toEqual([true, true, true, false, false]);
    expect(['OWNER', 'CO_OWNER', 'EDITOR', 'VIEWER', null].map(canManageRole)).toEqual([true, true, false, false, false]);
  });
});

// 2 Jan 2027, the user: "editors and owners should have pretty much the same powers … give editors
// sharing too", within their own role (the server's utils/access.js)
describe('managing sharing', () => {
  const ROLES = ['OWNER', 'CO_OWNER', 'EDITOR', 'VIEWER', null];
  const labels = (options) => options.map((o) => o.label);

  it('lets a map’s owner, co-owners and editors manage it, never a viewer', () => {
    expect(ROLES.map((role) => managesSharing('maps', role))).toEqual([true, true, true, false, false]);
  });

  it('goes by a trip’s reply when it says, else its map’s owner and co-owners from the role', () => {
    expect(managesSharing('trips', 'EDITOR', true)).toBe(true);
    expect(managesSharing('trips', 'EDITOR', false)).toBe(false);
    expect(managesSharing('trips', 'OWNER', false)).toBe(false);
    expect(ROLES.map((role) => managesSharing('trips', role))).toEqual([true, true, false, false, false]);
  });

  it('offers an editor Viewer and Editor only; a map’s owner and co-owners Co-owner too', () => {
    expect(labels(shareRoleOptionsFor('maps', 'OWNER'))).toEqual(['Viewer', 'Editor', 'Co-owner']);
    expect(labels(shareRoleOptionsFor('maps', 'CO_OWNER'))).toEqual(['Viewer', 'Editor', 'Co-owner']);
    expect(labels(shareRoleOptionsFor('maps', 'EDITOR'))).toEqual(['Viewer', 'Editor']);
    expect(labels(shareRoleOptionsFor('trips', 'OWNER'))).toEqual(['Viewer', 'Editor']);
  });

  it('changes or removes only within the role, for every pairing', () => {
    const THEIRS = ['VIEWER', 'EDITOR', 'CO_OWNER'];
    const answers = (role) => THEIRS.map((theirs) => (canChangeMemberOf(role, theirs) ? 'y' : 'n')).join('');
    expect(ROLES.map(answers)).toEqual(['yyy', 'yyn', 'yyn', 'nnn', 'nnn']);
  });

  it('cancels only the invites the person could have sent', () => {
    const THEIRS = ['VIEWER', 'EDITOR', 'CO_OWNER'];
    const answers = (role) => THEIRS.map((theirs) => (canCancelInviteOf(role, theirs) ? 'y' : 'n')).join('');
    expect(ROLES.map(answers)).toEqual(['yyy', 'yyy', 'yyn', 'nnn', 'nnn']);
  });

  it('says who manages it, for someone who can’t', () => {
    expect(WHO_MANAGES_WORDS.map).toBe('Only its owner, co-owners and editors can change who has access.');
    expect(WHO_MANAGES_WORDS.trip).toBe('Only the people who own or edit its map can change who has access.');
  });
});

describe('coOwnerChoices', () => {
  const travellers = [
    { id: 't1', name: 'Charlie', userId: 'u-owner' },
    { id: 't2', name: 'Alex', userId: null },
    { id: 't3', name: 'Sam', userId: null },
    { id: 't4', name: 'Jo', userId: null },
  ];

  it('offers the travellers with no login and no invite waiting, with room for one fewer than the travellers', () => {
    const sharing = {
      members: [{ role: 'CO_OWNER' }, { role: 'EDITOR' }],
      invites: [{ role: 'CO_OWNER', travellerId: 't3' }, { role: 'VIEWER', travellerId: null }],
    };
    expect(coOwnerChoices(travellers, sharing)).toEqual({
      options: [
        { value: 't2', label: 'Alex' },
        { value: 't4', label: 'Jo' },
      ],
      room: 1,
    });
  });

  it('has no room on a map for one, and copes with nothing loaded yet', () => {
    expect(coOwnerChoices([travellers[0]], null)).toEqual({ options: [], room: 0 });
    expect(coOwnerChoices()).toEqual({ options: [], room: 0 });
    expect(coOwnerChoices(travellers, { members: [{ role: 'CO_OWNER' }, { role: 'CO_OWNER' }, { role: 'CO_OWNER' }, { role: 'CO_OWNER' }] }).room).toBe(0);
  });

  it('goes by the sharing settings once they are in: a co-owner made an editor, or removed, frees their traveller at once', () => {
    // The map's travellers as the page loaded them, the sharing settings as they are now
    const loaded = [
      { id: 't1', name: 'Charlie', userId: 'u-owner' },
      { id: 't2', name: 'Alex', userId: 'u-alex' }, // a co-owner then, made an editor since
      { id: 't3', name: 'Sam', userId: 'u-sam' }, // a co-owner then, removed since
      { id: 't4', name: 'Jo', userId: null }, // made a co-owner since
    ];
    const sharing = {
      members: [
        { userId: 'u-alex', role: 'EDITOR' },
        { userId: 'u-jo', role: 'CO_OWNER', travellerId: 't4' },
      ],
      invites: [],
      takenTravellerIds: ['t1', 't4'],
    };
    expect(coOwnerChoices(loaded, sharing)).toEqual({
      options: [
        { value: 't2', label: 'Alex' },
        { value: 't3', label: 'Sam' },
      ],
      room: 2,
    });
    // Before they're in, the map's own list
    expect(coOwnerChoices(loaded, null).options).toEqual([{ value: 't4', label: 'Jo' }]);
  });
});

describe('sharingCache', () => {
  beforeEach(() => {
    clearPanelCache();
    getSharing.mockReset();
  });

  it('keys a map’s or trip’s sharing apart', () => {
    expect(sharingKey('maps', 'm1')).toBe('sharing:maps:m1');
    expect(sharingKey('trips', 'm1')).not.toBe(sharingKey('maps', 'm1'));
  });

  it('fetches the sharing settings once and keeps them for the dialog', async () => {
    const reply = { linkAccess: 'RESTRICTED', members: [] };
    getSharing.mockResolvedValue(reply);
    await preloadSharing('maps', 'm1');
    await preloadSharing('maps', 'm1');
    expect(getSharing).toHaveBeenCalledTimes(1);
    expect(getSharing).toHaveBeenCalledWith('maps', 'm1');
    expect(recall('sharing:maps:m1')).toEqual(reply);
  });

  it('settles without throwing when the fetch fails, keeping nothing', async () => {
    getSharing.mockRejectedValue(new Error('403'));
    await expect(preloadSharing('trips', 't1')).resolves.not.toThrow();
    expect(recall('sharing:trips:t1')).toBeNull();
  });
});
