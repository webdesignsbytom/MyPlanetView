import React from 'react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { SiteLookContext } from '@/components/site/siteLook';
import ShareDialog from '@/components/sharing/ShareDialog';
import { addMember, cancelInvite, getSharing, removeMember, resetShareLink, transferMap, updateMember, updateSharing } from '@/api/travelApi';
import { useAuth } from '@/auth/AuthContext';
import { forgetMapLists } from '@/utils/map/mapListCache';
import { clearPanelCache, remember } from '@/utils/data/panelCache';
import { getMapPhotoShows } from '@/api/photoShowsApi';
import { keptPhotoShows, preloadPhotoShows } from '@/utils/shows/showsCache';

vi.mock('@/api/travelApi', () => ({
  addMember: vi.fn(),
  cancelInvite: vi.fn(),
  getSharing: vi.fn(),
  removeMember: vi.fn(),
  resetShareLink: vi.fn(),
  transferMap: vi.fn(),
  updateMember: vi.fn(),
  updateSharing: vi.fn(),
}));
vi.mock('@/api/photoShowsApi', () => ({ getMapPhotoShows: vi.fn() }));
vi.mock('@/auth/AuthContext', () => ({ useAuth: vi.fn() }));
vi.mock('@/utils/map/mapListCache', () => ({ forgetMapLists: vi.fn() }));
// A map's slideshows are their own test's (MapShowsSection.test.jsx): here, where they show, with
// a control of their own as the real list's, the dialog's last (the Tab test's, finding 47)
vi.mock('@/components/shows/MapShowsSection', () => ({
  default: ({ mapId, locked }) => (
    <section data-test-shows={mapId} data-locked={String(locked)}>
      <button type='button'>Delete Europe highlights</button>
    </section>
  ),
}));

const SHARING = {
  owner: { name: 'Charlie', email: 'charlie@example.com' },
  members: [
    { userId: 'u2', name: 'Jo', email: 'jo@example.com', role: 'EDITOR' },
    { userId: 'u3', name: 'Alex', email: 'alex@example.com', role: 'CO_OWNER', travellerName: 'Alex' },
  ],
  invites: [{ id: 'i1', email: 'new@example.com', role: 'VIEWER', expiresAt: '2026-12-01' }],
  linkAccess: 'RESTRICTED',
  shareUrl: 'https://example.com/shared/ABCD',
  shareCode: 'ABCD-EFGH-JKMN',
};
const SHOWS = { shows: [], limit: 25, plan: 'REGULAR' };
const TRAVELLERS = [
  { id: 'tr1', name: 'Charlie', userId: 'u1' },
  { id: 'tr2', name: 'Alex', userId: 'u3' },
  { id: 'tr3', name: 'Mia' },
];

beforeEach(() => {
  vi.clearAllMocks();
  clearPanelCache();
  sessionStorage.clear();
  useAuth.mockReturnValue({ user: { id: 'u1', emailVerified: true } });
  getSharing.mockResolvedValue(SHARING);
  getMapPhotoShows.mockResolvedValue(SHOWS);
});

const open = (props = {}) => {
  const handlers = { onLeft: vi.fn(), onTransferred: vi.fn(), onClose: vi.fn() };
  render(
    <ShareDialog resource='maps' id='m1' name='Our map' role='OWNER' travellers={TRAVELLERS} currentUserId='u1' {...handlers} {...props} />,
    { wrapper: MemoryRouter },
  );
  return handlers;
};
const loaded = () => screen.findByText('People with access');
// The dialog's folding rows (ShareFoldRow), by id
const row = (id) => document.querySelector(`[data-share-row="${id}"]`);
const rowIds = () => [...document.querySelectorAll('[data-share-row]')].map((el) => el.getAttribute('data-share-row'));
const toggleOf = (id) => row(id).querySelector('[data-share-row-toggle]');
// The loading stamp in the dialog's place (ShareLoading)
const loader = () => document.querySelector('[data-share-loading]');
// "General access" also names its section
const generalAccess = () => document.getElementById('general-access');
// The dialog opened over the share dialog
const topDialog = () => [...document.querySelectorAll('[role="dialog"]')].pop();

