import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { ALEX, HOME_MAP, MORGANS_MAP, USER, db, del, freshStore, get, post, registerAllRoutes, signOut } from '../mockApi';

beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

// The seed's: Alex sent "Spain at Easter" (the Morgans' trip) to the test user
const SEEDED = '5e17c0de-0000-4000-8000-00000000a11e';
const TOKEN = 'demo-sent-trip-0000001';
const SPAIN = 'trip-morgans-spain';
const ownTrip = () => db().trips.find((t) => t.mapId === HOME_MAP);

describe('sending a trip (the sender)', () => {
  it("lets the map's owner send it, and lists who it went to", async () => {
    const trip = ownTrip();
    const sent = await post(`/api/trips/${trip.id}/offers`, { email: 'Kit@Example.com', name: '  Kit ' });
    expect(sent.status).toBe(201);
    expect(sent.data.offer).toMatchObject({ email: 'kit@example.com', name: 'Kit', state: 'WAITING' });
    const list = await get(`/api/trips/${trip.id}/offers`);
    expect(list.data.offers.map((o) => o.email)).toEqual(['kit@example.com']);
    expect(list.data).toMatchObject({ photos: expect.any(Number), moments: expect.any(Number) });
    expect((await get(`/api/trips/${trip.id}`)).data.trip.canSendCopy).toBe(true);
  });

  it('refuses your own address, a bad one, and a viewer of the map', async () => {
    const trip = ownTrip();
    expect((await post(`/api/trips/${trip.id}/offers`, { email: 'test@myplanetview.local' })).status).toBe(400);
    expect((await post(`/api/trips/${trip.id}/offers`, { email: 'nope' })).status).toBe(400);
    // The test user only views the Morgans' map
    expect((await post(`/api/trips/${SPAIN}/offers`, { email: 'kit@example.com' })).status).toBe(403);
    expect((await get(`/api/trips/${SPAIN}`)).data.trip.canSendCopy).toBe(false);
  });

  it('takes one back', async () => {
    const trip = ownTrip();
    const { offer } = (await post(`/api/trips/${trip.id}/offers`, { email: 'kit@example.com' })).data;
    expect((await del(`/api/trips/${trip.id}/offers/${offer.id}`)).status).toBe(200);
    expect((await del(`/api/trips/${trip.id}/offers/${offer.id}`)).status).toBe(404);
  });
});

describe('a trip sent to you', () => {
  it('is listed for you, and opens by its token signed out too', async () => {
    const mine = (await get('/api/trip-offers')).data.offers;
    expect(mine).toEqual([expect.objectContaining({ id: SEEDED, from: 'Alex Morgan', forYou: true, trip: expect.objectContaining({ title: 'Spain at Easter' }) })]);
    expect((await get(`/api/trip-offers/${SEEDED}`)).data.offer.forYou).toBe(true);
    signOut();
    const byToken = await get(`/api/trip-offers/${TOKEN}`);
    expect(byToken.data.offer).toMatchObject({ forYou: false, photos: 2, moments: expect.any(Number) });
    expect((await get(`/api/trip-offers/${SEEDED}`)).status).toBe(404);
  });

  it('saves it to your map: an approved copy, done at once', async () => {
    const res = await post('/api/trip-offers/accept', { token: TOKEN, mapId: HOME_MAP });
    expect(res.status).toBe(200);
    expect(res.data.copy).toMatchObject({ status: 'DONE', sent: true, traveller: null, toMap: { id: HOME_MAP } });
    expect(db().trips.filter((t) => t.mapId === HOME_MAP && t.copiedFromId === SPAIN)).toHaveLength(1);
    expect(db().tripOffers.find((o) => o.id === SEEDED)).toMatchObject({ status: 'ACCEPTED', acceptedById: USER });
    // Spent
    expect((await get(`/api/trip-offers/${TOKEN}`)).status).toBe(404);
    expect((await get('/api/trip-offers')).data.offers).toEqual([]);
  });

  it("won't save it to the trip's own map or one you can't manage", async () => {
    expect((await post('/api/trip-offers/accept', { token: TOKEN })).status).toBe(400);
    expect((await post('/api/trip-offers/accept', { token: TOKEN, mapId: MORGANS_MAP })).status).toBe(403);
    expect((await post('/api/trip-offers/accept', { token: TOKEN, mapId: 'map-nope' })).status).toBe(404);
  });

  it('is not yours if it went to another address', async () => {
    db().tripOffers.find((o) => o.id === SEEDED).email = 'someone@example.com';
    expect((await post('/api/trip-offers/accept', { token: TOKEN, mapId: HOME_MAP })).status).toBe(403);
    expect((await get(`/api/trip-offers/${TOKEN}`)).data.offer.forYou).toBe(false);
  });

  it('declining is quiet: the sender sees it not accepted', async () => {
    expect((await post('/api/trip-offers/decline', { id: SEEDED })).status).toBe(200);
    const offer = db().tripOffers.find((o) => o.id === SEEDED);
    expect(offer.status).toBe('DECLINED');
    expect(offer.offeredById).toBe(ALEX);
    expect((await post('/api/trip-offers/accept', { id: SEEDED, mapId: HOME_MAP })).status).toBe(400);
  });
});
