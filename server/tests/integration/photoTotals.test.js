// A photo list's first page says how many the whole list holds (docs/API.md, the photo list's
// `total`; 17 Dec 2026, the user's report: the photo viewer said "6 of 12+" while its pages loaded).
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const upload = async (agent, mapId, options) => {
  const res = await uploadPhoto(agent, mapId, options);
  expect(res.status).toBe(201);
  return data(res).photo.id;
};

describe('a photo list’s total', () => {
  let owner;
  let map;
  let hidden;

  beforeAll(async () => {
    owner = await signUp('Counter');
    map = await defaultMapOf(owner.agent);
    for (const caption of ['a', 'b', 'c']) await upload(owner.agent, map.id, { countryCode: 'FR', caption });
    await upload(owner.agent, map.id, { countryCode: 'IT', caption: 'd' });
    hidden = await upload(owner.agent, map.id, { countryCode: 'FR', caption: 'e' });
    await prisma.photo.update({ where: { id: hidden }, data: { hidden: true } });
  });

  it('comes with the first page only, counting every page', async () => {
    const first = data(await owner.agent.get(`/api/maps/${map.id}/photos?country=FR&limit=2`));
    expect(first.photos).toHaveLength(2);
    expect(first.total).toBe(4);
    const second = data(await owner.agent.get(`/api/maps/${map.id}/photos?country=FR&limit=2&cursor=${first.nextCursor}`));
    expect(second).not.toHaveProperty('total');
    expect(data(await owner.agent.get(`/api/maps/${map.id}/photos`)).total).toBe(5);
    // A shuffled slideshow's too
    expect(data(await owner.agent.get(`/api/maps/${map.id}/photos?order=shuffle&seed=7&limit=1`)).total).toBe(5);
  });

  it('counts as the list shows: a share link’s viewers never count a hidden photo', async () => {
    const { shareCode } = await prisma.travelMap.update({ where: { id: map.id }, data: { linkAccess: 'ANYONE_WITH_LINK' }, select: { shareCode: true } });
    const stranger = await signUp('Link visitor');
    const shared = data(await stranger.agent.get(`/api/shared/${shareCode}/photos?country=FR`));
    expect(shared.photos.map((p) => p.id)).not.toContain(hidden);
    expect(shared.total).toBe(3);
  });

  it('comes with each country’s first page in the country lists', async () => {
    const lists = data(await owner.agent.get(`/api/maps/${map.id}/country-lists?photos=FR,IT`));
    expect(lists.photos.FR.total).toBe(4);
    expect(lists.photos.IT.total).toBe(1);
  });
});