describe('ShareDialog', () => {
  it('loads the sharing settings and lists who has access', async () => {
    open();
    await loaded();
    expect(screen.getByText('Share Our map')).toBeTruthy();
    expect(loader()).toBeNull();
    expect(getSharing).toHaveBeenCalledWith('maps', 'm1');
    expect(screen.getByText('You')).toBeTruthy();
    expect(screen.getByLabelText('Role for Jo').value).toBe('EDITOR');
    expect(screen.getByText('Traveller: Alex')).toBeTruthy();
    expect(screen.getByText(/Invited as viewer/)).toBeTruthy();
    expect(generalAccess().value).toBe('RESTRICTED');
  });

  it('a map’s "Put it on your website" asks for link access first, then gives the code (23 Nov 2026)', async () => {
    open();
    await loaded();
    expect(row('embed').textContent).toContain('Put it on your website');
    expect(row('embed').querySelector('[data-share-row-summary]').textContent).toBe('Needs “Anyone with the link” above');
    expect(within(row('embed')).getByText(/Choose “Anyone with the link” above/)).toBeTruthy();
  });

  it('a map shared by link gives the code for a website; a trip has none', async () => {
    getSharing.mockResolvedValue({ ...SHARING, linkAccess: 'ANYONE_WITH_LINK' });
    open();
    await loaded();
    expect(screen.getByLabelText('Code for your website').value).toContain('/embed/ABCD-EFGH-JKMN');
  });

  it('a trip’s dialog has no "Embed on your website", nor slideshows', async () => {
    getSharing.mockResolvedValue({ ...SHARING, linkAccess: 'ANYONE_WITH_LINK' });
    open({ resource: 'trips', id: 't1', name: 'Rome' });
    await loaded();
    expect(row('embed')).toBeNull();
    expect(row('slideshows')).toBeNull();
    expect(rowIds()).toEqual(['invite', 'access']);
  });

  it('shows the settings and slideshows it already has at once', async () => {
    remember('sharing:maps:m1', SHARING);
    await preloadPhotoShows('m1');
    getSharing.mockReturnValue(new Promise(() => {}));
    open();
    expect(loader()).toBeNull();
    expect(screen.getByText('People with access')).toBeTruthy();
    expect(document.querySelector('[data-test-shows]')).toBeTruthy();
  });

  it('says why the settings couldn’t be loaded', async () => {
    getSharing.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'Offline.' }));
    open();
    expect(await screen.findByText('Offline.')).toBeTruthy();
    expect(loader()).toBeNull();
  });

  it('offers a map’s roles with Co-owner, asking which of the free travellers', async () => {
    open();
    await loaded();
    const role = screen.getByLabelText('Role');
    expect([...role.querySelectorAll('option')].map((o) => o.textContent)).toEqual(['Viewer', 'Editor', 'Co-owner']);
    fireEvent.change(role, { target: { value: 'CO_OWNER' } });
    // Charlie and Alex have logins: only Mia is free
    const traveller = screen.getByLabelText('Which traveller is this?');
    expect([...traveller.querySelectorAll('option')].map((o) => o.textContent)).toEqual(['Mia']);
  });

  it('offers a trip only viewers and editors', async () => {
    open({ resource: 'trips' });
    await loaded();
    expect([...screen.getByLabelText('Role').querySelectorAll('option')].map((o) => o.textContent)).toEqual(['Viewer', 'Editor']);
    expect(screen.queryByText('Make owner')).toBeNull();
  });

  it('adds someone, says so and reads the settings again', async () => {
    addMember.mockResolvedValue({});
    open();
    await loaded();
    fireEvent.change(screen.getByLabelText('Email address'), { target: { value: 'sam@example.com' } });
    fireEvent.change(screen.getByLabelText('Role'), { target: { value: 'EDITOR' } });
    // The add-person form's own button, "Invite" (21 Dec 2026)
    fireEvent.click(within(screen.getByLabelText('Email address').closest('form')).getByText('Invite'));
    expect(await screen.findByText('Shared with sam@example.com. They’ve been emailed.')).toBeTruthy();
    expect(addMember).toHaveBeenCalledWith('maps', 'm1', { email: 'sam@example.com', role: 'EDITOR' });
    expect(getSharing).toHaveBeenCalledTimes(2);
  });

  it('shows the plan’s cap as the error', async () => {
    addMember.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'This map has 5 editors already.' }));
    open();
    await loaded();
    fireEvent.change(screen.getByLabelText('Email address'), { target: { value: 'sam@example.com' } });
    fireEvent.click(within(screen.getByLabelText('Email address').closest('form')).getByText('Invite'));
    expect(await screen.findByText('This map has 5 editors already.')).toBeTruthy();
  });

  it('changes a member’s role and the link access', async () => {
    updateMember.mockResolvedValue({});
    updateSharing.mockResolvedValue({});
    open();
    await loaded();
    fireEvent.change(screen.getByLabelText('Role for Jo'), { target: { value: 'VIEWER' } });
    await waitFor(() => expect(updateMember).toHaveBeenCalledWith('maps', 'm1', 'u2', 'VIEWER'));
    await waitFor(() => expect(generalAccess().disabled).toBe(false));
    fireEvent.change(generalAccess(), { target: { value: 'ANYONE_WITH_LINK' } });
    await waitFor(() => expect(updateSharing).toHaveBeenCalledWith('maps', 'm1', 'ANYONE_WITH_LINK'));
  });

  it('asks before removing a member or cancelling an invite', async () => {
    removeMember.mockResolvedValue({});
    cancelInvite.mockResolvedValue({});
    open();
    await loaded();
    fireEvent.click(screen.getByLabelText('Remove Jo'));
    expect(screen.getByText('Remove Jo?')).toBeTruthy();
    fireEvent.click(screen.getByText('Remove'));
    await waitFor(() => expect(removeMember).toHaveBeenCalledWith('maps', 'm1', 'u2'));
    await waitFor(() => expect(screen.queryByText('Remove Jo?')).toBeNull());
    fireEvent.click(screen.getByLabelText('Cancel the invite to new@example.com'));
    fireEvent.click(within(topDialog()).getByText('Cancel the invite', { selector: 'button, button *' }));
    await waitFor(() => expect(cancelInvite).toHaveBeenCalledWith('maps', 'm1', 'i1'));
  });

  // 2 Jan 2027, the browser test run's finding 37: a role changed or someone removed said nothing,
  // on screen or read out, where adding someone does
  describe('says what changed, as adding someone does, keeping the focus in the list', () => {
    const accessList = () => document.querySelector('ul[aria-label="People with access"]');
    const openAccess = () => {
      if (row('access').getAttribute('data-open') !== 'true') fireEvent.click(toggleOf('access'));
    };

    it('a role changed: "Jo is now a viewer.", read out, the focus back on her dropdown', async () => {
      updateMember.mockResolvedValue({});
      open();
      await loaded();
      openAccess();
      getSharing.mockResolvedValue({ ...SHARING, members: [{ ...SHARING.members[0], role: 'VIEWER' }, SHARING.members[1]] });
      const select = screen.getByLabelText('Role for Jo');
      select.focus();
      fireEvent.change(select, { target: { value: 'VIEWER' } });
      // A browser drops the focus from the dropdown locked while it saves
      select.blur();
      const notice = await screen.findByText('Jo is now a viewer.');
      expect(notice.getAttribute('role')).toBe('status');
      expect(notice.closest('[data-share-top]')).toBeTruthy();
      await waitFor(() => expect(document.activeElement).toBe(screen.getByLabelText('Role for Jo')));
      expect(screen.getByLabelText('Role for Jo').value).toBe('VIEWER');
    });

    it('a trip’s: "Jo is now an editor."', async () => {
      updateMember.mockResolvedValue({});
      getSharing.mockResolvedValue({ ...SHARING, members: [{ ...SHARING.members[0], role: 'VIEWER' }], invites: [] });
      open({ resource: 'trips', id: 't1', name: 'Rome' });
      await loaded();
      fireEvent.change(screen.getByLabelText('Role for Jo'), { target: { value: 'EDITOR' } });
      expect(await screen.findByText('Jo is now an editor.')).toBeTruthy();
      expect(updateMember).toHaveBeenCalledWith('trips', 't1', 'u2', 'EDITOR');
    });

    it('someone removed: "Jo no longer has access to this map.", the focus on the next person', async () => {
      removeMember.mockResolvedValue({});
      open();
      await loaded();
      openAccess();
      getSharing.mockResolvedValue({ ...SHARING, members: [SHARING.members[1]] });
      fireEvent.click(screen.getByLabelText('Remove Jo'));
      fireEvent.click(within(topDialog()).getByText('Remove'));
      const notice = await screen.findByText('Jo no longer has access to this map.');
      expect(notice.getAttribute('role')).toBe('status');
      await waitFor(() => expect(screen.queryByText('Remove Jo?')).toBeNull());
      await waitFor(() => expect(document.activeElement).toBe(screen.getByLabelText('Role for Alex')));
    });

    it('the last invite cancelled: says so, the focus on the person before it', async () => {
      cancelInvite.mockResolvedValue({});
      open();
      await loaded();
      openAccess();
      getSharing.mockResolvedValue({ ...SHARING, invites: [] });
      fireEvent.click(screen.getByLabelText('Cancel the invite to new@example.com'));
      fireEvent.click(within(topDialog()).getByText('Cancel the invite', { selector: 'button, button *' }));
      expect(await screen.findByText('The invite to new@example.com is cancelled.')).toBeTruthy();
      await waitFor(() => expect(document.activeElement).toBe(screen.getByLabelText('Role for Alex')));
    });

    it('a trip’s last person removed: "… to this trip.", the focus on the list', async () => {
      const TRIP = { ...SHARING, members: [SHARING.members[0]], invites: [] };
      getSharing.mockResolvedValue(TRIP);
      removeMember.mockResolvedValue({});
      open({ resource: 'trips', id: 't1', name: 'Rome' });
      await loaded();
      openAccess();
      getSharing.mockResolvedValue({ ...TRIP, members: [] });
      fireEvent.click(screen.getByLabelText('Remove Jo'));
      fireEvent.click(within(topDialog()).getByText('Remove'));
      expect(await screen.findByText('Jo no longer has access to this trip.')).toBeTruthy();
      await waitFor(() => expect(document.activeElement).toBe(accessList()));
    });

    it('a refused removal says why in its own box, which stays, and nothing in the list moves', async () => {
      removeMember.mockRejectedValue(Object.assign(new Error('x'), { friendlyMessage: 'That didn’t work.' }));
      open();
      await loaded();
      openAccess();
      fireEvent.click(screen.getByLabelText('Remove Jo'));
      fireEvent.click(within(topDialog()).getByText('Remove'));
      expect(await within(topDialog()).findByText('That didn’t work.')).toBeTruthy();
      expect(screen.getByText('Remove Jo?')).toBeTruthy();
      expect(screen.queryByText('Jo no longer has access to this map.')).toBeNull();
    });
  });

  it('makes a member the owner, forgetting the map lists', async () => {
    const map = { id: 'm1', name: 'Our map' };
    transferMap.mockResolvedValue({ map });
    const { onTransferred } = open();
    await loaded();
    fireEvent.click(screen.getByLabelText('Make Jo the owner'));
    expect(screen.getByText('Make Jo the owner?')).toBeTruthy();
    fireEvent.click(within(topDialog()).getByText('Make owner'));
    await waitFor(() => expect(onTransferred).toHaveBeenCalledWith({ stayed: true, map }));
    expect(transferMap).toHaveBeenCalledWith('m1', { userId: 'u2', stayAsEditor: true });
    expect(forgetMapLists).toHaveBeenCalled();
  });

  it('lets a co-owner manage, but never change or remove another co-owner, nor hand the map over', async () => {
    open({ role: 'CO_OWNER', currentUserId: 'u9' });
    await loaded();
    expect(screen.getByText('Charlie')).toBeTruthy();
    expect(screen.getByText('charlie@example.com')).toBeTruthy();
    expect(screen.getByLabelText('Role for Alex').disabled).toBe(true);
    expect(screen.queryByLabelText('Remove Alex')).toBeNull();
    expect(screen.getByLabelText('Remove Jo')).toBeTruthy();
    expect(screen.queryByText('Make owner')).toBeNull();
  });

  it('lets a co-owner leave from their own row', async () => {
    removeMember.mockResolvedValue({});
    const { onLeft } = open({ role: 'CO_OWNER', currentUserId: 'u3' });
    await loaded();
    fireEvent.click(screen.getByLabelText('Leave this map'));
    expect(screen.getByText('Leave this map?')).toBeTruthy();
    fireEvent.click(screen.getByText('Leave'));
    await waitFor(() => expect(onLeft).toHaveBeenCalled());
    expect(removeMember).toHaveBeenCalledWith('maps', 'm1', 'u3');
  });

  it('makes a new link after asking', async () => {
    resetShareLink.mockResolvedValue({});
    open();
    await loaded();
    fireEvent.click(screen.getByText('Make a new link'));
    fireEvent.click(screen.getByText('Make a new link'));
    expect(await screen.findByText('A new link is ready. The old one no longer works.')).toBeTruthy();
    expect(resetShareLink).toHaveBeenCalledWith('maps', 'm1');
  });

  describe('with an unverified email address', () => {
    beforeEach(() => useAuth.mockReturnValue({ user: { id: 'u1', emailVerified: false } }));

    it('locks every change but copying the link, and says why', async () => {
      open();
      await loaded();
      expect(screen.getByText(/need a verified email address/)).toBeTruthy();
      expect(screen.getByText('your account page').closest('a').getAttribute('href')).toBe('/account');
      expect(screen.queryByLabelText('Email address')).toBeNull();
      expect(screen.getByLabelText('Role for Jo').disabled).toBe(true);
      expect(screen.getByLabelText('Remove Jo').disabled).toBe(true);
      expect(generalAccess().disabled).toBe(true);
      expect(screen.queryByText('Make owner')).toBeNull();
      expect(screen.queryByText('Reset link')).toBeNull();
      expect(document.querySelector('[data-share-link-copy]').disabled).toBe(false);
    });

    it('tells a viewer that leaving needs it too', () => {
      open({ role: 'VIEWER', currentUserId: 'u5' });
      expect(screen.getByText(/Leaving it needs a verified email address/)).toBeTruthy();
      expect(screen.queryByText('Remove me from this map')).toBeNull();
    });
  });

  it('tells a viewer their role and who manages it, letting them leave, loading nothing', async () => {
    removeMember.mockResolvedValue({});
    const { onLeft } = open({ role: 'VIEWER', currentUserId: 'u5' });
    expect(screen.getByText(/You’re a viewer on this map\. Only its owner, co-owners and editors can change who has access\./)).toBeTruthy();
    expect(getSharing).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText('Remove me from this map'));
    await waitFor(() => expect(onLeft).toHaveBeenCalled());
    expect(removeMember).toHaveBeenCalledWith('maps', 'm1', 'u5');
  });

  it('tells a trip’s viewer the people who own or edit its map manage it', () => {
    open({ resource: 'trips', role: 'VIEWER', currentUserId: 'u5' });
    expect(screen.getByText(/You’re a viewer on this trip\. Only the people who own or edit its map can change who has access\./)).toBeTruthy();
    expect(screen.getByText('Remove me from this trip')).toBeTruthy();
  });

  // 2 Jan 2027, the user: "editors and owners should have pretty much the same powers … give editors
  // sharing too", within their own role
  describe('an editor', () => {
    const EDITORS_VIEW = {
      ...SHARING,
      members: [...SHARING.members, { userId: 'u4', name: 'Sam', email: 'sam@example.com', role: 'VIEWER' }],
      invites: [...SHARING.invites, { id: 'i2', email: 'mia@example.com', role: 'CO_OWNER', travellerId: 'tr3', travellerName: 'Mia', expiresAt: '2026-12-01' }],
    };
    const optionsOf = (select) => [...select.querySelectorAll('option')].map((o) => o.textContent);
    const personRow = (userId) => document.querySelector(`[data-access-person="${userId}"]`);
    beforeEach(() => {
      useAuth.mockReturnValue({ user: { id: 'u2', emailVerified: true } });
      getSharing.mockResolvedValue(EDITORS_VIEW);
    });

    it('gets the sharing controls: the link, its access, inviting people and the people with access', async () => {
      open({ role: 'EDITOR', currentUserId: 'u2' });
      await loaded();
      expect(getSharing).toHaveBeenCalledWith('maps', 'm1');
      expect(rowIds()).toEqual(['invite', 'access', 'embed', 'slideshows']);
      expect(generalAccess().disabled).toBe(false);
      expect(screen.getByText('Make a new link')).toBeTruthy();
      expect(document.querySelector('[data-share-pass] [data-share-role]')).toBeNull();
    });

    it('offers only Viewer and Editor, when inviting and on a viewer’s or editor’s row', async () => {
      open({ role: 'EDITOR', currentUserId: 'u2' });
      await loaded();
      expect(optionsOf(screen.getByLabelText('Role'))).toEqual(['Viewer', 'Editor']);
      expect(row('invite').textContent).toContain('By email, as a viewer or editor');
      expect(screen.queryByLabelText('Which traveller is this?')).toBeNull();
      expect(optionsOf(screen.getByLabelText('Role for Sam'))).toEqual(['Viewer', 'Editor']);
      expect(screen.getByLabelText('Role for Sam').disabled).toBe(false);
      expect(screen.getByLabelText('Remove Sam')).toBeTruthy();
      // The viewer's invite can be cancelled
      expect(screen.getByLabelText('Cancel the invite to new@example.com')).toBeTruthy();
    });

    it('shows no controls on a co-owner’s row, the owner’s, or a co-owner’s invite', async () => {
      open({ role: 'EDITOR', currentUserId: 'u2' });
      await loaded();
      // The co-owner's role in words, with no dropdown or bin
      expect(screen.queryByLabelText('Role for Alex')).toBeNull();
      expect(screen.queryByLabelText('Remove Alex')).toBeNull();
      expect(personRow('u3').querySelector('[data-member-role-words]').textContent).toBe('Co-owner');
      expect(personRow('u3').querySelector('select, button')).toBeNull();
      // The owner's row: "Owner", nothing to press
      const ownerRow = document.querySelector('[data-access-owner]');
      expect(ownerRow.textContent).toContain('Owner');
      expect(ownerRow.querySelector('select, button')).toBeNull();
      // A co-owner's invite: no bin; and no one made the owner
      expect(screen.queryByLabelText('Cancel the invite to mia@example.com')).toBeNull();
      expect(screen.getByText(/Invited as co-owner \(Mia\)/)).toBeTruthy();
      expect(screen.queryByText('Make owner')).toBeNull();
    });

    it('changes a viewer to an editor, saying so', async () => {
      updateMember.mockResolvedValue({});
      open({ role: 'EDITOR', currentUserId: 'u2' });
      await loaded();
      fireEvent.change(screen.getByLabelText('Role for Sam'), { target: { value: 'EDITOR' } });
      await waitFor(() => expect(updateMember).toHaveBeenCalledWith('maps', 'm1', 'u4', 'EDITOR'));
      expect(await screen.findByText('Sam is now an editor.')).toBeTruthy();
    });

    it('leaves from their own row, as a co-owner does', async () => {
      removeMember.mockResolvedValue({});
      const { onLeft } = open({ role: 'EDITOR', currentUserId: 'u2' });
      await loaded();
      expect(screen.getByLabelText('Role for Jo').disabled).toBe(true);
      fireEvent.click(screen.getByLabelText('Leave this map'));
      fireEvent.click(screen.getByText('Leave'));
      await waitFor(() => expect(onLeft).toHaveBeenCalled());
      expect(removeMember).toHaveBeenCalledWith('maps', 'm1', 'u2');
    });

    it('on a trip: manages it when its reply says so, never by the role alone', async () => {
      const { unmount } = render(
        <ShareDialog resource='trips' id='t1' name='Rome' role='EDITOR' manages currentUserId='u2' onClose={() => {}} />,
        { wrapper: MemoryRouter },
      );
      await loaded();
      expect(getSharing).toHaveBeenCalledWith('trips', 't1');
      expect(optionsOf(screen.getByLabelText('Role'))).toEqual(['Viewer', 'Editor']);
      unmount();
      getSharing.mockClear();
      // Someone on the trip alone, an editor of it
      render(<ShareDialog resource='trips' id='t1' name='Rome' role='EDITOR' manages={false} currentUserId='u2' onClose={() => {}} />, { wrapper: MemoryRouter });
      expect(screen.getByText(/You’re an editor on this trip\. Only the people who own or edit its map can change who has access\./)).toBeTruthy();
      expect(getSharing).not.toHaveBeenCalled();
    });
  });

  // 1 Jan 2027, the browser test run's finding 39: Ella, a viewer of Riley's map who isn't on the
  // trip herself, was offered "Remove me from this trip", which answered "That person doesn't have access"
  describe('a trip seen only through its map', () => {
    it('offers no leaving, only the way to leave the map', () => {
      open({ resource: 'trips', id: 't1', role: 'VIEWER', currentUserId: 'u5', canLeave: false, throughMap: 'Riley’s travels' });
      expect(screen.getByText(/You’re a viewer on this trip\./)).toBeTruthy();
      expect(screen.queryByText('Remove me from this trip')).toBeNull();
      const note = document.querySelector('[data-share-through-map]');
      expect(note.textContent).toBe('You see this trip through its map, “Riley’s travels”. To leave, press “Share this map” on the map and choose “Remove me from this map”.');
      expect(removeMember).not.toHaveBeenCalled();
    });

    it('with no map to name, shows nothing about leaving', () => {
      open({ resource: 'trips', id: 't1', role: 'EDITOR', currentUserId: 'u5', canLeave: false });
      expect(screen.getByText(/You’re an editor on this trip\./)).toBeTruthy();
      expect(screen.queryByText('Remove me from this trip')).toBeNull();
      expect(document.querySelector('[data-share-through-map]')).toBeNull();
    });

    it('unverified: no "leaving needs a verified email" either, as there is nothing to leave here', () => {
      useAuth.mockReturnValue({ user: { id: 'u5', emailVerified: false } });
      open({ resource: 'trips', id: 't1', role: 'VIEWER', currentUserId: 'u5', canLeave: false, throughMap: 'Riley’s travels' });
      expect(screen.queryByText(/Leaving it needs a verified email address/)).toBeNull();
      expect(document.querySelector('[data-share-through-map]')).toBeTruthy();
    });

    it('on the trip itself: leaves it', async () => {
      removeMember.mockResolvedValue({});
      const { onLeft } = open({ resource: 'trips', id: 't1', role: 'VIEWER', currentUserId: 'u5', canLeave: true, throughMap: 'Riley’s travels' });
      expect(document.querySelector('[data-share-through-map]')).toBeNull();
      fireEvent.click(screen.getByText('Remove me from this trip'));
      await waitFor(() => expect(onLeft).toHaveBeenCalled());
      expect(removeMember).toHaveBeenCalledWith('trips', 't1', 'u5');
    });
  });

  // No "Done" button (14 Dec 2026, the user's wish): the close stamp closes it
  it('closes with its close stamp, and has no Done button', () => {
    const { onClose } = open({ role: 'VIEWER' });
    expect(screen.queryByText('Done')).toBeNull();
    fireEvent.click(screen.getByLabelText('Close'));
    expect(onClose).toHaveBeenCalled();
  });
});

