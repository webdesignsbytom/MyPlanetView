// Sending a trip to someone who was there (docs/API.md "Sending a trip"): Sam sends "Rome" to
// Jo's address; Jo opens the emailed link, signs in and saves it to her own map, where the trip,
// its stops, its photos that aren't hidden and its moments are copied as travel copies are.
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, sentEmails, signUp, uploadPhoto } from './helpers.js';
import { deleteOldTripOffers } from '../../src/domain/tripOffers.js';
import { hashInviteToken } from '../../src/utils/shareCodes.js';

afterAll(cleanUp);

const offerEmailsTo = (to) => sentEmails().filter((e) => e.to === to && e.template === 'tripOfferEmail');
const tokenFor = async (to) => {
  await vi.waitFor(() => expect(offerEmailsTo(to).length).toBeGreaterThan(0));
  return offerEmailsTo(to).at(-1).context.actionUrl.split('/').pop();
};

describe('sending a trip', () => {
  let sam;
  let jo;
  let kit;
  let viewer;
  let stranger;
  let samMap;
  let joMap;
  let rome;
  let shown;
  let hidden;

  const send = (who, body, tripId = rome.id) => who.agent.post(`/api/trips/${tripId}/offers`).send(body);
  const listOf = (who) => who.agent.get(`/api/trips/${rome.id}/offers`);

  beforeAll(async () => {
    [sam, jo, kit, viewer, stranger] = await Promise.all(['OfferSam', 'OfferJo', 'OfferKit', 'OfferViewer', 'OfferStranger'].map((n) => signUp(n)));
    [samMap, joMap] = await Promise.all([defaultMapOf(sam.agent), defaultMapOf(jo.agent)]);
    expect((await sam.agent.post(`/api/maps/${samMap.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);

    rome = data(await sam.agent.post(`/api/maps/${samMap.id}/trips`).send({ title: 'Rome with Jo', startDate: '2024-05-01', endDate: '2024-05-06' })).trip;
    expect((await sam.agent.post(`/api/trips/${rome.id}/stops`).send({ countryCode: 'IT', placeName: 'Rome', arriveOn: '2024-05-01' })).status).toBe(201);
    expect((await sam.agent.patch(`/api/trips/${rome.id}`).send({ status: 'COMPLETED', companions: ['Jo'] })).status).toBe(200);
    shown = data(await uploadPhoto(sam.agent, samMap.id, { tripId: rome.id, countryCode: 'IT', takenAt: '2024-05-02T10:00:00.000Z' })).photo;
    hidden = data(await uploadPhoto(sam.agent, samMap.id, { tripId: rome.id, countryCode: 'IT' })).photo;
    expect((await sam.agent.patch(`/api/photos/${hidden.id}`).send({ hidden: true })).status).toBe(200);
    expect(
      (await sam.agent.post(`/api/maps/${samMap.id}/moments`).send({ kind: 'SAW_OR_DID', title: 'Pizza at midnight', countryCode: 'IT', tripId: rome.id })).status,
    ).toBe(201);
  });

  it("says who may send it: the map's owner (and co-owners), not a viewer", async () => {
    expect(data(await sam.agent.get(`/api/trips/${rome.id}`)).trip.canSendCopy).toBe(true);
    expect(data(await viewer.agent.get(`/api/trips/${rome.id}`)).trip.canSendCopy).toBe(false);
    expect((await send(viewer, { email: jo.email })).status).toBe(403);
    expect((await send(stranger, { email: jo.email })).status).toBe(404);
    expect((await listOf(viewer)).status).toBe(403);
  });

  it('refuses a bad address, your own, and a name that is not text', async () => {
    expect((await send(sam, { email: 'not an email' })).status).toBe(400);
    expect((await send(sam, { email: sam.email.toUpperCase() })).status).toBe(400);
    expect((await send(sam, { email: jo.email, name: 42 })).status).toBe(400);
  });

  it('sends it: the list says waiting, and the email has the link', async () => {
    const res = await send(sam, { email: jo.email.toUpperCase(), name: '  Jo  ' });
    expect(res.status).toBe(201);
    expect(data(res).offer).toMatchObject({ email: jo.email, name: 'Jo', state: 'WAITING' });
    const list = data(await listOf(sam));
    expect(list).toMatchObject({ photos: 1, moments: 1 });
    expect(list.offers).toEqual([expect.objectContaining({ email: jo.email, state: 'WAITING' })]);
    const email = offerEmailsTo(jo.email).at(-1);
    expect(email.context).toMatchObject({ senderName: 'OfferSam', tripTitle: 'Rome with Jo', name: 'Jo' });
    // The token is only ever in the link, stored hashed
    const token = await tokenFor(jo.email);
    expect(await prisma.tripOffer.count({ where: { tokenHash: hashInviteToken(token) } })).toBe(1);
  });

  it('shows what was sent to anyone holding the link, without the hidden photo', async () => {
    const token = await tokenFor(jo.email);
    const res = await anon().get(`/api/trip-offers/${token}`);
    expect(res.status).toBe(200);
    expect(data(res).offer).toMatchObject({
      email: jo.email,
      from: 'OfferSam',
      name: 'Jo',
      photos: 1,
      moments: 1,
      forYou: false,
      trip: { title: 'Rome with Jo', status: 'COMPLETED', startDate: '2024-05-01', countryCodes: ['IT'] },
    });
    expect((await anon().get('/api/trip-offers/not-a-real-token-at-all-really')).status).toBe(404);
  });

  it('lists it for Jo, and lets nobody else take it', async () => {
    const mine = data(await jo.agent.get('/api/trip-offers')).offers;
    expect(mine).toEqual([expect.objectContaining({ from: 'OfferSam', forYou: true })]);
    expect(data(await stranger.agent.get('/api/trip-offers')).offers).toEqual([]);
    // By id only for the address it went to
    expect((await stranger.agent.get(`/api/trip-offers/${mine[0].id}`)).status).toBe(404);
    expect(data(await jo.agent.get(`/api/trip-offers/${mine[0].id}`)).offer.forYou).toBe(true);
    const token = await tokenFor(jo.email);
    expect((await stranger.agent.post('/api/trip-offers/accept').send({ token, mapId: joMap.id })).status).toBe(403);
    expect((await stranger.agent.post('/api/trip-offers/decline').send({ token })).status).toBe(403);
  });

  it("won't save it to a map Jo can't manage", async () => {
    const token = await tokenFor(jo.email);
    expect((await jo.agent.post('/api/trip-offers/accept').send({ token })).status).toBe(400);
    expect((await jo.agent.post('/api/trip-offers/accept').send({ token, mapId: samMap.id })).status).toBe(404);
  });

  it("saves it to Jo's map: the trip, its stop, the shown photo and the moment, Italy visited", async () => {
    const token = await tokenFor(jo.email);
    const res = await jo.agent.post('/api/trip-offers/accept').send({ token, mapId: joMap.id });
    expect(res.status).toBe(200);
    let { copy } = data(res);
    expect(copy).toMatchObject({ sent: true, traveller: null, toMap: { id: joMap.id }, trips: 1, photos: 1, moments: 1 });
    while (copy.status === 'APPROVED') copy = data(await jo.agent.post(`/api/travel-copies/${copy.id}/continue`)).request;
    expect(copy.status).toBe('DONE');

    const trips = await prisma.trip.findMany({ where: { mapId: joMap.id, copiedFromId: rome.id }, include: { stops: true } });
    expect(trips).toHaveLength(1);
    expect(trips[0]).toMatchObject({ title: 'Rome with Jo', status: 'COMPLETED' });
    expect(trips[0].stops.map((s) => s.countryCode)).toEqual(['IT']);
    const photos = await prisma.photo.findMany({ where: { mapId: joMap.id }, select: { copiedFromId: true, tripId: true } });
    expect(photos).toEqual([{ copiedFromId: shown.id, tripId: trips[0].id }]);
    expect(await prisma.moment.count({ where: { mapId: joMap.id, title: 'Pizza at midnight' } })).toBe(1);
    expect(await prisma.countryVisit.count({ where: { mapId: joMap.id, countryCode: 'IT' } })).toBe(1);

    // Once used, the link is spent; the sender sees it accepted
    expect((await anon().get(`/api/trip-offers/${token}`)).status).toBe(404);
    expect((await jo.agent.post('/api/trip-offers/accept').send({ token, mapId: joMap.id })).status).toBe(400);
    expect(data(await listOf(sam)).offers[0].state).toBe('ACCEPTED');
  });

  it('declining is quiet: the sender sees "not accepted"', async () => {
    expect((await send(sam, { email: kit.email })).status).toBe(201);
    const token = await tokenFor(kit.email);
    const res = await kit.agent.post('/api/trip-offers/decline').send({ token });
    expect(res.status).toBe(200);
    expect(data(await listOf(sam)).offers.find((o) => o.email === kit.email).state).toBe('NOT_ACCEPTED');
    expect((await kit.agent.post('/api/trip-offers/accept').send({ token, mapId: joMap.id })).status).toBe(400);
  });

  it('takes one back, and a link that ran out stops working', async () => {
    const away = 'offer-taken-back@example.com';
    const offer = data(await send(sam, { email: away })).offer;
    const token = await tokenFor(away);
    expect((await sam.agent.delete(`/api/trips/${rome.id}/offers/${offer.id}`)).status).toBe(200);
    expect((await sam.agent.delete(`/api/trips/${rome.id}/offers/${offer.id}`)).status).toBe(404);
    expect((await anon().get(`/api/trip-offers/${token}`)).status).toBe(404);

    const late = 'offer-ran-out@example.com';
    const lateOffer = data(await send(sam, { email: late })).offer;
    const lateToken = await tokenFor(late);
    await prisma.tripOffer.update({ where: { id: lateOffer.id }, data: { expiresAt: new Date(Date.now() - 1000) } });
    expect((await anon().get(`/api/trip-offers/${lateToken}`)).status).toBe(404);
    expect(data(await listOf(sam)).offers.find((o) => o.id === lateOffer.id).state).toBe('NOT_ACCEPTED');
  });

  it('sending again to the same address replaces the old link', async () => {
    const twice = 'offer-twice@example.com';
    expect((await send(sam, { email: twice })).status).toBe(201);
    const first = await tokenFor(twice);
    expect((await send(sam, { email: twice })).status).toBe(201);
    await vi.waitFor(() => expect(offerEmailsTo(twice)).toHaveLength(2));
    expect((await anon().get(`/api/trip-offers/${first}`)).status).toBe(404);
    expect(await prisma.tripOffer.count({ where: { tripId: rome.id, email: twice } })).toBe(1);
  });

  it('holds 20 waiting at once', async () => {
    const trip = data(await sam.agent.post(`/api/maps/${samMap.id}/trips`).send({ title: 'Crowded' })).trip;
    const expiresAt = new Date(Date.now() + 86400000);
    await prisma.tripOffer.createMany({
      data: Array.from({ length: 20 }, (_, i) => ({ tripId: trip.id, offeredById: sam.user.id, email: `crowd-${i}@example.com`, tokenHash: `crowd-${trip.id}-${i}`, expiresAt })),
    });
    expect((await send(sam, { email: 'one-more@example.com' }, trip.id)).status).toBe(409);
  });

  it('the daily clean-up forgets offers answered or run out over 30 days ago', async () => {
    const old = new Date(Date.now() - 40 * 86400000);
    const stale = await prisma.tripOffer.create({
      data: { tripId: rome.id, offeredById: sam.user.id, email: 'offer-stale@example.com', tokenHash: `stale-${rome.id}`, expiresAt: old },
    });
    const { count } = await deleteOldTripOffers();
    expect(count).toBeGreaterThanOrEqual(1);
    expect(await prisma.tripOffer.findUnique({ where: { id: stale.id } })).toBeNull();
    // Jo's accepted one is recent: kept
    expect(await prisma.tripOffer.count({ where: { tripId: rome.id, status: 'ACCEPTED' } })).toBe(1);
  });
});
