// A photo's tags (docs/API.md "Photos"; 15 Dec 2026, the user's wish: in the photo viewer,
// "display any image tags and allow people to add new tags")
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

describe('photo tags', () => {
  let owner;
  let viewer;
  let map;
  let photo;

  beforeAll(async () => {
    owner = await signUp('Tagger', { verified: true });
    viewer = await signUp('Looker', { verified: true });
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'VN' })).photo;
  });

  it('starts with none, and an editor sets the whole list, cleaned', async () => {
    expect(photo.tags).toEqual([]);
    const res = await owner.agent.patch(`/api/photos/${photo.id}`).send({ tags: ['#Boat trip', 'sunset', 'Sunset', ' '] });
    expect(res.status).toBe(200);
    expect(data(res).photo.tags).toEqual(['Boat trip', 'sunset']);
    expect((await prisma.photo.findUnique({ where: { id: photo.id }, select: { tags: true } })).tags).toEqual(['Boat trip', 'sunset']);
    // Changing something else leaves them
    await owner.agent.patch(`/api/photos/${photo.id}`).send({ caption: 'Ha Long Bay' });
    expect(data(await owner.agent.get(`/api/photos/${photo.id}`)).photo.tags).toEqual(['Boat trip', 'sunset']);
  });

  it('shows them to everyone who sees the photo, in its lists too, and through a share link', async () => {
    expect(data(await viewer.agent.get(`/api/photos/${photo.id}`)).photo.tags).toEqual(['Boat trip', 'sunset']);
    const listed = data(await viewer.agent.get(`/api/maps/${map.id}/photos?country=VN`)).photos.find((p) => p.id === photo.id);
    expect(listed.tags).toEqual(['Boat trip', 'sunset']);
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    expect(data(await anon().get(`/api/shared/${shareCode}/photos/${photo.id}`)).photo.tags).toEqual(['Boat trip', 'sunset']);
  });

  it('never lets a viewer change them', async () => {
    expect((await viewer.agent.patch(`/api/photos/${photo.id}`).send({ tags: ['mine'] })).status).toBe(403);
  });

  it('refuses more than 20, or anything but text, and clears them with null', async () => {
    const tooMany = await owner.agent.patch(`/api/photos/${photo.id}`).send({ tags: Array.from({ length: 21 }, (_, i) => `t${i}`) });
    expect(tooMany.status).toBe(400);
    expect(tooMany.body.message).toBe('A photo can have up to 20 tags, each a short line of text.');
    expect((await owner.agent.patch(`/api/photos/${photo.id}`).send({ tags: 'sunset' })).status).toBe(400);
    expect(data(await owner.agent.get(`/api/photos/${photo.id}`)).photo.tags).toEqual(['Boat trip', 'sunset']);
    expect(data(await owner.agent.patch(`/api/photos/${photo.id}`).send({ tags: null })).photo.tags).toEqual([]);
  });

  it('keeps at most 20 in the database too', async () => {
    await expect(
      prisma.photo.update({ where: { id: photo.id }, data: { tags: Array.from({ length: 21 }, (_, i) => `t${i}`) } }),
    ).rejects.toThrow();
  });

  it('carries them in "Your data"', async () => {
    await owner.agent.patch(`/api/photos/${photo.id}`).send({ tags: ['harbour'] });
    const { photos } = data(await owner.agent.get(`/api/users/export/maps/${map.id}/photos`));
    expect(photos.find((p) => p.id === photo.id).tags).toEqual(['harbour']);
  });
});