// 17 Dec 2026, the user's design: a picture of the map beside its name and who can open it, the
// link, then rows that each fold open under their row (the user's choice)
describe('ShareDialog: the layout', () => {
  // 21 Dec 2026, the user's pick from the design lab: "easy use option 2 anywhere we have the share
  // modal like that", the boarding pass
  it('is a boarding pass: who can open it and the facts, the picture on its stub, the link, then four folded tickets', async () => {
    open({ picture: { codes: ['FR', 'IT', 'XE'], pins: [{ id: 'p1', latitude: 48.86, longitude: 2.29 }] } });
    await loaded();
    expect(screen.getByRole('heading', { level: 2, name: 'Share Our map' })).toBeTruthy();
    const pass = document.querySelector('[data-share-pass]');
    // The name said once, in the title strip
    expect(document.querySelector('[data-share-name]')).toBeNull();
    expect(pass.textContent).not.toContain('Our map');
    expect(pass.contains(generalAccess())).toBe(true);
    expect(screen.getByLabelText('Who can open it')).toBe(generalAccess());
    // Your role, the people it's shared with (two members and an invite), the places shown
    const facts = [...pass.querySelectorAll('[data-share-fact]')].map((f) => [f.querySelector('dt').textContent, f.querySelector('dd').textContent]);
    expect(facts).toEqual([
      ['Role', 'Owner'],
      ['People', '3'],
      ['Places', '3'],
    ]);
    // France, Italy and the UK (England's) in gold on the stub, the pin on it
    const stub = pass.querySelector('[data-share-stub]');
    expect(stub.querySelector('[data-share-picture]').getAttribute('data-lit')).toBe('3');
    expect(stub.querySelectorAll('[data-picture-pin]')).toHaveLength(1);
    // The link under it, named, its copy icon inside the field, Share the burgundy button with its word
    const link = document.querySelector('[data-share-link-feature]');
    expect(screen.getByLabelText('Share link').value).toBe(`${window.location.origin}/shared/ABCD-EFGH-JKMN`);
    // Named over it, with "Make a new link" at the right of that row (21 Dec 2026, the user's wish)
    const title = link.parentElement.querySelector('[data-share-link-title]');
    expect(title.querySelector('label').textContent).toBe('Share link');
    expect(document.getElementById(title.querySelector('label').getAttribute('for'))).toBe(screen.getByLabelText('Share link'));
    expect(within(title).getByText('Make a new link').tagName).toBe('BUTTON');
    expect(link.querySelector('[data-share-link-field] [data-share-link-copy]')).toBeTruthy();
    expect(within(link).getByText('Share').closest('button').className).toContain('btn-poster');
    expect(link.compareDocumentPosition(pass) & Node.DOCUMENT_POSITION_PRECEDING).toBeTruthy();
    expect(screen.getByText('Make a new link')).toBeTruthy();
    // The rows in the design's order, each a slim ticket folded to start with, with its line
    expect(rowIds()).toEqual(['invite', 'access', 'embed', 'slideshows']);
    expect([...document.querySelectorAll('[data-share-row] h3')].map((h) => h.querySelector('[id$="-title"]').textContent)).toEqual([
      'Invite people',
      'People with access',
      'Put it on your website',
      'Slideshows',
    ]);
    expect([...document.querySelectorAll('[data-share-row-summary]')].map((line) => line.textContent)).toEqual([
      'By email, as a viewer, editor or co-owner',
      '3 people · you’re the owner',
      'Needs “Anyone with the link” above',
      '0 saved, each with its own link',
    ]);
    for (const id of rowIds()) {
      expect(row(id).className).toContain('stub-ticket-slim');
      expect(toggleOf(id).getAttribute('aria-expanded')).toBe('false');
      expect(row(id).querySelector('[data-share-row-body]').hidden).toBe(true);
    }
    // People with access: you first, the owner, each on a disc, then the members and the invite
    const people = row('access').querySelector('ul[aria-label="People with access"]');
    expect([...people.querySelectorAll('[data-person-disc]')].map((d) => d.textContent)).toEqual(['?', 'JO', 'AL', '']);
    expect(people.querySelector('[data-access-owner]').textContent).toContain('You');
    expect(within(row('access')).getByText('ABCD-EFGH-JKMN')).toBeTruthy();
  });

  it('each row folds open under itself, arrow up while open, one at a time, and stays as left for the visit', async () => {
    const { onClose } = open();
    await loaded();
    const arrow = () => toggleOf('invite').querySelector(':scope > svg').getAttribute('class');
    const openRows = () => rowIds().filter((id) => toggleOf(id).getAttribute('aria-expanded') === 'true');
    expect(arrow()).not.toContain('rotate-180');
    fireEvent.click(toggleOf('invite'));
    expect(toggleOf('invite').getAttribute('aria-expanded')).toBe('true');
    expect(row('invite').querySelector('[data-share-row-body]').hidden).toBe(false);
    expect(arrow()).toContain('rotate-180');
    expect(within(row('invite')).getByLabelText('Email address')).toBeTruthy();
    expect(openRows()).toEqual(['invite']);
    // 17 Dec 2026, the user's wish: "when i open 1 collapsable menu the others should close"
    fireEvent.click(toggleOf('slideshows'));
    expect(openRows()).toEqual(['slideshows']);
    expect(row('invite').querySelector('[data-share-row-body]').hidden).toBe(true);
    expect(arrow()).not.toContain('rotate-180');
    fireEvent.click(toggleOf('access'));
    expect(openRows()).toEqual(['access']);
    // Pressed again, it closes, leaving none open
    fireEvent.click(toggleOf('access'));
    expect(openRows()).toEqual([]);
    // Each row's section is named by the row's name alone
    expect(screen.getByRole('region', { name: 'Slideshows' })).toBe(row('slideshows'));
    expect(screen.getByRole('region', { name: 'People with access' })).toBe(row('access'));
    // Opened again in the visit, as it was left
    fireEvent.click(toggleOf('embed'));
    expect(onClose).not.toHaveBeenCalled();
    cleanup();
    open();
    await loaded();
    expect(openRows()).toEqual(['embed']);
  });

  // 21 Dec 2026, the user's wish: "i dont like the section at the bottom having a scroll bar. the
  // whole component should scroll instead. except the header fixed at the top" (from 17 Dec the
  // rows scrolled on their own under the pass and the link)
  it('scrolls as a whole under its title strip, the rows with no scroll of their own', async () => {
    open({ picture: { codes: ['FR'] } });
    await loaded();
    const dialog = document.querySelector('[role="dialog"]');
    const body = dialog.querySelector('[data-modal-body]');
    expect(body.className).toContain('overflow-y-auto');
    expect(body.hasAttribute('data-split')).toBe(false);
    // The title strip outside what scrolls
    expect(body.contains(dialog.querySelector('[data-panel-header]'))).toBe(false);
    const top = body.querySelector('[data-share-top]');
    const rows = body.querySelector('[data-share-rows]');
    expect(top.querySelector('[data-share-pass]')).toBeTruthy();
    expect(top.querySelector('[data-share-link-feature]')).toBeTruthy();
    expect(rows.querySelectorAll('[data-share-row]')).toHaveLength(4);
    expect(document.querySelector('[data-share-scroll]')).toBeNull();
    // Straight in the body that scrolls, with no scroll of their own
    expect(rows.parentElement).toBe(body);
    expect(rows.className).not.toMatch(/overflow/);
    fireEvent.click(toggleOf('slideshows'));
    expect(top.contains(row('slideshows'))).toBe(false);
  });

  it('keeps a half-typed address while its row is folded by another', async () => {
    open();
    await loaded();
    fireEvent.click(toggleOf('invite'));
    fireEvent.change(screen.getByLabelText('Email address'), { target: { value: 'sam@exa' } });
    // Folded by opening another row, then opened again
    fireEvent.click(toggleOf('access'));
    expect(row('invite').querySelector('[data-share-row-body]').hidden).toBe(true);
    fireEvent.click(toggleOf('invite'));
    expect(screen.getByLabelText('Email address').value).toBe('sam@exa');
  });

  // The browser test run's finding 47 (1 Jan 2027): Tab from "Slideshows" went out through the
  // map page behind, as the trap counted the controls in the folded-up rows
  it('keeps Tab inside: from the last row round to the top, never into what the folded rows hold', async () => {
    open();
    await loaded();
    const dialog = document.querySelector('[role="dialog"]');
    // The folded rows hold controls Tab can't reach, the folded slideshows' last of all
    expect(dialog.querySelectorAll('[data-share-row-body][hidden] button').length).toBeGreaterThan(0);
    const all = [...dialog.querySelectorAll('button')];
    expect(all.at(-1).textContent).toBe('Delete Europe highlights');
    expect(all.at(-1).closest('[hidden]')).toBeTruthy();
    const reachable = () =>
      [...dialog.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])')].filter(
        (el) => !el.closest('[hidden], [aria-hidden="true"]'),
      );
    const tab = (shiftKey = false) => fireEvent.keyDown(document.activeElement, { key: 'Tab', shiftKey });
    expect(reachable().at(-1)).toBe(toggleOf('slideshows'));
    // Opened on its first control (the loading stamp's dialog hands over once the page settles)
    await waitFor(() => expect(document.activeElement).toBe(reachable()[0]));
    toggleOf('slideshows').focus();
    expect(tab()).toBe(false);
    expect(document.activeElement).toBe(reachable()[0]);
    expect(tab(true)).toBe(false);
    expect(document.activeElement).toBe(toggleOf('slideshows'));
    // With "Invite people" open, its fields are in and the last row still ends it
    fireEvent.click(toggleOf('invite'));
    expect(reachable()).toContain(screen.getByLabelText('Email address'));
    expect(reachable().at(-1)).toBe(toggleOf('slideshows'));
    toggleOf('slideshows').focus();
    tab();
    expect(document.activeElement).toBe(reachable()[0]);
    // With the slideshows open, their last control ends it
    fireEvent.click(toggleOf('slideshows'));
    const last = screen.getByText('Delete Europe highlights');
    expect(reachable().at(-1)).toBe(last);
    last.focus();
    expect(tab()).toBe(false);
    expect(document.activeElement).toBe(reachable()[0]);
    tab(true);
    expect(document.activeElement).toBe(last);
  });

  // A map's editors manage it since 2 Jan 2027: a viewer is the one who can't
  it('shows someone who can’t manage it the picture and their role, with no link', async () => {
    open({ role: 'VIEWER', currentUserId: 'u5', picture: { codes: ['FR'] } });
    // Their role a fact on the boarding pass, and why they can't change it inside it
    expect(document.querySelector('[data-share-fact="role"] dd').textContent).toBe('Viewer');
    expect(document.querySelector('[data-share-fact="people"]')).toBeNull();
    expect(document.querySelector('[data-share-pass] [data-share-role]').textContent).toBe(
      'You’re a viewer on this map. Only its owner, co-owners and editors can change who has access.',
    );
    expect(document.querySelector('[data-share-picture]').getAttribute('data-lit')).toBe('1');
    expect(document.querySelector('[data-share-link-feature]')).toBeNull();
    expect(generalAccess()).toBeNull();
    expect(rowIds()).toEqual([]);
  });

  it('in the atlas look, its title is big and as written, not in capitals', async () => {
    render(
      <SiteLookContext.Provider value='atlas'>
        <ShareDialog resource='maps' id='m1' name='Our map' role='OWNER' currentUserId='u1' onClose={() => {}} />
      </SiteLookContext.Provider>,
      { wrapper: MemoryRouter },
    );
    await loaded();
    const title = document.querySelector('[data-plain-title]');
    expect(title.textContent).toBe('Share Our map');
    expect(title.className).toContain('text-3xl');
    expect(title.className).not.toContain('uppercase');
    expect(document.querySelector('[role="dialog"]').className).toContain('max-w-2xl');
  });

  it('a viewer gets no rows at all', () => {
    open({ role: 'VIEWER', currentUserId: 'u5' });
    expect(document.querySelector('[data-share-rows]')).toBeNull();
    expect(screen.getByText('Remove me from this map')).toBeTruthy();
  });

  it('a trip’s picture lights its countries', async () => {
    open({ resource: 'trips', id: 't1', name: 'Rome', picture: { codes: ['IT', 'VA'] } });
    await loaded();
    expect(screen.getByRole('heading', { level: 2, name: 'Share Rome' })).toBeTruthy();
    expect(document.querySelector('[data-share-fact="places"] dd').textContent).toBe('2');
    // A trip's people are viewers or editors
    expect(row('invite').querySelector('[data-share-row-summary]').textContent).toBe('By email, as a viewer or editor');
    // The Vatican has no shape of its own (a dot on the map): Italy alone
    expect(document.querySelector('[data-share-picture]').getAttribute('data-lit')).toBe('1');
  });
});

