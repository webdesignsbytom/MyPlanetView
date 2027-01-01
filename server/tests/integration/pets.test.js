// Pets on the passport (1 Jan 2027, the user's wish: "Add a pet to the passport"): a page of their
// own in the map's passport, up to 5 a map on every plan, added by the map's editors (verified),
// with a passport photo as a traveller's. docs/API.md "Passport".
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { PASSWORD, anon, cleanUp, data, deleteMapForGood, defaultMapOf, inBucket, prisma, signUp, uploadPhoto } from './helpers.js';

const { deleteOrphanUploads } = await import('../../src/services/s3/mediaService.js');

const uploaders = [];
afterAll(async () => {
  // The pictures' rows lose their owner with the account (SET NULL), so they go first
  await prisma.mediaItem.deleteMany({ where: { resource: 'portrait', ownerId: { in: uploaders } } });
  await cleanUp();
});

const PICTURE = { contentType: 'image/webp', bytes: 150_000 };
const MISSING = '00000000-0000-4000-8000-000000000000';
const fakeR2 = () => globalThis.__fakeR2;

describe('pets on the passport', () => {
  let owner;
  let editor;
  let viewer;
  let stranger;
  let map;
  let sam;
  let rex;
  let tibbs;

  const addPet = (body, { agent = owner.agent, mapId = map.id } = {}) => agent.post(`/api/maps/${mapId}/pets`).send(body);
  const change = (id, body, { agent = owner.agent, mapId = map.id } = {}) => agent.patch(`/api/maps/${mapId}/pets/${id}`).send(body);
  const remove = (id, { agent = owner.agent, mapId = map.id } = {}) => agent.delete(`/api/maps/${mapId}/pets/${id}`);
  const presign = (id, { agent = owner.agent, mapId = map.id, file = PICTURE } = {}) => agent.post(`/api/maps/${mapId}/pets/${id}/photo/presign`).send(file);
  const passportOf = async (agent = owner.agent) => data(await agent.get(`/api/maps/${map.id}/passport`)).passport;
  const petRow = (id) => prisma.mapPet.findUnique({ where: { id }, select: { portraitPictureId: true, portraitPhotoId: true, portraitPicture: { select: { key: true } } } });
  const shareCodeOf = async () => {
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    return data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode;
  };

  /** The browser's upload: presign, "PUT" into the fake bucket, save with a crop. -> the save's response, with `key` */
  async function uploadPetPhoto(id, { agent = owner.agent, mapId = map.id, put = PICTURE, crop = { focusX: 0.4, focusY: 0.3, zoom: 1.5 } } = {}) {
    const presigned = await presign(id, { agent, mapId });
    expect(presigned.status).toBe(200);
    const { key } = data(presigned);
    if (put) fakeR2().set(key, { bytes: put.bytes, contentType: put.contentType });
    const res = await change(id, { photo: { key, ...crop } }, { agent, mapId });
    res.key = key;
    return res;
  }

  beforeAll(async () => {
    [owner, editor, viewer, stranger] = await Promise.all(['PetOwner', 'PetEditor', 'PetViewer', 'PetStranger'].map((n) => signUp(n)));
    uploaders.push(owner.user.id, editor.user.id, stranger.user.id);
    const made = await owner.agent.post('/api/maps').send({ name: 'Sam & Alex', groupType: 'COUPLE', travellers: [{ name: 'Sam' }, { name: 'Alex' }] });
    expect(made.status).toBe(201);
    map = data(made).map;
    [sam] = map.travellers;
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: editor.email, role: 'EDITOR' })).status).toBe(201);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
  });

  describe('adding and changing them', () => {
    it('is for the map’s editors, verified; never a viewer, a stranger, someone signed out, or a map that isn’t there', async () => {
      const made = await addPet({ name: 'Rex', animal: 'DOG', breed: 'Border collie', birthDate: '2019-05-04', birthCountryCode: 'IE', homeCountryCode: 'GB' });
      expect(made.status).toBe(201);
      rex = data(made).pet;
      expect(rex).toMatchObject({ name: 'Rex', animal: 'DOG', breed: 'Border collie', birthDate: '2019-05-04', birthCountryCode: 'IE', homeCountryCode: 'GB', photo: null });
      expect(rex.issuedOn).toMatch(/^\d{4}-\d{2}-\d{2}$/);

      const byEditor = await addPet({ name: 'Tibbs', animal: 'CAT' }, { agent: editor.agent });
      expect(byEditor.status).toBe(201);
      tibbs = data(byEditor).pet;
      expect(tibbs).toMatchObject({ breed: null, birthDate: null, birthCountryCode: null, homeCountryCode: null, photo: null });

      expect((await addPet({ name: 'Nope', animal: 'DOG' }, { agent: viewer.agent })).status).toBe(403);
      expect((await addPet({ name: 'Nope', animal: 'DOG' }, { agent: stranger.agent })).status).toBe(404);
      expect((await anon().post(`/api/maps/${map.id}/pets`).send({ name: 'Nope', animal: 'DOG' })).status).toBe(401);
      expect((await addPet({ name: 'Nope', animal: 'DOG' }, { mapId: MISSING })).status).toBe(404);
      const unverified = await signUp('PetUnverified', { verified: false });
      const own = await defaultMapOf(unverified.agent);
      expect((await addPet({ name: 'Nope', animal: 'DOG' }, { agent: unverified.agent, mapId: own.id })).status).toBe(403);
      expect(await prisma.mapPet.count({ where: { mapId: { in: [map.id, own.id] } } })).toBe(2);
    });

    it('checks a name, an animal from the list, a breed in words, a date of birth from 1900 to today, and its countries', async () => {
      const refused = async (body, message) => {
        const res = await addPet({ name: 'Biscuit', animal: 'RABBIT', ...body });
        expect(res.status).toBe(400);
        if (message) expect(res.body.message).toBe(message);
      };
      await refused({ name: '  ' });
      await refused({ animal: 'DRAGON' }, 'Choose what animal it is.');
      await refused({ animal: 'dog' }, 'Choose what animal it is.');
      await refused({ breed: 7 }, 'Give its breed in words, or leave it empty.');
      await refused({ birthDate: '1899-12-31' });
      await refused({ birthDate: '2999-01-01' });
      await refused({ birthDate: '2026-02-31' });
      await refused({ birthCountryCode: 'ZZ' });
      // A pole is never a birthplace or a home
      await refused({ homeCountryCode: 'XN' });
      expect(await prisma.mapPet.count({ where: { mapId: map.id } })).toBe(2);
    });

    it('takes a country or Antarctica as a home or birthplace, a UK nation as the UK, and marks no visit', async () => {
      expect(data(await change(tibbs.id, { homeCountryCode: 'XC' })).pet.homeCountryCode).toBe('GB');
      expect(data(await change(tibbs.id, { birthCountryCode: 'AQ' })).pet.birthCountryCode).toBe('AQ');
      const visited = data(await owner.agent.get(`/api/maps/${map.id}`)).map.visits.map((v) => v.countryCode);
      expect(visited).not.toContain('IE');
      expect(visited).not.toContain('AQ');
      expect(visited).not.toContain('GB');
      // Null or "" clears one
      expect(data(await change(tibbs.id, { birthCountryCode: '' })).pet.birthCountryCode).toBeNull();
    });

    it('changes only what’s sent; a change naming nothing is refused', async () => {
      const res = await change(rex.id, { breed: null }, { agent: editor.agent });
      expect(res.status).toBe(200);
      expect(data(res).pet).toMatchObject({ name: 'Rex', animal: 'DOG', breed: null, birthDate: '2019-05-04', birthCountryCode: 'IE', homeCountryCode: 'GB' });
      expect(data(await change(rex.id, { name: 'Rexy', animal: 'OTHER', breed: 'Lurcher', birthDate: '2019-05-05' })).pet).toMatchObject({
        name: 'Rexy',
        animal: 'OTHER',
        breed: 'Lurcher',
        birthDate: '2019-05-05',
      });
      expect(data(await change(rex.id, { name: 'Rex', animal: 'DOG' })).pet.name).toBe('Rex');
      expect((await change(rex.id, {})).status).toBe(400);
      expect((await change(rex.id, { colour: 'brown' })).status).toBe(400);
      expect((await change(rex.id, { name: '' })).status).toBe(400);
    });

    it('is refused for a pet that isn’t on the map, or to anyone who can’t edit it', async () => {
      // Another account's map's pet, through this map's address
      const theirMap = await defaultMapOf(stranger.agent);
      const theirs = data(await addPet({ name: 'Other', animal: 'BIRD' }, { agent: stranger.agent, mapId: theirMap.id })).pet;
      expect((await change(theirs.id, { name: 'Mine' })).status).toBe(404);
      expect((await remove(theirs.id)).status).toBe(404);
      expect((await presign(theirs.id)).status).toBe(404);
      expect((await change(MISSING, { name: 'Ghost' })).status).toBe(404);
      expect((await change('not-an-id', { name: 'Ghost' })).status).toBe(404);
      expect((await change(rex.id, { name: 'Nope' }, { agent: viewer.agent })).status).toBe(403);
      expect((await remove(rex.id, { agent: viewer.agent })).status).toBe(403);
      expect((await change(rex.id, { name: 'Nope' }, { agent: stranger.agent })).status).toBe(404);
      expect((await prisma.mapPet.findUnique({ where: { id: theirs.id }, select: { name: true } })).name).toBe('Other');
    });
  });

  describe('the passport', () => {
    it('shows them in the order they were added, the date of birth to the map’s editors only', async () => {
      const mine = await passportOf();
      expect(mine.pets.map((p) => p.name)).toEqual(['Rex', 'Tibbs']);
      expect(mine.pets[0]).toMatchObject({ animal: 'DOG', breed: 'Lurcher', birthDate: '2019-05-05', birthCountryCode: 'IE', homeCountryCode: 'GB' });
      expect((await passportOf(editor.agent)).pets[0].birthDate).toBe('2019-05-05');
      const viewed = (await passportOf(viewer.agent)).pets;
      expect(viewed.map((p) => p.name)).toEqual(['Rex', 'Tibbs']);
      expect(viewed[0]).toMatchObject({ animal: 'DOG', breed: 'Lurcher', birthCountryCode: 'IE' });
      expect(viewed[0]).not.toHaveProperty('birthDate');
    });

    it('shows them through a share link, with no date of birth', async () => {
      const shared = data(await anon().get(`/api/shared/${await shareCodeOf()}/passport`)).passport;
      expect(shared.pets.map((p) => p.name)).toEqual(['Rex', 'Tibbs']);
      expect(shared.pets[0]).not.toHaveProperty('birthDate');
    });

    it('has none for a map with no pets', async () => {
      const theirs = await defaultMapOf(owner.agent);
      expect(data(await owner.agent.get(`/api/maps/${theirs.id}/passport`)).passport.pets).toEqual([]);
    });
  });

  describe('the cap', () => {
    it('is 5 a map on every plan, even when added all at once; taking one off makes room', async () => {
      const own = await defaultMapOf(owner.agent);
      const tries = await Promise.all(Array.from({ length: 7 }, (_, i) => addPet({ name: `Pup ${i}`, animal: 'DOG' }, { mapId: own.id })));
      const statuses = tries.map((r) => r.status).sort();
      expect(statuses).toEqual([201, 201, 201, 201, 201, 409, 409]);
      expect(tries.find((r) => r.status === 409).body.message).toBe('A passport has room for up to 5 pets.');
      expect(await prisma.mapPet.count({ where: { mapId: own.id } })).toBe(5);
      const first = data(tries.find((r) => r.status === 201)).pet;
      expect((await remove(first.id, { mapId: own.id })).status).toBe(200);
      expect((await addPet({ name: 'Pup 7', animal: 'DOG' }, { mapId: own.id })).status).toBe(201);
      expect((await addPet({ name: 'Pup 8', animal: 'DOG' }, { mapId: own.id })).status).toBe(409);
    });
  });

  describe('a passport photo', () => {
    let photo;

    it('is one of the map’s photos, with its crop, never a hidden one; placed again with `current`', async () => {
      photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })).photo;
      const res = await change(rex.id, { photo: { photoId: photo.id, focusX: 0.4, focusY: 0.6, zoom: 2 } }, { agent: editor.agent });
      expect(res.status).toBe(200);
      expect(data(res).pet.photo).toMatchObject({ source: 'MAP', photoId: photo.id, focusX: 0.4, focusY: 0.6, zoom: 2 });
      expect(data(await change(rex.id, { photo: { current: true, focusX: 0.5, focusY: 0.5, zoom: 1 } })).pet.photo).toMatchObject({ source: 'MAP', zoom: 1 });
      const none = await change(tibbs.id, { photo: { current: true } });
      expect(none.status).toBe(400);
      expect(none.body.message).toBe('This pet has no passport photo to move. Choose one first.');

      const hidden = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'IT' })).photo;
      await prisma.photo.update({ where: { id: hidden.id }, data: { hidden: true } });
      expect((await change(tibbs.id, { photo: { photoId: hidden.id } })).status).toBe(400);
      expect((await change(tibbs.id, { photo: { photoId: MISSING } })).status).toBe(400);
      expect((await change(tibbs.id, { photo: { photoId: photo.id, zoom: 9 } })).status).toBe(400);
      expect((await petRow(tibbs.id)).portraitPhotoId).toBeNull();
    });

    it('is seen by a viewer and through a share link, unless its photo is hidden later', async () => {
      expect((await passportOf(viewer.agent)).pets[0].photo).toMatchObject({ source: 'MAP', photoId: photo.id });
      await prisma.photo.update({ where: { id: photo.id }, data: { hidden: true } });
      expect((await passportOf(viewer.agent)).pets[0].photo).toBeNull();
      const shared = data(await anon().get(`/api/shared/${await shareCodeOf()}/passport`)).passport;
      expect(shared.pets[0].photo).toBeNull();
      // The map's editors still see it
      expect((await passportOf()).pets[0].photo).toMatchObject({ source: 'MAP' });
      await prisma.photo.update({ where: { id: photo.id }, data: { hidden: false } });
    });

    it('uploaded for the pet alone is presigned for the map’s editors, a web image of 5 MB at most', async () => {
      const res = await presign(rex.id);
      expect(res.status).toBe(200);
      expect(data(res).key).toMatch(new RegExp(`^myplanetview/portraits/${map.id}/face-[A-Za-z0-9]+\\.webp$`));
      expect(data(res).upload).toMatchObject({ method: 'PUT', bytes: PICTURE.bytes });
      expect((await presign(rex.id, { agent: editor.agent })).status).toBe(200);
      expect((await presign(rex.id, { agent: viewer.agent })).status).toBe(403);
      expect((await presign(rex.id, { agent: stranger.agent })).status).toBe(404);
      expect((await presign(MISSING)).status).toBe(404);
      expect((await presign(rex.id, { file: { contentType: 'image/svg+xml', bytes: 100 } })).status).toBe(400);
      expect((await presign(rex.id, { file: { contentType: 'image/jpeg', bytes: 6 * 1024 * 1024 } })).status).toBe(413);
    });

    it('uploaded, is saved with its crop, kept apart from the map’s photos, and replaces the map photo', async () => {
      const res = await uploadPetPhoto(rex.id, { agent: editor.agent });
      expect(res.status).toBe(200);
      expect(data(res).pet.photo).toMatchObject({ source: 'UPLOAD', photoId: null, focusX: 0.4, focusY: 0.3, zoom: 1.5 });
      expect(data(res).pet.photo.url).toContain('portraits');
      expect(inBucket(res.key)).toBe(true);
      expect(await petRow(rex.id)).toMatchObject({ portraitPhotoId: null, portraitPicture: { key: res.key } });
      // Not one of the map's photos: still only the two uploaded to it
      expect(data(await owner.agent.get(`/api/maps/${map.id}/photos`)).photos).toHaveLength(2);
      const shared = data(await anon().get(`/api/shared/${await shareCodeOf()}/passport`)).passport;
      expect(shared.pets[0].photo).toMatchObject({ source: 'UPLOAD' });
    });

    it('replaced by a new upload, deletes the old file', async () => {
      const before = (await petRow(rex.id)).portraitPicture.key;
      const res = await uploadPetPhoto(rex.id);
      expect(res.status).toBe(200);
      expect(inBucket(res.key)).toBe(true);
      expect(inBucket(before)).toBe(false);
      expect(await prisma.mediaItem.findUnique({ where: { key: before } })).toBeNull();
    });

    it('is never an upload someone else made, a traveller’s, or another pet’s; nor is a pet’s ever a traveller’s', async () => {
      // The editor's upload, saved by the owner
      const theirs = data(await presign(tibbs.id, { agent: editor.agent }));
      fakeR2().set(theirs.key, PICTURE);
      expect((await change(tibbs.id, { photo: { key: theirs.key } })).status).toBe(400);
      // Rex's, for Tibbs
      const rexKey = (await petRow(rex.id)).portraitPicture.key;
      expect((await change(tibbs.id, { photo: { key: rexKey } })).status).toBe(400);
      // A traveller's, for Tibbs
      const travellerPresign = data(await owner.agent.post(`/api/maps/${map.id}/travellers/${sam.id}/passport/photo/presign`).send(PICTURE));
      fakeR2().set(travellerPresign.key, PICTURE);
      expect((await owner.agent.patch(`/api/maps/${map.id}/travellers/${sam.id}/passport`).send({ photo: { key: travellerPresign.key } })).status).toBe(200);
      expect((await change(tibbs.id, { photo: { key: travellerPresign.key } })).status).toBe(400);
      // Rex's, for the traveller
      expect((await owner.agent.patch(`/api/maps/${map.id}/travellers/${sam.id}/passport`).send({ photo: { key: rexKey } })).status).toBe(400);
      expect((await petRow(tibbs.id)).portraitPictureId).toBeNull();
      expect((await petRow(rex.id)).portraitPicture.key).toBe(rexKey);
    });

    it('the daily clean-up keeps one in use, and removes an unsaved one', async () => {
      const used = (await petRow(rex.id)).portraitPicture.key;
      const unsaved = data(await presign(tibbs.id));
      fakeR2().set(unsaved.key, PICTURE);
      await prisma.mediaItem.updateMany({ where: { key: { in: [used, unsaved.key] } }, data: { createdAt: new Date(Date.now() - 26 * 60 * 60 * 1000) } });
      expect((await deleteOrphanUploads()).complete).toBe(true);
      expect(inBucket(used)).toBe(true);
      expect(inBucket(unsaved.key)).toBe(false);
    });

    it('is taken off with null, its file deleted', async () => {
      const res = await uploadPetPhoto(tibbs.id);
      expect(res.status).toBe(200);
      expect((await change(tibbs.id, { photo: null })).status).toBe(200);
      expect(await petRow(tibbs.id)).toMatchObject({ portraitPictureId: null, portraitPhotoId: null });
      expect(inBucket(res.key)).toBe(false);
    });

    it('is one or the other with a map photo, with its crop, by the database’s own checks too; so is a date of birth from 1900', async () => {
      const presigned = data(await presign(tibbs.id));
      const item = await prisma.mediaItem.findUnique({ where: { key: presigned.key }, select: { id: true } });
      const crop = { portraitFocusX: 0.5, portraitFocusY: 0.5, portraitZoom: 1 };
      await expect(prisma.mapPet.update({ where: { id: tibbs.id }, data: { portraitPictureId: item.id, portraitPhotoId: photo.id, ...crop } })).rejects.toThrow();
      await expect(prisma.mapPet.update({ where: { id: tibbs.id }, data: { portraitPictureId: item.id } })).rejects.toThrow();
      await expect(prisma.mapPet.update({ where: { id: tibbs.id }, data: { portraitPhotoId: photo.id, ...crop, portraitZoom: 5 } })).rejects.toThrow();
      await expect(prisma.mapPet.update({ where: { id: tibbs.id }, data: { birthDate: new Date(Date.UTC(1899, 11, 31)) } })).rejects.toThrow();
    });
  });

  describe('the owner’s data', () => {
    it('has the map’s pets, with their passport photos', async () => {
      const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
      expect(exported.pets.map((p) => p.name)).toEqual(['Rex', 'Tibbs']);
      expect(exported.pets[0]).toMatchObject({ animal: 'DOG', breed: 'Lurcher', birthDate: '2019-05-05', birthCountryCode: 'IE', homeCountryCode: 'GB' });
      expect(exported.pets[0].passportPhoto).toMatchObject({ photoId: null, uploaded: true, zoom: 1.5 });
      expect(exported.pets[1].passportPhoto).toBeNull();
    });
  });

  describe('taking them off', () => {
    it('takes its uploaded passport photo with it, and the passport’s page', async () => {
      const key = (await petRow(rex.id)).portraitPicture.key;
      const res = await remove(rex.id, { agent: editor.agent });
      expect(res.status).toBe(200);
      expect(data(res).message).toBe('Pet removed.');
      expect(inBucket(key)).toBe(false);
      expect(await prisma.mediaItem.findUnique({ where: { key } })).toBeNull();
      expect((await passportOf()).pets.map((p) => p.name)).toEqual(['Tibbs']);
      expect((await remove(rex.id)).status).toBe(404);
    });

    it('happens with the map, each uploaded photo’s file deleted', async () => {
      const family = data(await owner.agent.post('/api/maps').send({ name: 'Family', groupType: 'FAMILY', travellers: [{ name: 'Mum' }, { name: 'Kid' }] })).map;
      const pet = data(await addPet({ name: 'Goldie', animal: 'OTHER' }, { mapId: family.id })).pet;
      const saved = await uploadPetPhoto(pet.id, { mapId: family.id });
      expect(saved.status).toBe(200);
      expect((await deleteMapForGood(owner.agent, family.id)).status).toBe(200);
      expect(inBucket(saved.key)).toBe(false);
      expect(await prisma.mediaItem.findUnique({ where: { key: saved.key } })).toBeNull();
      expect(await prisma.mapPet.findUnique({ where: { id: pet.id } })).toBeNull();
    });

    it('happens with the account, each uploaded photo’s file deleted', async () => {
      const leaver = await signUp('PetLeaver');
      uploaders.push(leaver.user.id);
      const own = await defaultMapOf(leaver.agent);
      const pet = data(await addPet({ name: 'Scout', animal: 'DOG' }, { agent: leaver.agent, mapId: own.id })).pet;
      const saved = await uploadPetPhoto(pet.id, { agent: leaver.agent, mapId: own.id });
      expect(saved.status).toBe(200);
      expect((await leaver.agent.post('/api/auth/delete-user').send({ password: PASSWORD })).status).toBe(200);
      expect(inBucket(saved.key)).toBe(false);
      expect(await prisma.mediaItem.findUnique({ where: { key: saved.key } })).toBeNull();
      expect(await prisma.mapPet.findUnique({ where: { id: pet.id } })).toBeNull();
    });
  });
});
