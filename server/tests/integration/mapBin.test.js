// The bin for deleted maps (docs/API.md "Deleting a map"; 14 Dec 2026, the user's wish: "can we do a
// thing where we could restore a deleted map within x amount of days?", "30 days is fine"): a map
// its owner deletes is gone from every list, link and count at once, its files kept; the owner
// restores it, a co-owner keeps it, each co-owner is emailed; after 30 days the daily clean-up
// deletes it for good. Account deletion hands a co-owned map the owner chose to delete to its
// co-owner, still in the bin.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { PASSWORD, anon, cleanUp, data, defaultMapOf, inBucket, prisma, purgeBinnedMap, sentEmails, signUp, uploadPhoto } from './helpers.js';

const { findTripShareCandidates } = await import('../../src/domain/tripShare.js');
const { countCountriesColouredIn } = await import('../../src/domain/community.js');

const CRON_SECRET = 'integration-cron-secret';
const DAY = 24 * 60 * 60 * 1000;
const runCron = () => anon().get('/api/media-services/cron/cleanup-orphans').set('Authorization', `Bearer ${CRON_SECRET}`);
const binnedEmailsTo = (to) => sentEmails().filter((e) => e.to === to && e.template === 'mapBinnedEmail');
const photoKeys = async (photoId) =>
  (await prisma.photoVariant.findMany({ where: { photoId }, include: { media: true } })).map((v) => v.media.key);
const listed = async (agent) => data(await agent.get('/api/maps')).maps.map((m) => m.id);
const bin = async (agent) => data(await agent.get('/api/maps/deleted'));

beforeAll(() => vi.stubEnv('CRON_SECRET', CRON_SECRET));
afterAll(async () => {
  vi.unstubAllEnvs();
  await cleanUp();
});

/** A couple's map (not the owner's main one) with a co-owner, a viewer, a photo, a trip, a link. */
async function coOwnedMap(owner, partner, viewer, name = 'Our travels') {
  const made = await owner.agent.post('/api/maps').send({ name, groupType: 'COUPLE', travellers: [{ name: 'Me' }, { name: 'Partner' }] });
  expect(made.status).toBe(201);
  const map = data(made).map;
  const travellers = data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers;
  const theirs = travellers.find((t) => t.name === 'Partner');
  const added = await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: partner.email, role: 'CO_OWNER', travellerId: theirs.id });
  expect(added.status).toBe(201);
  if (viewer) expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
  expect((await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
  const shareCode = data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode;
  const photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'PT' })).photo;
  expect((await owner.agent.put(`/api/maps/${map.id}/visits/PT`).send({ status: 'VISITED' })).status).toBe(200);
  // Ended on a day no other test's trips end on (the "Welcome home" email's window)
  const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Lisbon', startDate: '2033-03-01', endDate: '2033-03-08' })).trip;
  const show = data(await owner.agent.post(`/api/maps/${map.id}/photo-shows`).send({ photoIds: [photo.id] })).show;
  return { map, shareCode, photo, trip, show };
}

