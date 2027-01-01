// "Download my data" (docs/API.md, "Your data"): the account, each map you own, its photos
// with links to their best copies, and your photos on other people's maps. Your own data
// only: someone else's map is a 404.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { ORIGINAL_SIZES, anon, cleanUp, data, defaultMapOf, givePlan, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

describe('data export', () => {
  let owner;
  let friend;
  let map;
  let friendsMap;
  let trip;
  const ids = {};

  beforeAll(async () => {
    owner = await signUp('ExportOwner');
    friend = await signUp('ExportFriend');
    await givePlan(owner.user.id, { plan: 'REGULAR' });
    map = await defaultMapOf(owner.agent);
    friendsMap = await defaultMapOf(friend.agent);
    await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: friend.email, role: 'EDITOR' });
    await friend.agent.post(`/api/maps/${friendsMap.id}/members`).send({ email: owner.email, role: 'EDITOR' });

    await owner.agent.put(`/api/maps/${map.id}/visits/PT`).send({ status: 'VISITED', notes: 'Pastéis de nata' });
    trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ startDate: '2019-04-10', endDate: '2019-04-12', title: 'Lisbon' })).trip;
    await owner.agent.post(`/api/trips/${trip.id}/stops`).send({ countryCode: 'PT', placeName: 'Alfama' });
    await owner.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', title: 'Tram 28', countryCode: 'PT' });
    await owner.agent.post(`/api/maps/${map.id}/goals`).send({ kind: 'COUNTRY_COUNT', target: 10 });

    // Business keeps originals; one with a position, one on the trip; the friend adds one
    ids.located = data(await uploadPhoto(owner.agent, map.id, { sizes: ORIGINAL_SIZES, latitude: 38.7139, longitude: -9.1394, countryCode: 'PT' })).photo.id;
    ids.onTrip = data(await uploadPhoto(owner.agent, map.id, { sizes: ORIGINAL_SIZES, countryCode: 'PT', tripId: trip.id })).photo.id;
    ids.byFriend = data(await uploadPhoto(friend.agent, map.id, { countryCode: 'PT', sizes: ORIGINAL_SIZES })).photo.id;
    // ...and the owner adds one to the friend's (Economy) map
    ids.elsewhere = data(await uploadPhoto(owner.agent, friendsMap.id, { countryCode: 'JP', caption: 'Shibuya' })).photo.id;
  });

  it('gives the account, its plan, and the maps and trips it’s on, never cached', async () => {
    const res = await owner.agent.get('/api/users/export');
    expect(res.status).toBe(200);
    expect(res.headers['cache-control']).toBe('no-store');
    const file = data(res);
    expect(file).toMatchObject({
      format: 'my-planet-view-data',
      version: 1,
      account: { name: 'ExportOwner', email: owner.email, emailVerified: true },
      plan: { inForce: { id: 'REGULAR', name: 'Business', from: 'STRIPE' }, subscription: { plan: 'REGULAR', status: 'active' } },
      mapsYouOwn: [{ id: map.id, name: 'My map', isDefault: true }],
      mapsSharedWithYou: [{ id: friendsMap.id, owner: 'ExportFriend', role: 'EDITOR' }],
      photosOnOtherMaps: 1,
    });
    expect(Date.parse(file.linksWorkUntil) - Date.parse(file.exportedAt)).toBe(7 * 86400000);
  });

  it('gives a map you own with its countries, trips, moments, goals and people', async () => {
    const res = await owner.agent.get(`/api/users/export/maps/${map.id}`);
    expect(res.status).toBe(200);
    const exported = data(res).map;
    expect(exported).toMatchObject({ id: map.id, name: 'My map', photoCount: 3 });
    expect(exported.countries).toEqual([expect.objectContaining({ countryCode: 'PT', status: 'VISITED', notes: 'Pastéis de nata' })]);
    expect(exported.trips).toEqual([
      expect.objectContaining({ id: trip.id, title: 'Lisbon', stops: [expect.objectContaining({ countryCode: 'PT', placeName: 'Alfama' })] }),
    ]);
    expect(exported.moments).toEqual([expect.objectContaining({ title: 'Tram 28', countryCode: 'PT' })]);
    expect(exported.goals).toEqual([expect.objectContaining({ kind: 'COUNTRY_COUNT', target: 10 })]);
    expect(exported.sharedWith).toEqual([expect.objectContaining({ name: 'ExportFriend', role: 'EDITOR' })]);
    expect(exported.travellers.length).toBeGreaterThan(0);
  });

  it('gives its photos, newest first, each with a week-long link to its original', async () => {
    const res = await owner.agent.get(`/api/users/export/maps/${map.id}/photos`);
    expect(res.status).toBe(200);
    const { photos, nextCursor } = data(res);
    expect(nextCursor).toBeNull();
    expect(photos.map((p) => p.id)).toEqual([ids.byFriend, ids.onTrip, ids.located]);
    const located = photos.find((p) => p.id === ids.located);
    expect(located).toMatchObject({ kind: 'PHOTO', countryCode: 'PT', latitude: 38.7139, longitude: -9.1394, uploadedByYou: true });
    expect(located.file).toMatchObject({ copy: 'ORIGINAL', contentType: expect.stringMatching(/^image\//) });
    expect(located.file.url).toContain('X-Amz-Expires=604800');
    expect(decodeURIComponent(located.file.url)).toMatch(/attachment; filename="photo-2026-06-01-[0-9a-f]{8}\.(jpg|png|webp)"/);
    expect(photos.find((p) => p.id === ids.onTrip).tripId).toBe(trip.id);
    expect(photos.find((p) => p.id === ids.byFriend)).toMatchObject({ uploadedByYou: false, uploadedBy: 'ExportFriend' });
  });

  it('gives your photos on other people’s maps, with whose map they’re on', async () => {
    const res = await owner.agent.get('/api/users/export/uploads');
    expect(res.status).toBe(200);
    const { photos } = data(res);
    expect(photos).toEqual([expect.objectContaining({ id: ids.elsewhere, caption: 'Shibuya', mapId: friendsMap.id, mapOwner: 'ExportFriend' })]);
    // An Economy map keeps the print copy
    expect(photos[0].file.copy).toBe('PRINT');
  });

  it('gives nobody else’s map: an editor, a stranger and a bad id all get 404', async () => {
    const stranger = await signUp('ExportStranger');
    for (const agent of [friend.agent, stranger.agent]) {
      expect((await agent.get(`/api/users/export/maps/${map.id}`)).status).toBe(404);
      expect((await agent.get(`/api/users/export/maps/${map.id}/photos`)).status).toBe(404);
    }
    expect((await owner.agent.get('/api/users/export/maps/not-a-map')).status).toBe(404);
    expect((await owner.agent.get(`/api/users/export/maps/${map.id}/photos?cursor=nonsense`)).status).toBe(400);
    expect((await anon().get('/api/users/export')).status).toBe(401);
  });

  // 19 Nov 2026, the user's decision: taken off a map, you no longer get the photos you'd added there
  it('leaves out photos on a map you’ve been taken off', async () => {
    expect((await friend.agent.delete(`/api/maps/${friendsMap.id}/members/${owner.user.id}`)).status).toBe(200);
    expect(data(await owner.agent.get('/api/users/export/uploads')).photos).toEqual([]);
    expect(data(await owner.agent.get('/api/users/export')).photosOnOtherMaps).toBe(0);
  });
});

// 2 Jan 2027, the browser test run's finding 45: a map deleted minutes before was in the file like
// any other; now whatever is on a map in the bin says when it was deleted and when it goes for good
describe('data export: maps in the bin', () => {
  const DAYS_MS = 30 * 24 * 60 * 60 * 1000;
  let me;
  let them;
  let mine;
  let old;
  let theirs;
  let theirTrips;
  let trip;
  let photoId;

  beforeAll(async () => {
    me = await signUp('ExportBinMe');
    them = await signUp('ExportBinThem');
    const newMap = async (who, name) => data(await who.agent.post('/api/maps').send({ name, groupType: 'SOLO', travellers: [{ name: 'Me' }] })).map;
    mine = await defaultMapOf(me.agent);
    old = await newMap(me, 'Old map');
    // Their map shared with me (a photo of mine on it), and a trip on another shared with me alone
    theirs = await newMap(them, 'Their map');
    expect((await them.agent.post(`/api/maps/${theirs.id}/members`).send({ email: me.email, role: 'EDITOR' })).status).toBe(201);
    photoId = data(await uploadPhoto(me.agent, theirs.id, { countryCode: 'IT' })).photo.id;
    theirTrips = await newMap(them, 'Their trips');
    trip = data(await them.agent.post(`/api/maps/${theirTrips.id}/trips`).send({ title: 'Rome', startDate: '2020-05-01', endDate: '2020-05-03' })).trip;
    expect((await them.agent.post(`/api/trips/${trip.id}/members`).send({ email: me.email, role: 'VIEWER' })).status).toBe(201);
    for (const [who, map] of [[me, old], [them, theirs], [them, theirTrips]]) expect((await who.agent.delete(`/api/maps/${map.id}`)).status).toBe(200);
  });

  const goesIn30Days = (entry, deletedKey = 'deletedAt') => expect(Date.parse(entry.goesForGoodAt) - Date.parse(entry[deletedKey])).toBe(DAYS_MS);

  it('marks a map you own in the bin with its days, and a live one not at all', async () => {
    const file = data(await me.agent.get('/api/users/export'));
    const live = file.mapsYouOwn.find((m) => m.id === mine.id);
    const binned = file.mapsYouOwn.find((m) => m.id === old.id);
    expect(live).not.toHaveProperty('deletedAt');
    expect(live).not.toHaveProperty('binNote');
    expect(binned).toMatchObject({ name: 'Old map', deletedAt: expect.any(String), binNote: expect.stringMatching(/^Deleted on \d{1,2} [A-Z][a-z]{2} \d{4} and in the bin\. It goes for good on .*Your maps/) });
    goesIn30Days(binned);

    const exported = data(await me.agent.get(`/api/users/export/maps/${old.id}`)).map;
    expect(exported).toMatchObject({ id: old.id, deletedAt: binned.deletedAt, goesForGoodAt: binned.goesForGoodAt, binNote: binned.binNote });
    expect(data(await me.agent.get(`/api/users/export/maps/${mine.id}`)).map).not.toHaveProperty('binNote');
  });

  it('marks the map, the trip and your photo on the other person’s maps in the bin', async () => {
    const file = data(await me.agent.get('/api/users/export'));
    const shared = file.mapsSharedWithYou.find((m) => m.id === theirs.id);
    expect(shared).toMatchObject({ role: 'EDITOR', binNote: expect.stringMatching(/^Deleted by its owner on .* unless they restore it before then\.$/) });
    goesIn30Days(shared);
    const sharedTrip = file.tripsSharedWithYou.find((t) => t.id === trip.id);
    expect(sharedTrip).toMatchObject({ title: 'Rome', binNote: expect.stringContaining('The trip goes for good with it') });
    goesIn30Days(sharedTrip, 'mapDeletedAt');

    const { photos } = data(await me.agent.get('/api/users/export/uploads'));
    const photo = photos.find((p) => p.id === photoId);
    expect(photo).toMatchObject({ mapId: theirs.id, binNote: expect.stringContaining('The photo goes for good with it') });
    goesIn30Days(photo, 'mapDeletedAt');
  });
});
