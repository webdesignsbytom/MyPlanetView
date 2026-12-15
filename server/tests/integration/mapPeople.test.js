// The map's own people among its travellers (utils/mapPeople.js; 15 Dec 2026, the user's wish:
// "this is mayas personal map, its already known all of these are with maya"): the map reply's
// and a trip's travellers say which they are (`ownsMap`), so a moment is never "with" them.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, signUp } from './helpers.js';

afterAll(cleanUp);

const ownsMap = (travellers) => Object.fromEntries(travellers.map((t) => [t.name, t.ownsMap]));

describe('the map’s own people', () => {
  let owner;
  let partner;
  let map;

  beforeAll(async () => {
    owner = await signUp('Maya');
    partner = await signUp('Partner');
    map = await defaultMapOf(owner.agent);
  });

  it('is a solo map’s one traveller', async () => {
    const solo = data(await owner.agent.patch(`/api/maps/${map.id}`).send({ groupType: 'SOLO' })).map;
    expect(solo.travellers).toHaveLength(1);
    expect(solo.travellers[0].ownsMap).toBe(true);
  });

  it('is the owner’s and a co-owner’s on a family map, never a child’s', async () => {
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ groupType: 'FAMILY' })).status).toBe(200);
    const partnerTraveller = data(await owner.agent.post(`/api/maps/${map.id}/travellers`).send({ name: 'Partner' })).traveller;
    expect((await owner.agent.post(`/api/maps/${map.id}/travellers`).send({ name: 'Mia' })).status).toBe(201);
    const before = data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers;
    const own = before.find((t) => t.userId === owner.user.id).name;
    expect(ownsMap(before)).toEqual({ [own]: true, Partner: false, Mia: false });

    const added = await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: partner.email, role: 'CO_OWNER', travellerId: partnerTraveller.id });
    expect(added.status).toBe(201);
    const after = data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers;
    expect(ownsMap(after)).toEqual({ [own]: true, Partner: true, Mia: false });
  });

  it('is told to a share link’s viewer, and on a trip’s page, never the accounts', async () => {
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    const shared = data(await anon().get(`/api/shared/${shareCode}`)).map;
    expect(Object.values(ownsMap(shared.travellers)).sort()).toEqual([false, true, true]);
    expect(shared.travellers.every((t) => !('userId' in t))).toBe(true);

    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Ha Long Bay' })).trip;
    const page = data(await owner.agent.get(`/api/trips/${trip.id}`)).trip;
    expect(Object.values(ownsMap(page.travellers)).sort()).toEqual([false, true, true]);
    expect(page.travellers.every((t) => Object.keys(t).sort().join() === 'id,name,ownsMap')).toBe(true);
  });
});