describe('deleting a map puts it in the bin', () => {
  let owner;
  let partner;
  let viewer;
  let stranger;
  let s;

  beforeAll(async () => {
    owner = await signUp('BinOwner');
    partner = await signUp('BinPartner');
    viewer = await signUp('BinViewer');
    stranger = await signUp('BinStranger');
    s = await coOwnedMap(owner, partner, viewer);
  });

  it('is gone from every list, link and count at once, its files kept, for 30 days', async () => {
    const coloured = await countCountriesColouredIn();
    const endedOn = () => findTripShareCandidates({ from: new Date('2033-03-08'), to: new Date('2033-03-08') });
    expect((await endedOn()).map((row) => row.tripId)).toContain(s.trip.id);
    const res = await owner.agent.delete(`/api/maps/${s.map.id}`);
    expect(res.status).toBe(200);
    expect(res.body.data.message).toBe('Map deleted. You can restore it from Your maps for 30 days.');
    const { deletedAt, purgeAt } = res.body.data;
    expect(new Date(purgeAt).getTime() - new Date(deletedAt).getTime()).toBe(30 * DAY);

    for (const who of [owner, partner, viewer]) {
      expect((await who.agent.get(`/api/maps/${s.map.id}`)).status).toBe(404);
      expect(await listed(who.agent)).not.toContain(s.map.id);
      expect((await who.agent.get(`/api/trips/${s.trip.id}`)).status).toBe(404);
      expect((await who.agent.get(`/api/photos/${s.photo.id}`)).status).toBe(404);
    }
    expect((await anon().get(`/api/shared/${s.shareCode}`)).status).toBe(404);
    expect((await anon().get(`/api/show/${s.show.code}`)).status).toBe(404);
    // Nothing is sent for it ("Welcome home"), and it colours nothing in (its one country, PT)
    expect((await endedOn()).map((row) => row.tripId)).not.toContain(s.trip.id);
    expect(await countCountriesColouredIn()).toBe(coloured - 1);

    // The rows and files are all still there
    const row = await prisma.travelMap.findUnique({ where: { id: s.map.id } });
    expect(row.deletedAt).toEqual(new Date(deletedAt));
    expect((await photoKeys(s.photo.id)).every(inBucket)).toBe(true);
  });

  it('emails each co-owner, never anyone else', async () => {
    await vi.waitFor(() => expect(binnedEmailsTo(partner.email)).toHaveLength(1));
    const [email] = binnedEmailsTo(partner.email);
    expect(email.subject).toMatch(/a map you share was deleted$/);
    expect(email.context).toMatchObject({ mapName: 'Our travels', ownerName: 'BinOwner', days: 30, isAccount: false });
    expect(email.context.actionUrl).toMatch(/\/map\?open=maps$/);
    expect(email.context.purgeDay).toMatch(/^\d{1,2} [A-Z][a-z]+ \d{4}$/);
    expect(binnedEmailsTo(viewer.email)).toHaveLength(0);
    expect(binnedEmailsTo(owner.email)).toHaveLength(0);
  });

  it('is listed in the bin for its owner to restore and its co-owner to keep', async () => {
    const own = await bin(owner.agent);
    expect(own.days).toBe(30);
    expect(own.maps).toEqual([
      expect.objectContaining({ id: s.map.id, name: 'Our travels', groupType: 'COUPLE', daysLeft: 30, ownerName: null, canRestore: true, canKeep: false }),
    ]);
    expect((await bin(partner.agent)).maps).toEqual([
      expect.objectContaining({ id: s.map.id, ownerName: 'BinOwner', canRestore: false, canKeep: true }),
    ]);
    expect((await bin(viewer.agent)).maps).toEqual([]);
    expect((await bin(stranger.agent)).maps).toEqual([]);
    expect((await anon().get('/api/maps/deleted')).status).toBe(401);
  });

  it('only its owner restores it and only a co-owner keeps it; anyone else gets nothing', async () => {
    expect((await partner.agent.post(`/api/maps/${s.map.id}/restore`)).status).toBe(403);
    expect((await viewer.agent.post(`/api/maps/${s.map.id}/restore`)).status).toBe(403);
    expect((await stranger.agent.post(`/api/maps/${s.map.id}/restore`)).status).toBe(404);
    expect((await owner.agent.post(`/api/maps/${s.map.id}/keep`)).status).toBe(403);
    expect((await viewer.agent.post(`/api/maps/${s.map.id}/keep`)).status).toBe(403);
    expect((await stranger.agent.post(`/api/maps/${s.map.id}/keep`)).status).toBe(404);
    expect((await owner.agent.post('/api/maps/not-a-map/restore')).status).toBe(404);
    // A map in use isn't in the bin
    const main = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${main.id}/restore`)).status).toBe(404);
  });

  it('comes back whole when its owner restores it', async () => {
    const res = await owner.agent.post(`/api/maps/${s.map.id}/restore`);
    expect(res.status).toBe(200);
    expect(data(res).map).toMatchObject({ id: s.map.id, name: 'Our travels' });
    expect(await listed(owner.agent)).toContain(s.map.id);
    expect(await listed(partner.agent)).toContain(s.map.id);
    expect((await anon().get(`/api/shared/${s.shareCode}`)).status).toBe(200);
    expect((await partner.agent.get(`/api/photos/${s.photo.id}`)).status).toBe(200);
    expect((await bin(owner.agent)).maps).toEqual([]);
    expect((await owner.agent.post(`/api/maps/${s.map.id}/restore`)).status).toBe(404);
  });

  it('becomes the co-owner’s when they keep it, the owner off it', async () => {
    expect((await owner.agent.delete(`/api/maps/${s.map.id}`)).status).toBe(200);
    const res = await partner.agent.post(`/api/maps/${s.map.id}/keep`);
    expect(res.status).toBe(200);
    expect(data(res).map).toMatchObject({ id: s.map.id });
    const row = await prisma.travelMap.findUnique({ where: { id: s.map.id } });
    expect(row).toMatchObject({ ownerId: partner.user.id, deletedAt: null, isDefault: false });
    expect(await listed(partner.agent)).toContain(s.map.id);
    expect((await owner.agent.get(`/api/maps/${s.map.id}`)).status).toBe(404);
    // The photo stays (its uploader is still the old owner)
    expect((await partner.agent.get(`/api/photos/${s.photo.id}`)).status).toBe(200);
    expect((await bin(partner.agent)).maps).toEqual([]);
  });
});

describe('the bin and map slots', () => {
  it('frees the map’s slot; restoring needs one again (402), unless the map is in a transfer’s grace', async () => {
    const owner = await signUp('BinSlots');
    const make = (name) => owner.agent.post('/api/maps').send({ name, groupType: 'SOLO', travellers: [{ name: 'Me' }] });
    // The main map and two more: every free map in use
    const first = data(await make('First')).map;
    expect((await make('Second')).status).toBe(201);
    expect((await make('Third')).status).toBe(402);

    expect((await owner.agent.delete(`/api/maps/${first.id}`)).status).toBe(200);
    const third = await make('Third');
    expect(third.status).toBe(201);

    const refused = await owner.agent.post(`/api/maps/${first.id}/restore`);
    expect(refused.status).toBe(402);
    expect(refused.body).toMatchObject({ limit: 'extraMap', used: 3, max: 3 });

    // In grace (a map handed over in the bin when its owner left), it comes back all the same
    await prisma.travelMap.update({ where: { id: first.id }, data: { graceUntil: new Date(Date.now() + 10 * DAY) } });
    expect((await owner.agent.post(`/api/maps/${first.id}/restore`)).status).toBe(200);
  });

  it('never takes the main map, by the database’s own check too', async () => {
    const owner = await signUp('BinMain');
    const main = await defaultMapOf(owner.agent);
    expect((await owner.agent.delete(`/api/maps/${main.id}`)).status).toBe(409);
    await expect(prisma.travelMap.update({ where: { id: main.id }, data: { deletedAt: new Date() } })).rejects.toThrow();
  });

  it('needs a verified address to restore or keep', async () => {
    const unverified = await signUp('BinUnverified', { verified: false });
    expect((await unverified.agent.post('/api/maps/00000000-0000-4000-8000-000000000000/restore')).status).toBe(403);
    expect((await unverified.agent.post('/api/maps/00000000-0000-4000-8000-000000000000/keep')).status).toBe(403);
  });
});

describe('the daily clean-up', () => {
  it('deletes maps past their 30 days with their files, and leaves the rest', async () => {
    const owner = await signUp('BinPurge');
    const make = async (name) => data(await owner.agent.post('/api/maps').send({ name, groupType: 'SOLO', travellers: [{ name: 'Me' }] })).map;
    const old = await make('Old');
    const recent = await make('Recent');
    const photo = data(await uploadPhoto(owner.agent, old.id, { countryCode: 'GR' })).photo;
    const keys = await photoKeys(photo.id);
    for (const map of [old, recent]) expect((await owner.agent.delete(`/api/maps/${map.id}`)).status).toBe(200);
    await prisma.travelMap.update({ where: { id: old.id }, data: { deletedAt: new Date(Date.now() - 31 * DAY) } });
    await prisma.travelMap.update({ where: { id: recent.id }, data: { deletedAt: new Date(Date.now() - 29 * DAY) } });

    const res = await runCron();
    expect(res.status).toBe(200);
    expect(res.body.data.binnedMapsDeleted).toBeGreaterThanOrEqual(1);
    expect(await prisma.travelMap.findUnique({ where: { id: old.id } })).toBeNull();
    expect(await prisma.photo.findUnique({ where: { id: photo.id } })).toBeNull();
    expect(keys.some(inBucket)).toBe(false);
    expect(await prisma.travelMap.findUnique({ where: { id: recent.id } })).not.toBeNull();
    expect((await bin(owner.agent)).maps).toEqual([expect.objectContaining({ id: recent.id, daysLeft: 1 })]);
  });

  it('purges only what’s past its days (the helper the other tests use)', async () => {
    const owner = await signUp('BinHelper');
    const map = data(await owner.agent.post('/api/maps').send({ name: 'Gone', groupType: 'SOLO', travellers: [{ name: 'Me' }] })).map;
    expect((await owner.agent.delete(`/api/maps/${map.id}`)).status).toBe(200);
    expect((await purgeBinnedMap(map.id)).count).toBeGreaterThanOrEqual(1);
    expect(await prisma.travelMap.findUnique({ where: { id: map.id } })).toBeNull();
  });
});

describe('deleting the account', () => {
  it('hands a co-owned map it chose to delete to the co-owner, in the bin, and tells them', async () => {
    const owner = await signUp('BinLeaver');
    const partner = await signUp('BinHeir');
    const s = await coOwnedMap(owner, partner, null, 'Our old map');
    const main = await defaultMapOf(owner.agent);
    expect(
      (await owner.agent.put('/api/users/leaving-plan').send({ maps: [{ mapId: main.id, action: 'DELETE' }, { mapId: s.map.id, action: 'DELETE' }] })).status,
    ).toBe(200);
    expect((await owner.agent.post('/api/auth/delete-user').send({ password: PASSWORD })).status).toBe(200);

    const row = await prisma.travelMap.findUnique({ where: { id: s.map.id } });
    expect(row.ownerId).toBe(partner.user.id);
    expect(row.deletedAt).not.toBeNull();
    // The leaver's photo on it is the new owner's
    expect(await prisma.photo.findUnique({ where: { id: s.photo.id } })).toMatchObject({ uploaderId: partner.user.id });
    await vi.waitFor(() => expect(binnedEmailsTo(partner.email)).toHaveLength(1));
    expect(binnedEmailsTo(partner.email)[0].context).toMatchObject({ mapName: 'Our old map', ownerName: 'BinLeaver', isAccount: true });

    expect((await bin(partner.agent)).maps).toEqual([expect.objectContaining({ id: s.map.id, canRestore: true, canKeep: false, ownerName: null })]);
    expect((await partner.agent.post(`/api/maps/${s.map.id}/restore`)).status).toBe(200);
    expect(await listed(partner.agent)).toContain(s.map.id);
  });

  it('hands its maps already in the bin to their co-owner, keeping their days, and deletes the others', async () => {
    const owner = await signUp('BinLeaver2');
    const partner = await signUp('BinHeir2');
    const shared = await coOwnedMap(owner, partner, null, 'Shared, binned');
    const alone = data(await owner.agent.post('/api/maps').send({ name: 'Alone, binned', groupType: 'SOLO', travellers: [{ name: 'Me' }] })).map;
    for (const map of [shared.map, alone]) expect((await owner.agent.delete(`/api/maps/${map.id}`)).status).toBe(200);
    const deletedAt = new Date(Date.now() - 10 * DAY);
    await prisma.travelMap.update({ where: { id: shared.map.id }, data: { deletedAt } });

    expect((await owner.agent.post('/api/auth/delete-user').send({ password: PASSWORD })).status).toBe(200);
    expect(await prisma.travelMap.findUnique({ where: { id: alone.id } })).toBeNull();
    expect(await prisma.travelMap.findUnique({ where: { id: shared.map.id } })).toMatchObject({ ownerId: partner.user.id, deletedAt });
    expect((await bin(partner.agent)).maps).toEqual([expect.objectContaining({ id: shared.map.id, daysLeft: 20, canRestore: true })]);
    // Told twice: once when the map was deleted, once when it became theirs
    await vi.waitFor(() => expect(binnedEmailsTo(partner.email)).toHaveLength(2));
    expect(binnedEmailsTo(partner.email).map((e) => e.context.isAccount)).toEqual([false, true]);
  });
});