// 17 Dec 2026, the user's wish: "a custom loading spinner that runs and doesnt show the actual
// container until everything has loaded. like the passport does on its page"
describe('ShareDialog: loading', () => {
  it('is the loading stamp, never the dialog, until the settings and the slideshows are in', async () => {
    let settings;
    let shows;
    getSharing.mockReturnValue(new Promise((resolve) => (settings = resolve)));
    getMapPhotoShows.mockReturnValue(new Promise((resolve) => (shows = resolve)));
    open();
    expect(loader()).toBeTruthy();
    expect(loader().textContent).toContain('Opening sharing…');
    expect(loader().querySelector('[data-panel-busy][role="status"]')).toBeTruthy();
    expect(loader().querySelector('[data-busy-ring]')).toBeTruthy();
    // The dialog's own frame and title, as big as it will open, and nothing of its contents
    const shell = loader().closest('[role="dialog"]');
    expect(shell.getAttribute('aria-labelledby')).toBeTruthy();
    expect(document.getElementById(shell.getAttribute('aria-labelledby')).textContent).toBe('Share Our map');
    expect(shell.className).toContain('max-w-2xl');
    // Its contents only laid out unseen underneath, to be as tall
    expect(loader().querySelector('[data-share-unseen]').getAttribute('aria-hidden')).toBe('true');
    expect(loader().querySelector('[data-share-unseen]').className).toContain('invisible');
    expect(document.querySelector('[data-share-rows]')).toBeNull();

    settings(SHARING);
    // The settings alone aren't enough: the slideshows are still on their way
    await waitFor(() => expect(getMapPhotoShows).toHaveBeenCalledWith('m1'));
    await Promise.resolve();
    expect(loader()).toBeTruthy();
    expect(document.querySelector('[data-share-rows]')).toBeNull();

    shows(SHOWS);
    await loaded();
    expect(loader()).toBeNull();
    expect(screen.getByText('Share Our map')).toBeTruthy();
    // Kept, so the slideshows' section shows them at once
    expect(keptPhotoShows('m1')).toEqual(SHOWS);
    expect(document.querySelector('[data-test-shows]')).toBeTruthy();
  });

  it('waits for the map page’s request for the slideshows instead of asking again', async () => {
    let shows;
    getMapPhotoShows.mockReturnValueOnce(new Promise((resolve) => (shows = resolve)));
    preloadPhotoShows('m1');
    open();
    expect(loader()).toBeTruthy();
    shows(SHOWS);
    await loaded();
    expect(getMapPhotoShows).toHaveBeenCalledTimes(1);
  });

  it('opens even when the slideshows couldn’t be loaded (their section asks again)', async () => {
    getMapPhotoShows.mockRejectedValue(new Error('offline'));
    open();
    await loaded();
    expect(document.querySelector('[data-test-shows]')).toBeTruthy();
  });

  it('closes with Escape or a press on the dimmed page while it loads', () => {
    getSharing.mockReturnValue(new Promise(() => {}));
    const first = open();
    fireEvent.keyDown(document, { key: 'Escape' });
    expect(first.onClose).toHaveBeenCalledTimes(1);
    const shell = loader().closest('[role="dialog"]');
    fireEvent.mouseDown(shell.parentElement);
    expect(first.onClose).toHaveBeenCalledTimes(2);
    // A press on the card itself doesn't
    fireEvent.mouseDown(loader());
    expect(first.onClose).toHaveBeenCalledTimes(2);
    // Its close stamp does
    fireEvent.click(screen.getByRole('button', { name: 'Close' }));
    expect(first.onClose).toHaveBeenCalledTimes(3);
  });

  it('waits for nothing it doesn’t show: a trip’s owner for the settings alone, a viewer for nothing', async () => {
    const { unmount } = render(
      <ShareDialog resource='trips' id='t1' name='Rome' role='OWNER' currentUserId='u1' onClose={() => {}} />,
      { wrapper: MemoryRouter },
    );
    expect(loader()).toBeTruthy();
    await loaded();
    unmount();
    render(<ShareDialog resource='maps' id='m1' name='Our map' role='VIEWER' currentUserId='u5' onClose={() => {}} />, { wrapper: MemoryRouter });
    expect(loader()).toBeNull();
    expect(screen.getByText('Share Our map')).toBeTruthy();
    expect(getMapPhotoShows).not.toHaveBeenCalled();
  });
});

