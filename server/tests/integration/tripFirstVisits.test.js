// "First went" from trips and flights (2 Jan 2027, the browser test run's finding 22: a flight to
// Paris on 14 June 2024 left France's "First went" on a photo's 15 June, and Slovenia, on a trip
// completed in September 2024, got no day from it; utils/firstVisits.js, domain/firstVisits.js).
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const PARIS = { latitude: 48.8566, longitude: 2.3522 };

describe('trips and flights date "First went"', () => {
  let owner;
  let map;
  const firstVisit = async (code, mapId = map.id) =>
    (await prisma.countryVisit.findUnique({ where: { mapId_countryCode: { mapId, countryCode: code } } }))?.firstVisitedOn?.toISOString().slice(0, 10) ?? null;
  const newTrip = async (body) => data(await owner.agent.post(`/api/maps/${map.id}/trips`).send(body)).trip;
  const addStop = async (tripId, body) => {
    const res = await owner.agent.post(`/api/trips/${tripId}/stops`).send(body);
    expect(res.status).toBe(201);
    return data(res).trip.stops.at(-1);
  };
  const patchTrip = (tripId, body) => owner.agent.patch(`/api/trips/${tripId}`).send(body);

  beforeAll(async () => {
    owner = await signUp('TripFirstVisits');
    map = await defaultMapOf(owner.agent);
  });

  it('a flight into a country dates it when it’s earlier than a photo, and its going gives the photo’s day back', async () => {
    expect((await uploadPhoto(owner.agent, map.id, { ...PARIS, takenAt: '2024-06-15T12:00:00.000Z' })).status).toBe(201);
    expect(await firstVisit('FR')).toBe('2024-06-15');
    const trip = await newTrip({ title: 'Paris', startDate: '2024-06-14', endDate: '2024-06-20' });
    await addStop(trip.id, { countryCode: 'FR' });
    // Not completed yet: its stop dates nothing
    expect(await firstVisit('FR')).toBe('2024-06-15');

    const logged = await owner.agent.post(`/api/maps/${map.id}/flights`).send({ tripId: trip.id, flights: [{ from: 'LHR', to: 'CDG', flownOn: '2024-06-14' }] });
    expect(logged.status).toBe(201);
    expect(await firstVisit('FR')).toBe('2024-06-14');
    // Home again: the UK was never marked, so nothing is dated there
    expect(await prisma.countryVisit.count({ where: { mapId: map.id, countryCode: { in: ['GB', 'XE'] } } })).toBe(0);

    expect((await owner.agent.delete(`/api/flights/${data(logged).flights[0].id}`)).status).toBe(200);
    expect(await firstVisit('FR')).toBe('2024-06-15');

    // Completed, the trip's stop dates it from the trip's start
    expect((await patchTrip(trip.id, { status: 'COMPLETED' })).status).toBe(200);
    expect(await firstVisit('FR')).toBe('2024-06-14');
    // No longer completed: the photo's day again
    expect((await patchTrip(trip.id, { status: 'PLANNED' })).status).toBe(200);
    expect(await firstVisit('FR')).toBe('2024-06-15');
  });

  it('a completed trip’s stops date the countries, and follow its stops and its start as they change', async () => {
    const trip = await newTrip({ title: 'Balkans', startDate: '2024-09-10', endDate: '2024-09-20', status: 'COMPLETED' });
    const slovenia = await addStop(trip.id, { countryCode: 'SI', arriveOn: '2024-09-12' });
    const croatia = await addStop(trip.id, { countryCode: 'HR' });
    expect((await prisma.countryVisit.findUnique({ where: { mapId_countryCode: { mapId: map.id, countryCode: 'SI' } } })).source).toBe('TRIP');
    expect(await firstVisit('SI')).toBe('2024-09-12');
    expect(await firstVisit('HR')).toBe('2024-09-10');

    // A later arrival: the old day went, so it takes the new one
    expect((await owner.agent.patch(`/api/trips/${trip.id}/stops/${slovenia.id}`).send({ arriveOn: '2024-09-15' })).status).toBe(200);
    expect(await firstVisit('SI')).toBe('2024-09-15');
    // The trip starting later moves the stop dated by the start
    expect((await patchTrip(trip.id, { startDate: '2024-09-11' })).status).toBe(200);
    expect(await firstVisit('HR')).toBe('2024-09-11');
    expect(await firstVisit('SI')).toBe('2024-09-15');

    // The stop moved to another country: that one is dated, the old one has nothing left
    expect((await owner.agent.patch(`/api/trips/${trip.id}/stops/${croatia.id}`).send({ countryCode: 'BA' })).status).toBe(200);
    expect(await firstVisit('BA')).toBe('2024-09-11');
    expect(await firstVisit('HR')).toBeNull();

    expect((await owner.agent.delete(`/api/trips/${trip.id}/stops/${slovenia.id}`)).status).toBe(200);
    expect(await firstVisit('SI')).toBeNull();
    // Still visited: the trip marked it, and taking a stop off never unmarks a place
    expect((await prisma.countryVisit.findUnique({ where: { mapId_countryCode: { mapId: map.id, countryCode: 'SI' } } })).status).toBe('VISITED');

    expect((await owner.agent.delete(`/api/trips/${trip.id}`)).status).toBe(200);
    expect(await firstVisit('BA')).toBeNull();
  });

  it('keeps a day typed by hand that’s earlier, and dates a place ticked by hand with no day', async () => {
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/IT`).send({ status: 'VISITED', firstVisitedOn: '2010-05-01' })).status).toBe(200);
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/AT`).send({ status: 'VISITED' })).status).toBe(200);
    const trip = await newTrip({ title: 'Alps', startDate: '2024-03-01', endDate: '2024-03-08', status: 'COMPLETED' });
    await addStop(trip.id, { countryCode: 'IT' });
    await addStop(trip.id, { countryCode: 'AT', arriveOn: '2024-03-04' });
    expect(await firstVisit('IT')).toBe('2010-05-01');
    expect(await firstVisit('AT')).toBe('2024-03-04');
    expect((await owner.agent.delete(`/api/trips/${trip.id}`)).status).toBe(200);
    expect(await firstVisit('IT')).toBe('2010-05-01');
    expect(await firstVisit('AT')).toBeNull();
  });

  it('never dates a wish, nor from a day still to come', async () => {
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/PE`).send({ status: 'WANT_TO_GO' })).status).toBe(200);
    expect((await owner.agent.post(`/api/maps/${map.id}/flights`).send({ flights: [{ from: 'MAD', to: 'LIM', flownOn: '2024-05-01' }] })).status).toBe(201);
    expect(await firstVisit('PE')).toBeNull();
    const trip = await newTrip({ title: 'Later', startDate: '2030-01-01', endDate: '2030-01-05', status: 'COMPLETED' });
    await addStop(trip.id, { countryCode: 'NO' });
    expect(await firstVisit('NO')).toBeNull();
  });

  it('a completed group trip dates its countries on the maps it’s added to', async () => {
    const friend = await signUp('TripFirstVisitsFriend');
    const friendMap = await defaultMapOf(friend.agent);
    const trip = await newTrip({ title: 'Lisbon', startDate: '2023-04-02', endDate: '2023-04-06', status: 'COMPLETED' });
    await addStop(trip.id, { countryCode: 'PT' });
    expect((await owner.agent.post(`/api/trips/${trip.id}/members`).send({ email: friend.email, role: 'EDITOR' })).status).toBe(201);
    expect((await friend.agent.post(`/api/trips/${trip.id}/maps`).send({ mapId: friendMap.id })).status).toBe(201);
    expect(await firstVisit('PT', friendMap.id)).toBe('2023-04-02');
    // A stop added later dates it there too
    await addStop(trip.id, { countryCode: 'ES', arriveOn: '2023-04-05' });
    expect(await firstVisit('ES', friendMap.id)).toBe('2023-04-05');
    // Deleting the trip takes its days off both maps
    expect((await owner.agent.delete(`/api/trips/${trip.id}`)).status).toBe(200);
    expect(await firstVisit('PT', friendMap.id)).toBeNull();
    expect(await firstVisit('PT')).toBeNull();
  });
});
