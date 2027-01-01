// "Your year in travel" (docs/API.md "Year in travel"): one year of a map, counting what the
// caller may see: the owner hidden photos and moments too, a viewer never; strangers get a 404.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const EIFFEL = { latitude: 48.8584, longitude: 2.2945 };

describe('year in travel', () => {
  let owner;
  let viewer;
  let stranger;
  let map;
  let flown2025;
  const recapOf = (who, year) => who.agent.get(`/api/maps/${map.id}/recap/${year}`);

  beforeAll(async () => {
    [owner, viewer, stranger] = await Promise.all(['RecapOwner', 'RecapViewer', 'RecapStranger'].map((n) => signUp(n)));
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);

    // 2025: Paris (a stamp at the Eiffel Tower), Japan twice, one hidden photo of Peru
    const paris = data(await uploadPhoto(owner.agent, map.id, { ...EIFFEL, takenAt: '2025-05-02T10:00:00.000Z' })).photo;
    const eiffel = paris.landmarks.find((l) => l.name.includes('Eiffel'));
    expect((await owner.agent.patch(`/api/photos/${paris.id}/landmarks/${eiffel.id}`).send({ confirmed: true })).status).toBe(200);
    await uploadPhoto(owner.agent, map.id, { countryCode: 'JP', takenAt: '2025-10-01T09:00:00.000Z' });
    await uploadPhoto(owner.agent, map.id, { countryCode: 'JP', takenAt: '2025-10-03T09:00:00.000Z' });
    // Peru first visited long before, so its hidden photo shows a viewer nothing of 2025 (a photo
    // dates its country's first visit where it's earlier; 22 Dec 2026)
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/PE`).send({ status: 'VISITED', firstVisitedOn: '2019-04-01' })).status).toBe(200);
    const peru = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'PE', takenAt: '2025-12-30T09:00:00.000Z' })).photo;
    expect((await owner.agent.patch(`/api/photos/${peru.id}`).send({ hidden: true })).status).toBe(200);
    // 2024: one photo in Spain
    await uploadPhoto(owner.agent, map.id, { countryCode: 'ES', takenAt: '2024-08-01T09:00:00.000Z' });

    // A completed trip to Italy in 2025, a planned one to Iceland (never counted)
    const italy = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Rome', startDate: '2025-03-01', endDate: '2025-03-05' })).trip;
    expect((await owner.agent.post(`/api/trips/${italy.id}/stops`).send({ countryCode: 'IT', arriveOn: '2025-03-01' })).status).toBe(201);
    // Rome, then Milan by train (22 Dec 2026: the km between a trip's stops, however travelled)
    expect((await owner.agent.post(`/api/trips/${italy.id}/stops`).send({ countryCode: 'IT', placeName: 'Rome', arriveOn: '2025-03-02' })).status).toBe(201);
    expect((await owner.agent.post(`/api/trips/${italy.id}/stops`).send({ countryCode: 'IT', placeName: 'Milan', arriveOn: '2025-03-04' })).status).toBe(201);
    expect((await owner.agent.patch(`/api/trips/${italy.id}`).send({ status: 'COMPLETED' })).status).toBe(200);
    const iceland = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Iceland', startDate: '2025-09-01', endDate: '2025-09-08' })).trip;
    expect((await owner.agent.post(`/api/trips/${iceland.id}/stops`).send({ countryCode: 'IS' })).status).toBe(201);

    // Japan first visited in 2025; a moment in Portugal; a hidden one in Greece
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/JP`).send({ status: 'VISITED', firstVisitedOn: '2025-10-01' })).status).toBe(200);
    expect((await owner.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', title: 'Tram 28', countryCode: 'PT', happenedOn: '2025-06-01' })).status).toBe(201);
    const greece = data(await owner.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', title: 'Secret', countryCode: 'GR', happenedOn: '2025-07-01' })).moment;
    expect((await owner.agent.patch(`/api/moments/${greece.id}`).send({ hidden: true })).status).toBe(200);

    // The flight log: two flights in 2025 (three airports, two airlines), one in 2024 with no
    // airline; Life's One Shots: one seen in 2025, one in 2024 (no country, so no place changes)
    const logged = await owner.agent.post(`/api/maps/${map.id}/flights`).send({
      flights: [
        { from: 'LHR', to: 'FCO', flownOn: '2025-03-01', carrier: 'BA', flightNumber: '548' },
        { from: 'FCO', to: 'CDG', flownOn: '2025-03-05', carrier: 'AZ', flightNumber: '318' },
        { from: 'MAD', to: 'LHR', flownOn: '2024-08-02' },
      ],
    });
    expect(logged.status).toBe(201);
    flown2025 = data(logged)
      .flights.filter((f) => String(f.flownOn).startsWith('2025'))
      .reduce((sum, f) => sum + f.distanceKm, 0);
    expect(flown2025).toBeGreaterThan(0);
    expect((await owner.agent.put(`/api/maps/${map.id}/one-shots/leopard`).send({ seenOn: '2025-08-10' })).status).toBe(201);
    expect((await owner.agent.put(`/api/maps/${map.id}/one-shots/lion`).send({ seenOn: '2024' })).status).toBe(201);
  });

  it('counts the owner’s year, hidden things included', async () => {
    const res = await recapOf(owner, 2025);
    expect(res.status).toBe(200);
    const { recap } = data(res);
    expect(recap.year).toBe(2025);
    expect(recap.years).toEqual(expect.arrayContaining([2025, 2024]));
    expect(recap.places).toEqual(['FR', 'GR', 'IT', 'JP', 'PE', 'PT']);
    expect(recap.countries).toBe(6);
    // France too: its photo at the Eiffel Tower dated its first visit (22 Dec 2026). Italy too:
    // its completed Rome trip's stop now dates its first visit (2 Jan 2027, the browser test
    // run's finding 22: trips and flights set "First went")
    expect(recap.newCountries).toEqual(['FR', 'IT', 'JP']);
    expect(recap.photos).toBe(4);
    expect(recap.topCountries[0]).toEqual({ countryCode: 'JP', photos: 2 });
    expect(recap.trips.map((t) => t.title)).toEqual(['Rome']);
    // Each trip's countries and the day each place was first reached (22 Dec 2026, the year cover
    // share cards): a photo, a trip's first stop, a moment
    expect(recap.trips[0].countryCodes).toEqual(['IT']);
    // France's first day is the Rome–Paris flight's landing, 5 Mar 2025, before its May photo
    // (2 Jan 2027, the browser test run's finding 22: flights set "First went")
    expect(recap.firstReached).toEqual([
      { countryCode: 'FR', on: '2025-03-05' },
      { countryCode: 'GR', on: '2025-07-01' },
      { countryCode: 'IT', on: '2025-03-01' },
      { countryCode: 'JP', on: '2025-10-01' },
      { countryCode: 'PE', on: '2025-12-30' },
      { countryCode: 'PT', on: '2025-06-01' },
    ]);
    expect(recap.moments).toBe(2);
    // The moments listed too (22 Dec 2026), by date, the owner's hidden one with them
    expect(recap.momentList).toEqual([
      expect.objectContaining({ kind: 'SAW_OR_DID', title: 'Tram 28', happenedOn: '2025-06-01', countryCode: 'PT' }),
      expect.objectContaining({ title: 'Secret', happenedOn: '2025-07-01', countryCode: 'GR' }),
    ]);
    expect(Object.keys(recap.momentList[0]).sort()).toEqual(['countryCode', 'datePrecision', 'happenedOn', 'id', 'kind', 'title']);
    expect(recap.stamps.count).toBe(1);
    expect(recap.stamps.landmarks[0].name).toContain('Eiffel');
    // A photo from each country with photos, with its display copy
    expect(recap.highlights.map((p) => p.countryCode).sort()).toEqual(['FR', 'JP', 'PE']);
    expect(recap.highlights.every((p) => p.displayUrl)).toBe(true);
    // The year's flights and One Shots, for its numbers (22 Dec 2026)
    expect(recap.flights).toEqual({ count: 2, distanceKm: flown2025, airports: 3, airlines: 2 });
    expect(recap.oneShots).toBe(1);
    // Rome to Milan (Malpensa), about 513 km (the trip's first stop, Italy alone, passed over: it has places there)
    expect(recap.tripDistanceKm).toBeGreaterThan(450);
    expect(recap.tripDistanceKm).toBeLessThan(540);
    // The distance travelled, the statistics' rule kept to the year (2 Jan 2027): the flights and
    // the leg not flown; the map has no home, so no legs from home and no places home and back
    expect(recap.distanceKm).toBe(flown2025 + recap.tripDistanceKm);
  });

  it('a viewer never sees the hidden photo or moment', async () => {
    const { recap } = data(await recapOf(viewer, 2025));
    expect(recap.places).toEqual(['FR', 'IT', 'JP', 'PT']);
    expect(recap.firstReached.map((row) => row.countryCode)).toEqual(['FR', 'IT', 'JP', 'PT']);
    expect(recap.photos).toBe(3);
    expect(recap.moments).toBe(1);
    expect(recap.momentList.map((m) => m.title)).toEqual(['Tram 28']);
    expect(recap.highlights.map((p) => p.countryCode)).not.toContain('PE');
    // The flight log and One Shots have nothing hidden
    expect(recap.flights.count).toBe(2);
    expect(recap.oneShots).toBe(1);
    expect(recap.tripDistanceKm).toBeGreaterThan(450);
  });

  it('another year has its own; an empty one is empty', async () => {
    const last = data(await recapOf(owner, 2024)).recap;
    expect(last).toMatchObject({ places: ['ES'], photos: 1, trips: [], flights: { count: 1, airports: 2, airlines: 0 }, oneShots: 1, tripDistanceKm: 0 });
    // Its one flight is its whole distance
    expect(last.distanceKm).toBe(last.flights.distanceKm);
    expect(data(await recapOf(owner, 2001)).recap).toMatchObject({ places: [], photos: 0, countries: 0, flights: { count: 0, distanceKm: 0 }, oneShots: 0 });
  });

  it('refuses a bad year, and a stranger gets a 404', async () => {
    expect((await recapOf(owner, 'abcd')).status).toBe(400);
    expect((await recapOf(owner, 3000)).status).toBe(400);
    expect((await recapOf(stranger, 2025)).status).toBe(404);
  });

  // 8 Dec 2026, the user's wish: the year since a birthday (here 1 June 2025 to 31 May 2026)
  describe('between two days', () => {
    const rangeOf = (who, from, to) => who.agent.get(`/api/maps/${map.id}/recap`).query({ from, to });

    it('counts what the days hold, as the year does, with no year', async () => {
      const res = await rangeOf(owner, '2025-06-01', '2026-06-01');
      expect(res.status).toBe(200);
      const { recap } = data(res);
      expect(recap).toMatchObject({ year: null, from: '2025-06-01', to: '2026-06-01' });
      expect(recap.years).toBeUndefined();
      // Not Paris (May) or Rome (March): Japan, the hidden Peru, Portugal's moment, the hidden Greece
      expect(recap.places).toEqual(['GR', 'JP', 'PE', 'PT']);
      expect(recap.photos).toBe(3);
      expect(recap.trips).toEqual([]);
      expect(recap.stamps.count).toBe(0);
      expect(recap.newCountries).toEqual(['JP']);
    });

    it('a viewer never sees the hidden photo or moment', async () => {
      const { recap } = data(await rangeOf(viewer, '2025-06-01', '2026-06-01'));
      expect(recap.places).toEqual(['JP', 'PT']);
      expect(recap.photos).toBe(2);
    });

    it('refuses days that aren’t a range of up to a year, and a stranger gets a 404', async () => {
      expect((await owner.agent.get(`/api/maps/${map.id}/recap`)).status).toBe(400);
      expect((await rangeOf(owner, '2026-06-01', '2025-06-01')).status).toBe(400);
      expect((await rangeOf(owner, '2024-01-01', '2025-06-01')).status).toBe(400);
      expect((await rangeOf(owner, '2025-06-31', '2026-06-01')).status).toBe(400);
      expect((await rangeOf(stranger, '2025-06-01', '2026-06-01')).status).toBe(404);
    });
  });

  // The slideshow of the year's photos: the photo list between two days (shotFrom, shotTo)
  describe('the photos shot between two days', () => {
    const listOf = (who, query) => who.agent.get(`/api/maps/${map.id}/photos`).query({ order: 'taken', ...query });

    it('lists only those, oldest first, as the caller may see them', async () => {
      const own = data(await listOf(owner, { shotFrom: '2025-01-01', shotTo: '2026-01-01' })).photos;
      expect(own.map((p) => p.countryCode)).toEqual(['FR', 'JP', 'JP', 'PE']);
      const seen = data(await listOf(viewer, { shotFrom: '2025-01-01', shotTo: '2026-01-01' })).photos;
      expect(seen.map((p) => p.countryCode)).toEqual(['FR', 'JP', 'JP']);
      // The last day isn't included; either end alone works
      expect(data(await listOf(owner, { shotFrom: '2025-10-01', shotTo: '2025-10-03' })).photos).toHaveLength(1);
      expect(data(await listOf(owner, { shotTo: '2025-01-01' })).photos.map((p) => p.countryCode)).toEqual(['ES']);
      expect(data(await listOf(owner, { shotFrom: '2025-12-01' })).photos.map((p) => p.countryCode)).toEqual(['PE']);
    });

    it('refuses a day that isn’t one', async () => {
      expect((await listOf(owner, { shotFrom: '2025-13-01' })).status).toBe(400);
      expect((await listOf(owner, { shotTo: 'last year' })).status).toBe(400);
    });
  });
});