// A map's slideshows of chosen photos, each with its own link (25 Nov 2026): its editors'
describe('ShareDialog: the map’s slideshows', () => {
  const shows = () => document.querySelector('[data-test-shows]');

  it('lists them for the owner and an editor of a map, locked until the email is verified', async () => {
    open();
    await loaded();
    // Waited for, as the next test does: the slideshows can come after the people with access
    // (26 Dec 2026: null under a full run's load)
    await waitFor(() => expect(shows()).toBeTruthy());
    expect(shows().getAttribute('data-test-shows')).toBe('m1');
    expect(shows().getAttribute('data-locked')).toBe('false');
  });

  it('lists them for an editor, locked until the email is verified, beside the sharing settings', async () => {
    useAuth.mockReturnValue({ user: { id: 'u2', emailVerified: false } });
    open({ role: 'EDITOR', currentUserId: 'u2' });
    await waitFor(() => expect(shows()).toBeTruthy());
    expect(shows().getAttribute('data-locked')).toBe('true');
    // An editor manages sharing too since 2 Jan 2027
    expect(getSharing).toHaveBeenCalledWith('maps', 'm1');
  });

  it('not for a viewer, nor on a trip', async () => {
    const { unmount } = render(<ShareDialog resource='maps' id='m1' name='Our map' role='VIEWER' currentUserId='u1' onClose={() => {}} />, { wrapper: MemoryRouter });
    expect(shows()).toBeNull();
    unmount();
    render(<ShareDialog resource='trips' id='t1' name='Lisbon' role='OWNER' currentUserId='u1' onClose={() => {}} />, { wrapper: MemoryRouter });
    await loaded();
    expect(shows()).toBeNull();
  });
});
