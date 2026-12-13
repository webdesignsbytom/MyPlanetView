// A traveller's own home and a passport photo uploaded for them alone (11 Dec 2026, the user's
// report and wish: the passport's Home was the map's, else the owner's birthplace, the same for
// everyone; and "i should also be allowed to upload one", not only one of the map's photos).
// docs/API.md "Passport".
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, deleteMapForGood, defaultMapOf, inBucket, prisma, signUp, uploadPhoto } from './helpers.js';

const { deleteOrphanUploads } = await import('../../src/services/s3/mediaService.js');

const uploaders = [];
afterAll(async () => {
  // The pictures' rows lose their owner with the account (SET NULL), so they go first
  await prisma.mediaItem.deleteMany({ where: { resource: 'portrait', ownerId: { in: uploaders } } });
  await cleanUp();
});

const PICTURE = { contentType: 'image/webp', bytes: 180_000 };
const fakeR2 = () => globalThis.__fakeR2;

describe('a traveller’s home and uploaded passport photo', () => {
  let owner;
  let editor;
  let viewer;
  let stranger;
  let map;
  let tom;
  let gigie;

  const passportOf = async (agent = owner.agent) => data(await agent.get(`/api/maps/${map.id}/passport`)).passport;
  const shownOf = async (id, agent) => (await passportOf(agent)).travellers.find((t) => t.id === id);
  const update = (body, { agent = owner.agent, id = tom.id } = {}) => agent.patch(`/api/maps/${map.id}/travellers/${id}/passport`).send(body);
  const presign = (file = PICTURE, { agent = owner.agent, mapId = map.id, id = tom.id } = {}) =>
    agent.post(`/api/maps/${mapId}/travellers/${id}/passport/photo/presign`).send(file);
  const pictureRow = (id) => prisma.traveller.findUnique({ where: { id }, select: { portraitPictureId: true, portraitPhotoId: true, portraitPicture: { select: { key: true } } } });

  /** The browser's upload: presign, "PUT" into the fake bucket, save with a crop. -> the save's response, with `key` */
  async function uploadPortrait({ agent = owner.agent, id = tom.id, put = PICTURE, crop = { focusX: 0.4, focusY: 0.3, zoom: 1.5 } } = {}) {
    const presigned = await presign(PICTURE, { agent, id });
    expect(presigned.status).toBe(200);
    const { key } = data(presigned);
    if (put) fakeR2().set(key, { bytes: put.bytes, contentType: put.contentType });
    const res = await update({ photo: { key, ...crop } }, { agent, id });
    res.key = key;
    return res;
  }

  beforeAll(async () => {
    [owner, editor, viewer, stranger] = await Promise.all(['HomeOwner', 'HomeEditor', 'HomeViewer', 'HomeStranger'].map((n) => signUp(n)));
    uploaders.push(owner.user.id, editor.user.id, stranger.user.id);
    const made = await owner.agent.post('/api/maps').send({ name: 'Tom & Gigie', groupType: 'COUPLE', travellers: [{ name: 'Tom' }, { name: 'Gigie' }] });
    expect(made.status).toBe(201);
    map = data(made).map;
    [tom, gigie] = map.travellers;
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: editor.email, role: 'EDITOR' })).status).toBe(201);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
  });

  describe('home', () => {
    const setTraveller = (id, body, agent = owner.agent) => agent.patch(`/api/maps/${map.id}/travellers/${id}`).send(body);

    it('is each traveller’s own: a birthplace sets nobody’s home, and one traveller’s leaves the other’s alone', async () => {
      expect(data(await setTraveller(tom.id, { birthCountryCode: 'AF' })).traveller).toMatchObject({ birthCountryCode: 'AF', homeCountryCode: null });
      expect(await shownOf(tom.id)).toMatchObject({ birthCountryCode: 'AF', homeCountryCode: null });
      expect((await shownOf(gigie.id)).homeCountryCode).toBeNull();

      expect(data(await setTraveller(tom.id, { homeCountryCode: 'GB' })).traveller.homeCountryCode).toBe('GB');
      expect((await shownOf(tom.id)).homeCountryCode).toBe('GB');
      expect((await shownOf(gigie.id)).homeCountryCode).toBeNull();
      expect(data(await setTraveller(gigie.id, { homeCountryCode: 'PH' })).traveller.homeCountryCode).toBe('PH');
      expect((await shownOf(tom.id)).homeCountryCode).toBe('GB');
      // Everyone who can open the passport sees it, and the map's reply carries it
      expect((await shownOf(gigie.id, viewer.agent)).homeCountryCode).toBe('PH');
      const travellers = data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers;
      expect(travellers.map((t) => t.homeCountryCode)).toEqual(['GB', 'PH']);
    });

    it('is a country or Antarctica, never a pole; a UK nation is the UK; it marks no visit', async () => {
      expect((await setTraveller(gigie.id, { homeCountryCode: 'ZZ' })).status).toBe(400);
      expect((await setTraveller(gigie.id, { homeCountryCode: 'XN' })).status).toBe(400);
      expect((await setTraveller(gigie.id, { homeCountryCode: 'IE' }, viewer.agent)).status).toBe(403);
      expect(data(await setTraveller(gigie.id, { homeCountryCode: 'AQ' })).traveller.homeCountryCode).toBe('AQ');
      expect(data(await setTraveller(gigie.id, { homeCountryCode: 'XC' })).traveller.homeCountryCode).toBe('GB');
      const visited = data(await owner.agent.get(`/api/maps/${map.id}`)).map.visits.map((v) => v.countryCode);
      // The birthplace is marked visited, as before; a home isn't
      expect(visited).toContain('AF');
      expect(visited).not.toContain('PH');
      expect(visited).not.toContain('AQ');
      // Changing anything else keeps it; null or "" clears it
      await setTraveller(gigie.id, { favouriteCountryCode: 'IT' });
      expect((await shownOf(gigie.id)).homeCountryCode).toBe('GB');
      expect(data(await setTraveller(gigie.id, { homeCountryCode: '' })).traveller.homeCountryCode).toBeNull();
      expect(data(await setTraveller(gigie.id, { homeCountryCode: 'PH' })).traveller.homeCountryCode).toBe('PH');
    });

    it('is the statistics’ home before the owner’s birthplace, after the map’s own', async () => {
      // The owner's traveller (Tom, linked to the owner) lives in the UK, born in Afghanistan
      await prisma.traveller.update({ where: { id: tom.id }, data: { userId: owner.user.id } });
      expect(data(await owner.agent.get(`/api/maps/${map.id}`)).map.stats.homeCountryCode).toBe('GB');
      expect((await passportOf()).map.homeCountryCode).toBe('GB');
      expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ homeCountryCode: 'FR' })).status).toBe(200);
      expect(data(await owner.agent.get(`/api/maps/${map.id}`)).map.stats.homeCountryCode).toBe('FR');
      // The map's home never shows as a traveller's
      expect((await shownOf(tom.id)).homeCountryCode).toBe('GB');
      expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ homeCountryCode: null })).status).toBe(200);
    });

    it('comes with the owner’s data', async () => {
      const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
      expect(exported.travellers.map((t) => t.homeCountryCode)).toEqual(['GB', 'PH']);
    });
  });

  describe('an uploaded passport photo', () => {
    it('is presigned for the map’s editors, a web image of 5 MB at most', async () => {
      const res = await presign();
      expect(res.status).toBe(200);
      expect(data(res).key).toMatch(new RegExp(`^myplanetview/portraits/${map.id}/face-[A-Za-z0-9]+\\.webp$`));
      expect(data(res).upload).toMatchObject({ method: 'PUT', bytes: PICTURE.bytes });
      expect((await presign(PICTURE, { agent: editor.agent })).status).toBe(200);
      expect((await presign(PICTURE, { agent: viewer.agent })).status).toBe(403);
      expect((await presign(PICTURE, { agent: stranger.agent })).status).toBe(404);
      expect((await presign(PICTURE, { id: '00000000-0000-4000-8000-000000000000' })).status).toBe(404);
      expect((await presign({ contentType: 'image/svg+xml', bytes: 100 })).status).toBe(400);
      expect((await presign({ contentType: 'image/jpeg', bytes: 0 })).status).toBe(400);
      expect((await presign({ contentType: 'image/jpeg', bytes: 6 * 1024 * 1024 })).status).toBe(413);
      const unverified = await signUp('HomeUnverified', { verified: false });
      const own = await defaultMapOf(unverified.agent);
      const ownTraveller = data(await unverified.agent.get(`/api/maps/${own.id}`)).map.travellers[0];
      expect((await presign(PICTURE, { agent: unverified.agent, mapId: own.id, id: ownTraveller.id })).status).toBe(403);
    });

    it('is saved with its crop, kept apart from the map’s photos, and everyone who opens the passport sees it', async () => {
      const res = await uploadPortrait({ agent: editor.agent });
      expect(res.status).toBe(200);
      expect(data(res).traveller.photo).toMatchObject({ source: 'UPLOAD', photoId: null, focusX: 0.4, focusY: 0.3, zoom: 1.5 });
      expect(data(res).traveller.photo.url).toContain('portraits');
      expect(inBucket(res.key)).toBe(true);
      expect((await pictureRow(tom.id)).portraitPicture.key).toBe(res.key);
      // Not one of the map's photos
      expect(data(await owner.agent.get(`/api/maps/${map.id}/photos`)).photos).toEqual([]);
      expect((await shownOf(tom.id, viewer.agent)).photo.source).toBe('UPLOAD');
      await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
      const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
      const shared = data(await anon().get(`/api/shared/${shareCode}/passport`)).passport;
      expect(shared.travellers.find((t) => t.id === tom.id).photo).toMatchObject({ source: 'UPLOAD' });
    });

    it('is placed again in its box with `current`, which a traveller with no photo can’t be', async () => {
      const res = await update({ photo: { current: true, focusX: 0.6, focusY: 0.5, zoom: 2 } });
      expect(res.status).toBe(200);
      expect(data(res).traveller.photo).toMatchObject({ source: 'UPLOAD', focusX: 0.6, zoom: 2 });
      const none = await update({ photo: { current: true } }, { id: gigie.id });
      expect(none.status).toBe(400);
      expect(none.body.message).toBe('This traveller has no passport photo to move. Choose one first.');
      expect((await update({ photo: { current: true, key: 'x' } })).status).toBe(400);
    });

    it('replaced by a new one, deletes the old file', async () => {
      const before = (await pictureRow(tom.id)).portraitPicture.key;
      const res = await uploadPortrait();
      expect(res.status).toBe(200);
      expect(inBucket(res.key)).toBe(true);
      expect(inBucket(before)).toBe(false);
      expect(await prisma.mediaItem.findUnique({ where: { key: before } })).toBeNull();
    });

    it('refuses an upload that isn’t the caller’s, this map’s, unused, in time, or what was presigned', async () => {
      // Someone else's upload (the editor's, saved by the owner)
      const theirs = data(await presign(PICTURE, { agent: editor.agent }));
      fakeR2().set(theirs.key, PICTURE);
      expect((await update({ photo: { key: theirs.key } })).status).toBe(400);
      // Another map's folder
      expect((await update({ photo: { key: 'myplanetview/portraits/another/face-abc.webp' } })).status).toBe(400);
      // One a traveller already uses
      const used = (await pictureRow(tom.id)).portraitPicture.key;
      expect((await update({ photo: { key: used } }, { id: gigie.id })).status).toBe(400);
      // Not in the bucket, or the wrong type there (deleted)
      expect((await uploadPortrait({ id: gigie.id, put: null })).status).toBe(400);
      const wrong = await uploadPortrait({ id: gigie.id, put: { contentType: 'text/html', bytes: 100 } });
      expect(wrong.status).toBe(400);
      expect(inBucket(wrong.key)).toBe(false);
      // Too late
      const late = data(await presign(PICTURE, { id: gigie.id }));
      fakeR2().set(late.key, PICTURE);
      await prisma.mediaItem.update({ where: { key: late.key }, data: { createdAt: new Date(Date.now() - 60 * 60 * 1000) } });
      const expired = await update({ photo: { key: late.key } }, { id: gigie.id });
      expect(expired.status).toBe(400);
      expect(expired.body.message).toBe('That upload took too long. Please choose the photo again.');
      expect((await pictureRow(gigie.id)).portraitPictureId).toBeNull();
    });

    it('the daily clean-up keeps one in use, and removes an unsaved one', async () => {
      const used = (await pictureRow(tom.id)).portraitPicture.key;
      const unsaved = data(await presign());
      fakeR2().set(unsaved.key, PICTURE);
      await prisma.mediaItem.updateMany({ where: { key: { in: [used, unsaved.key] } }, data: { createdAt: new Date(Date.now() - 26 * 60 * 60 * 1000) } });
      expect((await deleteOrphanUploads()).complete).toBe(true);
      expect(inBucket(used)).toBe(true);
      expect(inBucket(unsaved.key)).toBe(false);
    });

    it('comes with the owner’s data as uploaded', async () => {
      const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
      expect(exported.travellers.find((t) => t.id === tom.id).passportPhoto).toMatchObject({ photoId: null, uploaded: true, zoom: 1.5 });
    });

    it('gives way to one of the map’s photos, whose choice deletes it', async () => {
      const key = (await pictureRow(tom.id)).portraitPicture.key;
      const photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })).photo;
      const res = await update({ photo: { photoId: photo.id } });
      expect(res.status).toBe(200);
      expect(data(res).traveller.photo).toMatchObject({ source: 'MAP', photoId: photo.id });
      expect(await pictureRow(tom.id)).toMatchObject({ portraitPictureId: null, portraitPhotoId: photo.id });
      expect(inBucket(key)).toBe(false);
    });

    it('is taken off with null, its file deleted', async () => {
      const res = await uploadPortrait({ id: gigie.id });
      expect(res.status).toBe(200);
      expect((await update({ photo: null }, { id: gigie.id })).status).toBe(200);
      expect(await pictureRow(gigie.id)).toMatchObject({ portraitPictureId: null, portraitPhotoId: null });
      expect(inBucket(res.key)).toBe(false);
    });

    it('goes with its traveller, and with the map', async () => {
      // A third map's traveller, deleted
      const family = data(await owner.agent.post('/api/maps').send({ name: 'Family', groupType: 'FAMILY', travellers: [{ name: 'Mum' }, { name: 'Kid' }] })).map;
      const [mum, kid] = family.travellers;
      const save = async (id) => {
        const presigned = data(await presign(PICTURE, { mapId: family.id, id }));
        fakeR2().set(presigned.key, PICTURE);
        expect((await owner.agent.patch(`/api/maps/${family.id}/travellers/${id}/passport`).send({ photo: { key: presigned.key } })).status).toBe(200);
        return presigned.key;
      };
      const kidKey = await save(kid.id);
      expect((await owner.agent.delete(`/api/maps/${family.id}/travellers/${kid.id}`)).status).toBe(200);
      expect(inBucket(kidKey)).toBe(false);
      expect(await prisma.mediaItem.findUnique({ where: { key: kidKey } })).toBeNull();

      const mumKey = await save(mum.id);
      expect((await deleteMapForGood(owner.agent, family.id)).status).toBe(200);
      expect(inBucket(mumKey)).toBe(false);
      expect(await prisma.mediaItem.findUnique({ where: { key: mumKey } })).toBeNull();
    });

    it('is one or the other with a map photo, with its crop, by the database’s own check too', async () => {
      const presigned = data(await presign(PICTURE, { id: gigie.id }));
      const item = await prisma.mediaItem.findUnique({ where: { key: presigned.key }, select: { id: true } });
      const photo = await prisma.photo.findFirst({ where: { mapId: map.id }, select: { id: true } });
      await expect(
        prisma.traveller.update({ where: { id: gigie.id }, data: { portraitPictureId: item.id, portraitPhotoId: photo.id, portraitFocusX: 0.5, portraitFocusY: 0.5, portraitZoom: 1 } }),
      ).rejects.toThrow();
      await expect(prisma.traveller.update({ where: { id: gigie.id }, data: { portraitPictureId: item.id } })).rejects.toThrow();
    });
  });
});
