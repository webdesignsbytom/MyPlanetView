// Importing from Polarsteps (docs/API.md "Importing from Polarsteps"): the trips with their
// stops, then photos and step stories through the usual routes with their keys; run again,
// nothing is added twice. Editors only; places follow the map.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const TRIP = {
  key: 'polarsteps:trip:10825444',
  title: 'Britain and France',
  status: 'COMPLETED',
  startDate: '2019-05-01',
  endDate: '2019-05-12',
  stops: [
    // In Edinburgh: on a map that splits the UK, Scotland by its position
    { countryCode: 'GB', placeName: 'Edinburgh', arriveOn: '2019-05-01', latitude: 55.9533, longitude: -3.1883 },
    { countryCode: 'FR', placeName: 'Paris', arriveOn: '2019-05-06', leaveOn: '2019-05-12' },
    // A place the map doesn't have: left out
    { countryCode: 'ZZ', placeName: 'Nowhere', arriveOn: '2019-05-07' },
  ],
};

describe('importing from Polarsteps', () => {
  let owner;
  let viewer;
  let stranger;
  let map;
  let tripId;
  const importTrips = (who, trips) => who.agent.post(`/api/maps/${map.id}/imports/polarsteps`).send({ trips });
  const imported = (who) => who.agent.get(`/api/maps/${map.id}/imports/polarsteps`);

  beforeAll(async () => {
    [owner, viewer, stranger] = await Promise.all(['ImportOwner', 'ImportViewer', 'ImportStranger'].map((n) => signUp(n)));
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    // France first visited later than the trip: the import makes it earlier
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/FR`).send({ status: 'VISITED', firstVisitedOn: '2021-01-01' })).status).toBe(200);
  });

  it('imports a trip with its stops, its countries visited and first visits', async () => {
    const res = await importTrips(owner, [TRIP]);
    expect(res.status).toBe(201);
    const [result] = data(res).trips;
    expect(result).toMatchObject({ key: TRIP.key, created: true });
    tripId = result.tripId;

    const trip = await prisma.trip.findUnique({ where: { id: tripId }, include: { stops: { orderBy: { position: 'asc' } }, travellers: true } });
    expect(trip).toMatchObject({ title: 'Britain and France', status: 'COMPLETED', importedFrom: TRIP.key });
    expect(trip.stops.map((s) => [s.countryCode, s.placeName])).toEqual([
      ['XC', 'Edinburgh'],
      ['FR', 'Paris'],
    ]);
    // The importer's own traveller went
    expect(trip.travellers).toHaveLength(1);

    const visits = await prisma.countryVisit.findMany({ where: { mapId: map.id }, select: { countryCode: true, firstVisitedOn: true } });
    const byCode = Object.fromEntries(visits.map((v) => [v.countryCode, v.firstVisitedOn?.toISOString().slice(0, 10) ?? null]));
    expect(byCode.XC).toBe('2019-05-01');
    expect(byCode.FR).toBe('2019-05-06');
  });

  it('never imports the same trip twice', async () => {
    const res = await importTrips(owner, [TRIP]);
    expect(res.status).toBe(200);
    expect(data(res).trips).toEqual([{ key: TRIP.key, tripId, created: false }]);
    expect(await prisma.trip.count({ where: { mapId: map.id, importedFrom: TRIP.key } })).toBe(1);
  });

  it('takes photos and stories with their keys, once each', async () => {
    const photo = await uploadPhoto(owner.agent, map.id, { tripId, countryCode: 'FR', importedFrom: 'polarsteps:photo:98177523/IMG_1.jpg' });
    expect(photo.status).toBe(201);
    const again = await uploadPhoto(owner.agent, map.id, { tripId, countryCode: 'FR', importedFrom: 'polarsteps:photo:98177523/IMG_1.jpg' });
    expect(again.status).toBe(409);
    expect(await prisma.photo.count({ where: { mapId: map.id } })).toBe(1);
    expect((await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', importedFrom: 'polarsteps:trip:1' })).status).toBe(400);

    const story = {
      kind: 'SAW_OR_DID',
      title: 'Eiffel Tower at night',
      text: 'Sparkling on the hour.',
      countryCode: 'FR',
      happenedOn: '2019-05-07',
      tripId,
      photoIds: [data(photo).photo.id],
      importedFrom: 'polarsteps:moment:98177523',
    };
    expect((await owner.agent.post(`/api/maps/${map.id}/moments`).send(story)).status).toBe(201);
    expect((await owner.agent.post(`/api/maps/${map.id}/moments`).send(story)).status).toBe(409);

    expect(data(await imported(owner))).toEqual({
      trips: [{ key: TRIP.key, tripId }],
      photos: ['polarsteps:photo:98177523/IMG_1.jpg'],
      moments: ['polarsteps:moment:98177523'],
    });
  });

  // 1 Jan 2027, the browser test run's finding 36: the distance travelled stayed put after
  // "Portugal by train" (Lisbon, then Porto) came in, both stops on Portugal's pin
  it('counts an imported trip’s leg between its towns in the distance travelled; a planned one adds nothing', async () => {
    const distance = async () => data(await owner.agent.get(`/api/maps/${map.id}/stats`)).stats.distanceKm;
    const before = await distance();
    const byTrain = {
      key: 'polarsteps:trip:20230501',
      title: 'Portugal by train',
      status: 'COMPLETED',
      startDate: '2023-05-01',
      endDate: '2023-05-06',
      stops: [
        { countryCode: 'PT', placeName: 'Lisbon', arriveOn: '2023-05-01', latitude: 38.7223, longitude: -9.1393 },
        { countryCode: 'PT', placeName: 'Porto', arriveOn: '2023-05-04', latitude: 41.1579, longitude: -8.6291 },
      ],
    };
    expect((await importTrips(owner, [byTrain])).status).toBe(201);
    // The map has no home, so the trip's leg alone: Lisbon to Porto is about 275 km
    const after = await distance();
    expect(after - before).toBeGreaterThan(250);
    expect(after - before).toBeLessThan(300);

    // A trip still to come isn't travelled yet
    const planned = { ...byTrain, key: 'polarsteps:trip:20270601', title: 'Spain next summer', status: 'PLANNED', startDate: '2027-06-01', endDate: '2027-06-10' };
    planned.stops = [
      { countryCode: 'ES', placeName: 'Madrid', arriveOn: '2027-06-01' },
      { countryCode: 'ES', placeName: 'Barcelona', arriveOn: '2027-06-05' },
    ];
    expect((await importTrips(owner, [planned])).status).toBe(201);
    expect(await distance()).toBe(after);
  });

  // 2 Jan 2027, the user: "yes keep the exact spot for imported stops". Sintra is no town the
  // site knows (no capital, no airport): without its spot it would count nothing
  it('keeps each step’s exact spot, counts the distance from it, and sends it to editors only', async () => {
    const distance = async () => data(await owner.agent.get(`/api/maps/${map.id}/stats`)).stats.distanceKm;
    const before = await distance();
    const LISBON = { latitude: 38.7223, longitude: -9.1393 };
    const SINTRA = { latitude: 38.7975, longitude: -9.3904 };
    const dayOut = {
      key: 'polarsteps:trip:20240301',
      title: 'Sintra day out',
      status: 'COMPLETED',
      startDate: '2024-03-01',
      endDate: '2024-03-01',
      stops: [
        { countryCode: 'PT', placeName: 'Lisbon', arriveOn: '2024-03-01', ...LISBON },
        { countryCode: 'PT', placeName: 'Sintra', arriveOn: '2024-03-01', ...SINTRA },
        // Half a spot is no spot
        { countryCode: 'PT', placeName: 'Cabo da Roca', arriveOn: '2024-03-01', latitude: 38.7804 },
      ],
    };
    const res = await importTrips(owner, [dayOut]);
    expect(res.status).toBe(201);
    const dayOutId = data(res).trips[0].tripId;

    const rows = await prisma.tripStop.findMany({ where: { tripId: dayOutId }, orderBy: { position: 'asc' }, select: { placeName: true, latitude: true, longitude: true } });
    expect(rows).toEqual([
      { placeName: 'Lisbon', ...LISBON },
      { placeName: 'Sintra', ...SINTRA },
      { placeName: 'Cabo da Roca', latitude: null, longitude: null },
    ]);

    // No home: Lisbon to Sintra, spot to spot (about 23 km); Cabo da Roca, with no spot and no town of
    // that name, is passed over. The total is rounded, so within a kilometre
    const { distanceKm } = await import('../../src/utils/distance.js');
    const leg = distanceKm(LISBON, SINTRA);
    expect(leg).toBeGreaterThan(20);
    expect(Math.abs((await distance()) - before - leg)).toBeLessThanOrEqual(1);

    // GPS, as a photo's location: the owner gets it, a viewer never does, not even as null
    const stopsFor = async (who) => data(await who.agent.get(`/api/trips/${dayOutId}`)).trip.stops;
    expect((await stopsFor(owner)).map((s) => [s.placeName, s.latitude, s.longitude])).toEqual([
      ['Lisbon', LISBON.latitude, LISBON.longitude],
      ['Sintra', SINTRA.latitude, SINTRA.longitude],
      ['Cabo da Roca', null, null],
    ]);
    const seen = await stopsFor(viewer);
    expect(seen.map((s) => s.placeName)).toEqual(['Lisbon', 'Sintra', 'Cabo da Roca']);
    for (const s of seen) {
      expect('latitude' in s).toBe(false);
      expect('longitude' in s).toBe(false);
    }
  });

  it('is for editors: a viewer gets a 403, a stranger a 404, a bad import a 400', async () => {
    expect((await importTrips(viewer, [TRIP])).status).toBe(403);
    expect((await imported(viewer)).status).toBe(403);
    expect((await importTrips(stranger, [TRIP])).status).toBe(404);
    expect((await importTrips(owner, [{ ...TRIP, key: 'nope' }])).status).toBe(400);
  });
});
