// Junk that used to be taken (26 Dec 2026, the test audit): a change naming none of its
// route's fields answered "done" with nothing changed, and a title sent as an object or a list
// was saved as "[object Object]". Now the first is a 400 (utils/changeBody.js), the second is
// no title, and an object as a description or caption is refused rather than wiping the words.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const NOTHING = 'There was nothing to change. Please check the details and try again.';
const WRONG_FORMAT = "Some details weren't in the right format. Please check them and try again.";
const JUNK = [{}, [], ['title'], { nope: 1, alsoNope: 'x' }, { __proto__: { title: 'x' } }];

describe('junk changes', () => {
  let owner;
  let map;
  let trip;
  let photo;
  beforeAll(async () => {
    owner = await signUp('NothingToChange');
    map = await defaultMapOf(owner.agent);
    trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Lisbon', description: 'Kept words' })).trip;
    photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'PT', tripId: trip.id })).photo;
    expect((await owner.agent.patch(`/api/photos/${photo.id}`).send({ caption: 'Kept words' })).status).toBe(200);
  });

  const rows = {
    trip: () => prisma.trip.findUnique({ where: { id: trip.id } }),
    photo: () => prisma.photo.findUnique({ where: { id: photo.id } }),
    map: () => prisma.travelMap.findUnique({ where: { id: map.id } }),
  };
  const urls = { trip: () => `/api/trips/${trip.id}`, photo: () => `/api/photos/${photo.id}`, map: () => `/api/maps/${map.id}` };

  it.each(['trip', 'photo', 'map'])('a %s change naming nothing it changes is a 400, and nothing changes', async (kind) => {
    const before = await rows[kind]();
    for (const body of JUNK) {
      const res = await owner.agent.patch(urls[kind]()).send(body);
      expect(res.status, JSON.stringify(body)).toBe(400);
      expect(res.body.message).toBe(NOTHING);
    }
    // A form, not JSON, is no change either
    const form = await owner.agent.patch(urls[kind]()).type('text/plain').send('title=x');
    expect(form.status).toBe(400);
    expect(await rows[kind]()).toEqual(before);
  });

  it('still takes a real change beside a field it doesn’t know', async () => {
    expect((await owner.agent.patch(urls.trip()).send({ title: 'Lisbon again', nope: 1 })).status).toBe(200);
    expect((await rows.trip()).title).toBe('Lisbon again');
  });

  it.each([
    ['trip', 'description'],
    ['photo', 'caption'],
  ])('a %s keeps its %s when sent an object, a list or true', async (kind, field) => {
    for (const value of [{ a: 1 }, ['x'], true]) {
      const res = await owner.agent.patch(urls[kind]()).send({ [field]: value });
      expect(res.status, JSON.stringify(value)).toBe(400);
      expect(res.body.message).toBe(WRONG_FORMAT);
    }
    expect((await rows[kind]())[field]).toBe('Kept words');
    // null still takes the words away
    expect((await owner.agent.patch(urls[kind]()).send({ [field]: null })).status).toBe(200);
    expect((await rows[kind]())[field]).toBeNull();
  });

  it.each([[{ a: 1 }], [['Rome', 'Milan']], [{ deep: { deeper: { deepest: 'x' } } }], [true]])(
    'refuses %j as a trip’s title, new or changed, and never saves "[object Object]"',
    async (title) => {
      const count = await prisma.trip.count({ where: { mapId: map.id } });
      expect((await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title })).status).toBe(400);
      expect(await prisma.trip.count({ where: { mapId: map.id } })).toBe(count);
      expect((await owner.agent.patch(urls.trip()).send({ title })).status).toBe(400);
      expect((await rows.trip()).title).toBe('Lisbon again');
      expect(await prisma.trip.count({ where: { title: { contains: '[object' } } })).toBe(0);
    },
  );

  it('still takes a number as a title, as text', async () => {
    const res = await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 2026 });
    expect(res.status).toBe(201);
    expect(data(res).trip.title).toBe('2026');
  });
});
