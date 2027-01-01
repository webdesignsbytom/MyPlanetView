// A map's editors manage its sharing, as its owner and co-owners do (2 Jan 2027, the user: "editors
// and owners should have pretty much the same powers … give editors sharing too"), nobody giving or
// taking more than their own role: an editor adds, changes and removes viewers and editors, cancels
// their invites, and sets the link, but never makes, changes or removes a co-owner or the owner,
// hands the map over or deletes it (utils/access.js canManageSharing, canSetMemberRole,
// canRemoveMember, canCancelInvite). A trip's sharing goes by the role on its map.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, sentEmails, signUp, testEmail } from './helpers.js';

afterAll(cleanUp);

const EDITOR_LIMIT = 'An editor can add, change and remove viewers and editors only.';
const shareEmailTo = (to) => sentEmails().filter((e) => e.to === to && e.template === 'shareEmail');

describe("a map's editor manages its sharing, within their own role", () => {
  let owner;
  let coOwner;
  let editor;
  let viewer;
  let friend;
  let second;
  let stranger;
  let map;
  let kid;
  let viewerInvite;
  let editorInvite;
  const members = () => `/api/maps/${map.id}/members`;

  beforeAll(async () => {
    owner = await signUp('EsOwner');
    coOwner = await signUp('EsMum');
    editor = await signUp('EsEditor');
    viewer = await signUp('EsViewer');
    friend = await signUp('EsFriend');
    second = await signUp('EsSecond');
    stranger = await signUp('EsStranger');
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ groupType: 'FAMILY' })).status).toBe(200);
    const mum = data(await owner.agent.post(`/api/maps/${map.id}/travellers`).send({ name: 'Mum' })).traveller;
    kid = data(await owner.agent.post(`/api/maps/${map.id}/travellers`).send({ name: 'Kid' })).traveller;
    expect((await owner.agent.post(members()).send({ email: coOwner.email, role: 'CO_OWNER', travellerId: mum.id })).status).toBe(201);
    expect((await owner.agent.post(members()).send({ email: editor.email, role: 'EDITOR' })).status).toBe(201);
    expect((await owner.agent.post(members()).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
  });

  it('opens the sharing settings, turns the link on and off, and makes a new link', async () => {
    const sharing = data(await editor.agent.get(`/api/maps/${map.id}/sharing`));
    expect(sharing.owner).toMatchObject({ userId: owner.user.id });
    expect(sharing.members.map((m) => m.role).sort()).toEqual(['CO_OWNER', 'EDITOR', 'VIEWER']);

    const on = await editor.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    expect(on.status).toBe(200);
    expect((await anon().get(`/api/shared/${sharing.shareCode}`)).status).toBe(200);
    expect((await editor.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'RESTRICTED' })).status).toBe(200);
    expect((await anon().get(`/api/shared/${sharing.shareCode}`)).status).toBe(404);

    const reset = await editor.agent.post(`/api/maps/${map.id}/sharing/reset-link`);
    expect(reset.status).toBe(200);
    expect(data(reset).shareCode).not.toBe(sharing.shareCode);
    expect(data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode).toBe(data(reset).shareCode);
  });

  it('adds people as viewers and editors, by account and by email', async () => {
    const added = await editor.agent.post(members()).send({ email: friend.email, role: 'VIEWER' });
    expect(added.status).toBe(201);
    expect(data(added).member).toMatchObject({ userId: friend.user.id, role: 'VIEWER' });
    await vi.waitFor(() => expect(shareEmailTo(friend.email)).toHaveLength(1));
    expect(shareEmailTo(friend.email)[0].context).toMatchObject({ sharerName: 'EsEditor', isInvite: false });

    const asEditor = await editor.agent.post(members()).send({ email: testEmail('es-invite-editor'), role: 'EDITOR' });
    expect(asEditor.status).toBe(201);
    editorInvite = data(asEditor).invite;
    expect(editorInvite.role).toBe('EDITOR');
    const asViewer = await editor.agent.post(members()).send({ email: testEmail('es-invite-viewer'), role: 'VIEWER' });
    expect(asViewer.status).toBe(201);
    viewerInvite = data(asViewer).invite;
    expect((await prisma.shareInvite.findUnique({ where: { id: viewerInvite.id } })).invitedById).toBe(editor.user.id);
  });

  it('changes a viewer to an editor and back', async () => {
    const up = await editor.agent.patch(`${members()}/${friend.user.id}`).send({ role: 'EDITOR' });
    expect(up.status).toBe(200);
    expect(data(up).member.role).toBe('EDITOR');
    const down = await editor.agent.patch(`${members()}/${friend.user.id}`).send({ role: 'VIEWER' });
    expect(down.status).toBe(200);
    expect(data(down).member.role).toBe('VIEWER');
  });

  it('never makes, changes or removes a co-owner, and never removes the owner', async () => {
    // Making a co-owner: an account, an address with none, a viewer, themselves
    const asCoOwner = await editor.agent.post(members()).send({ email: second.email, role: 'CO_OWNER', travellerId: kid.id });
    expect(asCoOwner.status).toBe(403);
    expect(asCoOwner.body.message).toBe(EDITOR_LIMIT);
    expect((await editor.agent.post(members()).send({ email: testEmail('es-co'), role: 'CO_OWNER', travellerId: kid.id })).status).toBe(403);
    expect((await editor.agent.patch(`${members()}/${viewer.user.id}`).send({ role: 'CO_OWNER', travellerId: kid.id })).status).toBe(403);
    expect((await editor.agent.patch(`${members()}/${editor.user.id}`).send({ role: 'CO_OWNER', travellerId: kid.id })).status).toBe(403);

    // Changing or removing the co-owner, re-adding them lower, removing the owner
    const lowered = await editor.agent.patch(`${members()}/${coOwner.user.id}`).send({ role: 'EDITOR' });
    expect(lowered.status).toBe(403);
    expect(lowered.body.message).toBe(EDITOR_LIMIT);
    expect((await editor.agent.patch(`${members()}/${coOwner.user.id}`).send({ role: 'CO_OWNER' })).status).toBe(403);
    expect((await editor.agent.post(members()).send({ email: coOwner.email, role: 'VIEWER' })).status).toBe(403);
    expect((await editor.agent.delete(`${members()}/${coOwner.user.id}`)).status).toBe(403);
    expect((await editor.agent.delete(`${members()}/${owner.user.id}`)).status).toBe(403);
    // The owner already has access
    expect((await editor.agent.post(members()).send({ email: owner.email, role: 'VIEWER' })).status).toBe(400);

    expect(await prisma.mapMember.findUnique({ where: { mapId_userId: { mapId: map.id, userId: coOwner.user.id } } })).toMatchObject({ role: 'CO_OWNER' });
    expect(await prisma.shareInvite.count({ where: { mapId: map.id, role: 'CO_OWNER' } })).toBe(0);
  });

  it("can't cancel a co-owner's invite, or replace it with one of their own", async () => {
    const email = testEmail('es-kid');
    const invited = await owner.agent.post(members()).send({ email, role: 'CO_OWNER', travellerId: kid.id });
    expect(invited.status).toBe(201);
    const invite = data(invited).invite;

    const cancelled = await editor.agent.delete(`/api/maps/${map.id}/invites/${invite.id}`);
    expect(cancelled.status).toBe(403);
    expect(cancelled.body.message).toBe(EDITOR_LIMIT);
    expect((await editor.agent.post(members()).send({ email, role: 'VIEWER' })).status).toBe(403);
    expect(await prisma.shareInvite.findUnique({ where: { id: invite.id } })).toMatchObject({ role: 'CO_OWNER', travellerId: kid.id });

    // The co-owner still can, as before
    expect((await coOwner.agent.delete(`/api/maps/${map.id}/invites/${invite.id}`)).status).toBe(200);
  });

  it('removes viewers and other editors, and cancels their invites', async () => {
    expect((await owner.agent.post(members()).send({ email: second.email, role: 'EDITOR' })).status).toBe(201);
    expect((await editor.agent.delete(`${members()}/${second.user.id}`)).status).toBe(200);
    expect((await second.agent.get(`/api/maps/${map.id}`)).status).toBe(404);
    expect((await editor.agent.delete(`${members()}/${friend.user.id}`)).status).toBe(200);
    expect((await friend.agent.get(`/api/maps/${map.id}`)).status).toBe(404);
    // Someone with no access
    expect((await editor.agent.delete(`${members()}/${stranger.user.id}`)).status).toBe(404);

    expect((await editor.agent.delete(`/api/maps/${map.id}/invites/${viewerInvite.id}`)).status).toBe(200);
    expect((await editor.agent.delete(`/api/maps/${map.id}/invites/${viewerInvite.id}`)).status).toBe(404);
    expect(data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).invites.map((i) => i.id)).toEqual([editorInvite.id]);
  });

  it("can't delete the map, hand it over or make it their main map", async () => {
    expect((await editor.agent.delete(`/api/maps/${map.id}`)).status).toBe(403);
    expect((await editor.agent.post(`/api/maps/${map.id}/transfer`).send({ userId: viewer.user.id })).status).toBe(403);
    expect((await editor.agent.post(`/api/maps/${map.id}/main`)).status).toBe(403);
  });

  it('refuses a viewer every sharing change, and answers no one else at all', async () => {
    const url = `/api/maps/${map.id}`;
    expect((await viewer.agent.get(`${url}/sharing`)).status).toBe(403);
    expect((await viewer.agent.patch(`${url}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(403);
    expect((await viewer.agent.post(`${url}/sharing/reset-link`)).status).toBe(403);
    expect((await viewer.agent.post(members()).send({ email: testEmail('es-by-viewer'), role: 'VIEWER' })).status).toBe(403);
    expect((await viewer.agent.patch(`${members()}/${editor.user.id}`).send({ role: 'VIEWER' })).status).toBe(403);
    expect((await viewer.agent.delete(`${members()}/${editor.user.id}`)).status).toBe(403);
    expect((await viewer.agent.delete(`${url}/invites/${editorInvite.id}`)).status).toBe(403);

    expect((await stranger.agent.get(`${url}/sharing`)).status).toBe(404);
    expect((await stranger.agent.post(members()).send({ email: testEmail('es-by-stranger'), role: 'VIEWER' })).status).toBe(404);
    expect((await stranger.agent.delete(`${url}/invites/${editorInvite.id}`)).status).toBe(404);
    expect(data(await owner.agent.get(`${url}/sharing`))).toMatchObject({ linkAccess: 'RESTRICTED', invites: [expect.objectContaining({ id: editorInvite.id })] });
  });

  it('needs a verified email address for every change, as before', async () => {
    await prisma.user.update({ where: { id: editor.user.id }, data: { emailVerified: false } });
    expect((await editor.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(403);
    expect((await editor.agent.post(members()).send({ email: testEmail('es-unverified'), role: 'VIEWER' })).status).toBe(403);
    expect((await editor.agent.delete(`/api/maps/${map.id}/invites/${editorInvite.id}`)).status).toBe(403);
    // Reading the settings is not a change
    expect((await editor.agent.get(`/api/maps/${map.id}/sharing`)).status).toBe(200);
    await prisma.user.update({ where: { id: editor.user.id }, data: { emailVerified: true } });
  });

  it('leaves the map themselves, as anyone can', async () => {
    expect((await editor.agent.delete(`${members()}/${editor.user.id}`)).status).toBe(200);
    expect((await editor.agent.get(`/api/maps/${map.id}`)).status).toBe(404);
    expect((await viewer.agent.delete(`${members()}/${viewer.user.id}`)).status).toBe(200);
  });
});

describe('the editors cap when an editor shares', () => {
  it('still holds: 5 editors, members and pending invites together, counted with the map locked', async () => {
    const owner = await signUp('CapOwner');
    const editor = await signUp('CapEditor');
    const onlyLooking = await signUp('CapViewer');
    const map = await defaultMapOf(owner.agent);
    const url = `/api/maps/${map.id}/members`;
    expect((await owner.agent.post(url).send({ email: editor.email, role: 'EDITOR' })).status).toBe(201);
    expect((await editor.agent.post(url).send({ email: onlyLooking.email, role: 'VIEWER' })).status).toBe(201);
    // The editor and 3 invites: 4 editors
    for (let i = 0; i < 3; i++) {
      expect((await editor.agent.post(url).send({ email: testEmail(`cap-ed-${i}`), role: 'EDITOR' })).status).toBe(201);
    }
    // Two at the same moment for the last place: one gets it
    const both = await Promise.all(['cap-race-a', 'cap-race-b'].map((label) => editor.agent.post(url).send({ email: testEmail(label), role: 'EDITOR' })));
    expect(both.map((r) => r.status).sort()).toEqual([201, 409]);
    const sixth = await editor.agent.post(url).send({ email: testEmail('cap-ed-sixth'), role: 'EDITOR' });
    expect(sixth.status).toBe(409);
    expect(sixth.body.message).toBe('A map can have up to 5 editors.');
    expect((await editor.agent.patch(`${url}/${onlyLooking.user.id}`).send({ role: 'EDITOR' })).status).toBe(409);
    // Viewers are unlimited
    expect((await editor.agent.post(url).send({ email: testEmail('cap-viewer'), role: 'VIEWER' })).status).toBe(201);
    expect(await prisma.shareInvite.count({ where: { mapId: map.id, role: 'EDITOR' } })).toBe(4);
  });
});

describe("a trip's sharing", () => {
  let owner;
  let mapEditor;
  let tripOnly;
  let guest;
  let trip;

  beforeAll(async () => {
    owner = await signUp('TsOwner');
    mapEditor = await signUp('TsMapEditor');
    tripOnly = await signUp('TsTripEditor');
    guest = await signUp('TsGuest');
    const map = await defaultMapOf(owner.agent);
    trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ startDate: '2020-06-01', endDate: '2020-06-05', title: 'Porto' })).trip;
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: mapEditor.email, role: 'EDITOR' })).status).toBe(201);
    expect((await owner.agent.post(`/api/trips/${trip.id}/members`).send({ email: tripOnly.email, role: 'EDITOR' })).status).toBe(201);
  });

  it('says who manages it: the map’s editors, not someone on the trip alone', async () => {
    expect(data(await owner.agent.get(`/api/trips/${trip.id}`)).trip.canManageSharing).toBe(true);
    expect(data(await mapEditor.agent.get(`/api/trips/${trip.id}`)).trip.canManageSharing).toBe(true);
    expect(data(await tripOnly.agent.get(`/api/trips/${trip.id}`)).trip).toMatchObject({ role: 'EDITOR', canManageSharing: false });
  });

  it("lets the map's editor manage it", async () => {
    const url = `/api/trips/${trip.id}`;
    const sharing = data(await mapEditor.agent.get(`${url}/sharing`));
    expect(sharing.members).toEqual([expect.objectContaining({ userId: tripOnly.user.id, role: 'EDITOR' })]);
    expect((await mapEditor.agent.post(`${url}/members`).send({ email: guest.email, role: 'VIEWER' })).status).toBe(201);
    expect((await mapEditor.agent.patch(`${url}/members/${guest.user.id}`).send({ role: 'EDITOR' })).status).toBe(200);
    expect((await mapEditor.agent.patch(`${url}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    const reset = await mapEditor.agent.post(`${url}/sharing/reset-link`);
    expect(reset.status).toBe(200);
    expect((await anon().get(`/api/shared/${data(reset).shareCode}`)).status).toBe(200);
    const invite = data(await mapEditor.agent.post(`${url}/members`).send({ email: testEmail('ts-invite'), role: 'VIEWER' })).invite;
    expect((await mapEditor.agent.delete(`${url}/invites/${invite.id}`)).status).toBe(200);
    expect((await mapEditor.agent.delete(`${url}/members/${guest.user.id}`)).status).toBe(200);
    // Never the map's owner
    expect((await mapEditor.agent.delete(`${url}/members/${owner.user.id}`)).status).toBe(403);
  });

  it('refuses someone on the trip alone, who can still leave it', async () => {
    const url = `/api/trips/${trip.id}`;
    expect((await tripOnly.agent.get(`${url}/sharing`)).status).toBe(403);
    expect((await tripOnly.agent.post(`${url}/members`).send({ email: guest.email, role: 'VIEWER' })).status).toBe(403);
    expect((await tripOnly.agent.patch(`${url}/sharing`).send({ linkAccess: 'RESTRICTED' })).status).toBe(403);
    expect((await tripOnly.agent.post(`${url}/sharing/reset-link`)).status).toBe(403);
    expect((await tripOnly.agent.delete(`${url}/members/${tripOnly.user.id}`)).status).toBe(200);
    expect((await tripOnly.agent.get(url)).status).toBe(404);
  });
});
