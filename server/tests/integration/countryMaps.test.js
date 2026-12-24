// Country maps (docs/API.md "Country maps"): states visited and pins with their visits, end to end.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const visitsOf = async (agent, mapId) => data(await agent.get(`/api/maps/${mapId}`)).map.visits;

describe('states on a country map', () => {
  let owner;
  let map;
  beforeAll(async () => {
    owner = await signUp('States');
    map = await defaultMapOf(owner.agent);
  });

  it('marks a state, and brings its country', async () => {
    const res = await owner.agent.put(`/api/maps/${map.id}/subdivisions/US-CA`).send({ status: 'VISITED' });
    expect(res.status).toBe(200);
    expect(data(res).subdivision).toEqual({ code: 'US-CA', status: 'VISITED' });
    expect(data(res).implied).toEqual([expect.objectContaining({ countryCode: 'US', status: 'VISITED', source: 'MANUAL' })]);
    // Wanting to go somewhere brings nothing
    expect(data(await owner.agent.put(`/api/maps/${map.id}/subdivisions/US-TX`).send({ status: 'WANT_TO_GO' })).implied).toEqual([]);

    const list = data(await owner.agent.get(`/api/maps/${map.id}/subdivisions?country=US`)).subdivisions;
    expect(list).toEqual(expect.arrayContaining([{ code: 'US-CA', status: 'VISITED' }, { code: 'US-TX', status: 'WANT_TO_GO' }]));
    expect(data(await owner.agent.get(`/api/maps/${map.id}/subdivisions?country=CA`)).subdivisions).toEqual([]);
    // States are never countries: still one country
    expect(data(await owner.agent.get(`/api/maps/${map.id}/stats`)).stats.countries).toBe(1);
  });

  // GET /api/shared/:code/subdivisions (audit 3, 23 Dec 2026: the one share-link read no test asked for)
  it('shows the states through a share link, for the country asked about only', async () => {
    const sharer = await signUp('StatesSharer', { verified: true });
    const sharedMap = await defaultMapOf(sharer.agent);
    await sharer.agent.put(`/api/maps/${sharedMap.id}/subdivisions/US-NY`).send({ status: 'VISITED' });
    await sharer.agent.put(`/api/maps/${sharedMap.id}/subdivisions/US-OR`).send({ status: 'WANT_TO_GO' });
    await sharer.agent.patch(`/api/maps/${sharedMap.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const code = data(await sharer.agent.get(`/api/maps/${sharedMap.id}/sharing`)).shareCode;

    const res = await anon().get(`/api/shared/${code}/subdivisions?country=US`);
    expect(res.status).toBe(200);
    expect(data(res).subdivisions).toEqual(expect.arrayContaining([{ code: 'US-NY', status: 'VISITED' }, { code: 'US-OR', status: 'WANT_TO_GO' }]));
    expect(data(res).subdivisions).toHaveLength(2);
    expect(data(await anon().get(`/api/shared/${code}/subdivisions?country=CA`)).subdivisions).toEqual([]);
    // A country with no map of its own, or none named, is refused; a code that isn't a link is not found
    expect((await anon().get(`/api/shared/${code}/subdivisions?country=ZZ`)).status).toBe(400);
    expect((await anon().get(`/api/shared/${code}/subdivisions`)).status).toBe(400);
    expect((await anon().get('/api/shared/ZZZZ-ZZZZ-ZZZZ/subdivisions?country=US')).status).toBe(404);

    // The link turned off: nothing through it
    await sharer.agent.patch(`/api/maps/${sharedMap.id}/sharing`).send({ linkAccess: 'RESTRICTED' });
    expect((await anon().get(`/api/shared/${code}/subdivisions?country=US`)).status).toBe(404);
  });

  it("keeps Hawaii's state and the Hawaii region one visit", async () => {
    await owner.agent.put(`/api/maps/${map.id}/subdivisions/US-HI`).send({ status: 'LIVED' });
    expect((await visitsOf(owner.agent, map.id)).find((v) => v.countryCode === 'XH')).toMatchObject({ status: 'LIVED' });
    await owner.agent.put(`/api/maps/${map.id}/visits/XH`).send({ status: 'VISITED' });
    const list = data(await owner.agent.get(`/api/maps/${map.id}/subdivisions?country=US`)).subdivisions;
    expect(list).toContainEqual({ code: 'US-HI', status: 'VISITED' });
    expect((await owner.agent.delete(`/api/maps/${map.id}/subdivisions/US-HI`)).status).toBe(200);
    expect((await visitsOf(owner.agent, map.id)).some((v) => v.countryCode === 'XH')).toBe(false);
  });

  it('refuses a state that does not exist, a bad status, and a viewer', async () => {
    expect((await owner.agent.put(`/api/maps/${map.id}/subdivisions/ZZ-NOPE`).send({ status: 'VISITED' })).status).toBe(404);
    expect((await owner.agent.put(`/api/maps/${map.id}/subdivisions/US-NY`).send({ status: 'SOMETIMES' })).status).toBe(400);
    // A magnetic pole has no map (Antarctica's has no states: below)
    expect((await owner.agent.get(`/api/maps/${map.id}/subdivisions?country=QS`)).status).toBe(400);
    const stranger = await signUp('StatesStranger');
    expect((await stranger.agent.put(`/api/maps/${map.id}/subdivisions/US-NY`).send({ status: 'VISITED' })).status).toBe(404);
  });
});

describe('pins with visits', () => {
  let owner;
  let map;
  let photoId;
  beforeAll(async () => {
    owner = await signUp('Pins');
    map = await defaultMapOf(owner.agent);
    photoId = data(await uploadPhoto(owner.agent, map.id, { latitude: 35.36, longitude: 24.48 })).photo.id;
  });

  it('puts a pin in a country, with a first visit and its photos', async () => {
    const res = await owner.agent.post(`/api/maps/${map.id}/pins`).send({
      name: 'Our spot in Crete',
      notes: 'The taverna by the harbour',
      countryCode: 'GR',
      latitude: 35.37,
      longitude: 24.47,
      visit: { visitedOn: '2023-08', photoIds: [photoId] },
    });
    expect(res.status).toBe(201);
    const pin = data(res).pin;
    // An exact spot: the map's editors' own until shared (19 Nov 2026, the user's decision)
    expect(pin).toMatchObject({ name: 'Our spot in Crete', countryCode: 'GR', hidden: true });
    expect(pin.visits).toEqual([expect.objectContaining({ visitedOn: '2023-08-01', datePrecision: 'MONTH', photos: [expect.objectContaining({ id: photoId })] })]);

    // Going back every year: each visit its own, newest first
    const again = data(await owner.agent.post(`/api/pins/${pin.id}/visits`).send({ visitedOn: '2024-07-14', notes: 'Hotter' })).pin;
    expect(again.visits.map((v) => v.visitedOn)).toEqual(['2024-07-14', '2023-08-01']);

    const list = data(await owner.agent.get(`/api/maps/${map.id}/pins?country=GR`)).pins;
    expect(list).toEqual([expect.objectContaining({ id: pin.id, visitCount: 2, latestVisit: { visitedOn: '2024-07-14', datePrecision: 'DAY' } })]);
  });

  it('refuses a pin outside its country, with no name, or with another map’s photo', async () => {
    const base = { name: 'Spot', countryCode: 'GR', latitude: 35.37, longitude: 24.47 };
    expect((await owner.agent.post(`/api/maps/${map.id}/pins`).send({ ...base, latitude: 48.85, longitude: 2.35 })).status).toBe(400);
    expect((await owner.agent.post(`/api/maps/${map.id}/pins`).send({ ...base, name: '' })).status).toBe(400);
    const other = await signUp('PinsOther');
    const otherMap = await defaultMapOf(other.agent);
    const theirs = data(await uploadPhoto(other.agent, otherMap.id, {})).photo.id;
    const res = await owner.agent.post(`/api/maps/${map.id}/pins`).send({ ...base, visit: { photoIds: [theirs] } });
    expect(res.status).toBe(400);
    expect(res.body.message).toBe('Choose up to 50 photos, each from this map.');
  });

  it('changes and removes a visit, hides a pin from viewers, and shows the rest through a share link', async () => {
    const pin = data(await owner.agent.get(`/api/maps/${map.id}/pins?country=GR`)).pins[0];
    const detail = data(await owner.agent.get(`/api/pins/${pin.id}`)).pin;
    const [latest, first] = detail.visits;
    const changed = data(await owner.agent.patch(`/api/pins/${pin.id}/visits/${first.id}`).send({ notes: 'First time', photoIds: [] })).pin;
    expect(changed.visits.find((v) => v.id === first.id)).toMatchObject({ notes: 'First time', photos: [] });
    expect(data(await owner.agent.delete(`/api/pins/${pin.id}/visits/${latest.id}`)).pin.visits).toHaveLength(1);

    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const code = data(await owner.agent.get(`/api/maps/${map.id}/sharing`)).shareCode;
    // Not shared yet: the link shows none; shared, it shows it
    expect(data(await anon().get(`/api/shared/${code}/pins?country=GR`)).pins).toEqual([]);
    await owner.agent.patch(`/api/pins/${pin.id}`).send({ hidden: false });
    const shared = data(await anon().get(`/api/shared/${code}/pins?country=GR`)).pins;
    expect(shared).toEqual([expect.not.objectContaining({ hidden: expect.anything() })]);
    expect(data(await anon().get(`/api/shared/${code}/pins/${pin.id}`)).pin).toMatchObject({ name: 'Our spot in Crete' });

    await owner.agent.patch(`/api/pins/${pin.id}`).send({ hidden: true });
    expect(data(await anon().get(`/api/shared/${code}/pins?country=GR`)).pins).toEqual([]);
    expect((await anon().get(`/api/shared/${code}/pins/${pin.id}`)).status).toBe(404);

    expect((await owner.agent.delete(`/api/pins/${pin.id}`)).status).toBe(200);
    expect((await owner.agent.get(`/api/pins/${pin.id}`)).status).toBe(404);
  });

  // 8 Dec 2026, the user's choice: every pin loads behind the map's loading screen
  it('gives every pin with its visits at once, each as its own route does, as the caller sees the map', async () => {
    const someone = await signUp('PinDetails');
    const theirMap = await defaultMapOf(someone.agent);
    const [shown, hiddenPhoto] = await Promise.all([
      uploadPhoto(someone.agent, theirMap.id, { latitude: 35.36, longitude: 24.48 }).then((res) => data(res).photo.id),
      uploadPhoto(someone.agent, theirMap.id, { latitude: 35.36, longitude: 24.48 }).then((res) => data(res).photo.id),
    ]);
    expect((await someone.agent.patch(`/api/photos/${hiddenPhoto}`).send({ hidden: true })).status).toBe(200);
    const make = async (body) => data(await someone.agent.post(`/api/maps/${theirMap.id}/pins`).send({ countryCode: 'GR', latitude: 35.37, longitude: 24.47, ...body })).pin;
    const taverna = await make({ name: 'The taverna', hidden: false, visit: { visitedOn: '2023-08', photoIds: [shown, hiddenPhoto] } });
    const cove = await make({ name: 'A secret cove' });
    await someone.agent.post(`/api/pins/${taverna.id}/visits`).send({ visitedOn: '2024-07-14' });
    const own = async (agent, pinId) => data(await agent.get(`/api/pins/${pinId}`)).pin;

    // The owner: both, by name, each exactly as its own route gives it
    const all = data(await someone.agent.get(`/api/maps/${theirMap.id}/pin-details`)).pins;
    expect(all).toEqual([await own(someone.agent, cove.id), await own(someone.agent, taverna.id)]);
    expect(all[1].visits.map((v) => v.visitedOn)).toEqual(['2024-07-14', '2023-08-01']);
    expect(all[1].visits[1].photos.map((p) => p.id)).toEqual([shown, hiddenPhoto]);

    // Through the map's link: the shared pin alone, never its hidden photo or `hidden`
    await someone.agent.patch(`/api/maps/${theirMap.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const code = data(await someone.agent.get(`/api/maps/${theirMap.id}/sharing`)).shareCode;
    const viaLink = data(await anon().get(`/api/shared/${code}/pin-details`)).pins;
    expect(viaLink).toEqual([data(await anon().get(`/api/shared/${code}/pins/${taverna.id}`)).pin]);
    expect('hidden' in viaLink[0]).toBe(false);
    expect(viaLink[0].visits[1].photos.map((p) => p.id)).toEqual([shown]);

    // A map with none, a stranger and an unknown link
    expect(data(await owner.agent.get(`/api/maps/${map.id}/pin-details`)).pins).toEqual([]);
    expect((await owner.agent.get(`/api/maps/${theirMap.id}/pin-details`)).status).toBe(404);
    expect((await anon().get('/api/shared/ZZZZ-ZZZZ-ZZZZ/pin-details')).status).toBe(404);
  });

  it("finds a UK pin on its nation's map", async () => {
    const res = await owner.agent.post(`/api/maps/${map.id}/pins`).send({ name: 'Cardiff Bay', countryCode: 'XW', latitude: 51.46, longitude: -3.165 });
    expect(res.status).toBe(201);
    expect(data(res).pin.countryCode).toBe('GB');
    // New maps split the UK: Wales's map has it, England's doesn't
    expect(data(await owner.agent.get(`/api/maps/${map.id}/pins?country=XW`)).pins.map((p) => p.name)).toEqual(['Cardiff Bay']);
    expect(data(await owner.agent.get(`/api/maps/${map.id}/pins?country=XE`)).pins).toEqual([]);
  });
});

describe('Antarctica’s and the North Pole’s maps', () => {
  let owner;
  let map;
  beforeAll(async () => {
    owner = await signUp('Polar');
    map = await defaultMapOf(owner.agent);
  });

  it('opens them, with no states, the South Pole opening Antarctica’s; the magnetic poles have none', async () => {
    for (const code of ['AQ', 'XS', 'XN']) {
      const res = await owner.agent.get(`/api/maps/${map.id}/subdivisions?country=${code}`);
      expect(res.status, code).toBe(200);
      expect(data(res).subdivisions).toEqual([]);
    }
    expect((await owner.agent.get(`/api/maps/${map.id}/subdivisions?country=QN`)).status).toBe(400);
  });

  it('puts pins in Antarctica, the South Pole’s with them, and anywhere in the North Pole’s last degree', async () => {
    const pin = (body) => owner.agent.post(`/api/maps/${map.id}/pins`).send({ name: 'Spot', ...body });
    const lockroy = await pin({ countryCode: 'AQ', latitude: -64.825, longitude: -63.494 });
    expect(lockroy.status).toBe(201);
    expect(data(lockroy).pin.countryCode).toBe('AQ');
    const southPole = await pin({ countryCode: 'XS', latitude: -89.99, longitude: 139.27 });
    expect(southPole.status).toBe(201);
    expect(data(southPole).pin.countryCode).toBe('AQ');
    expect(data(await owner.agent.get(`/api/maps/${map.id}/pins?country=AQ`)).pins).toHaveLength(2);

    const lastDegree = await pin({ countryCode: 'XN', latitude: 89.3, longitude: 40 });
    expect(lastDegree.status).toBe(201);
    expect(data(lastDegree).pin.countryCode).toBe('XN');
    expect((await pin({ countryCode: 'XN', latitude: 88.5, longitude: 40 })).status).toBe(400);
    expect(data(await owner.agent.get(`/api/maps/${map.id}/pins?country=XN`)).pins.map((p) => p.id)).toEqual([data(lastDegree).pin.id]);
  });
});
