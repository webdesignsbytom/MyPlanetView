// Collecting (docs/API.md "Collecting"): an editor ticks a landmark "been here" (no photo
// needed), which marks its country visited; everyone on the map sees the ticks.
import { readFileSync } from 'node:fs';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

describe('landmarks ticked "been here"', () => {
  let owner;
  let viewer;
  let unverified;
  let map;
  let colosseum;
  const been = (who, landmarkId) => `/api/maps/${map.id}/landmarks/${landmarkId}/been`;
  const ticksOf = async (who) => data(await who.agent.get(`/api/maps/${map.id}`)).map.tickedLandmarkIds;

  beforeAll(async () => {
    [owner, viewer] = await Promise.all([signUp('TickOwner'), signUp('TickViewer')]);
    unverified = await signUp('TickUnverified', { verified: false });
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    colosseum = data(await owner.agent.get('/api/landmarks?country=IT')).landmarks.find((l) => l.name === 'Colosseum');
  });

  it('ticks one, marking its country visited, and everyone on the map sees it', async () => {
    expect(await ticksOf(owner)).toEqual([]);
    const res = await owner.agent.put(been(owner, colosseum.id));
    expect(res.status).toBe(200);
    // Nothing on the map says when (2 Jan 2027: a tick's day, else none)
    expect(data(res)).toEqual({ landmarkId: colosseum.id, been: true, countryCode: 'IT', beenOn: null });
    // Again is fine
    expect((await owner.agent.put(been(owner, colosseum.id))).status).toBe(200);
    expect(await ticksOf(owner)).toEqual([colosseum.id]);
    expect(await ticksOf(viewer)).toEqual([colosseum.id]);
    const visit = await prisma.countryVisit.findFirst({ where: { mapId: map.id, countryCode: 'IT' } });
    expect(visit).toMatchObject({ status: 'VISITED', source: 'MANUAL' });
  });

  it('unticks it; the country stays visited', async () => {
    expect(data(await owner.agent.delete(been(owner, colosseum.id)))).toEqual({ landmarkId: colosseum.id, been: false });
    expect(await ticksOf(owner)).toEqual([]);
    expect(await prisma.countryVisit.count({ where: { mapId: map.id, countryCode: 'IT' } })).toBe(1);
  });

  it('is for editors with a verified email; an unknown landmark is a 404', async () => {
    expect((await viewer.agent.put(been(viewer, colosseum.id))).status).toBe(403);
    const own = await defaultMapOf(unverified.agent);
    expect((await unverified.agent.put(`/api/maps/${own.id}/landmarks/${colosseum.id}/been`)).status).toBe(403);
    expect((await owner.agent.put(been(owner, '00000000-0000-4000-8000-000000000000'))).status).toBe(404);
  });

  // 23 Nov 2026, the user's decision: "both methods should get a stamp in the passport"
  it('stamps the passport, with no photo, and counts as a stamp for the stats and badges', async () => {
    expect((await owner.agent.put(been(owner, colosseum.id))).status).toBe(200);
    const passport = data(await owner.agent.get(`/api/maps/${map.id}/passport`)).passport;
    const stamp = passport.pages.find((p) => p.countryCode === 'IT').stamps.find((s) => s.landmarkId === colosseum.id);
    expect(stamp).toMatchObject({ name: 'Colosseum', ticked: true, photo: null, photoCount: 0, stampedOn: expect.stringMatching(/^\d{4}-\d{2}-\d{2}$/) });
    expect(passport.totals.landmarks).toBe(1);
    expect(passport.totals.unesco).toBe(colosseum.isUnesco ? 1 : 0);
    // The account each traveller is linked to stays out of the reply
    expect(passport.travellers.every((t) => !('userId' in t))).toBe(true);
    // A viewer's passport has it too
    const forViewer = data(await viewer.agent.get(`/api/maps/${map.id}/passport`)).passport;
    expect(forViewer.totals.landmarks).toBe(1);

    const detail = data(await owner.agent.get(`/api/maps/${map.id}`)).map;
    // Stamped by a photo: none; ticked: the Colosseum (the map marks both)
    expect(detail.stampedLandmarkIds).toEqual([]);
    expect(detail.tickedLandmarkIds).toEqual([colosseum.id]);
    expect(detail.stats.landmarks).toBe(1);
    const { badges } = data(await owner.agent.get(`/api/maps/${map.id}/badges`));
    expect(badges.find((b) => b.key === 'landmarks-1')).toMatchObject({ have: 1, need: 1, earnedAt: expect.any(String) });
  });

  it('stamps the map’s one passport, whoever on the map ticked it', async () => {
    const stamps = data(await owner.agent.get(`/api/maps/${map.id}/passport`)).passport.pages.flatMap((p) => p.stamps.map((s) => s.landmarkId));
    expect(stamps).toContain(colosseum.id);
  });

  it('goes in "Your data"', async () => {
    await owner.agent.put(been(owner, colosseum.id));
    const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
    expect(exported.landmarksBeenTo).toEqual([expect.objectContaining({ landmarkId: colosseum.id, name: 'Colosseum', countryCode: 'IT' })]);
  });
});

// 2 Jan 2027, the user: "start adding dates to these landmarks: the year in travel can't count
// "been here" ticks, because they have no date ... so it can count them"
describe('the day a "been here" tick was there', () => {
  let owner;
  let viewer;
  let map;
  let colosseum;
  let farInItaly;
  let eiffel;
  let inJapan;
  let otherInJapan;
  const been = (landmarkId) => `/api/maps/${map.id}/landmarks/${landmarkId}/been`;
  const datesOf = async (who) => data(await who.agent.get(`/api/maps/${map.id}`)).map.tickedLandmarkDates;
  const recapOf = async (year) => data(await owner.agent.get(`/api/maps/${map.id}/recap/${year}`)).recap;

  beforeAll(async () => {
    [owner, viewer] = await Promise.all([signUp('TickDayOwner'), signUp('TickDayViewer')]);
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    const listOf = async (country) => data(await owner.agent.get(`/api/landmarks?country=${country}`)).landmarks;
    const [italy, france, japan] = await Promise.all([listOf('IT'), listOf('FR'), listOf('JP')]);
    colosseum = italy.find((l) => l.name === 'Colosseum');
    // Far from Rome, so a photo at the Colosseum is never matched to it
    farInItaly = italy.find((l) => Math.abs(l.latitude - colosseum.latitude) > 1);
    eiffel = france.find((l) => l.name.includes('Eiffel'));
    [inJapan, otherInJapan] = japan;
    expect([colosseum, farInItaly, eiffel, inJapan, otherInJapan].every(Boolean)).toBe(true);
  });

  it('dates a tick by the earliest photo taken at it (a GPS suggestion is enough)', async () => {
    await uploadPhoto(owner.agent, map.id, { latitude: colosseum.latitude, longitude: colosseum.longitude, takenAt: '2019-07-15T10:00:00.000Z' });
    await uploadPhoto(owner.agent, map.id, { latitude: colosseum.latitude, longitude: colosseum.longitude, takenAt: '2019-07-14T18:00:00.000Z' });
    const res = await owner.agent.put(been(colosseum.id));
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ landmarkId: colosseum.id, been: true, countryCode: 'IT', beenOn: '2019-07-14' });
    expect((await datesOf(owner))[colosseum.id]).toBe('2019-07-14');
  });

  it('else by a completed trip’s stop at it, before its country’s "First went"', async () => {
    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Italy again', startDate: '2021-05-01', endDate: '2021-05-09' })).trip;
    expect((await owner.agent.post(`/api/trips/${trip.id}/stops`).send({ countryCode: 'IT', landmarkId: farInItaly.id, arriveOn: '2021-05-03' })).status).toBe(201);
    expect((await owner.agent.patch(`/api/trips/${trip.id}`).send({ status: 'COMPLETED' })).status).toBe(200);
    // Italy's "First went" is the photos' day, 2019; the stop is the landmark's own
    expect(data(await owner.agent.put(been(farInItaly.id))).beenOn).toBe('2021-05-03');
  });

  it('else by its country’s "First went", when it’s been to', async () => {
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/FR`).send({ status: 'VISITED', firstVisitedOn: '2012-02-04' })).status).toBe(200);
    expect(data(await owner.agent.put(been(eiffel.id))).beenOn).toBe('2012-02-04');
  });

  it('else leaves it empty', async () => {
    expect(data(await owner.agent.put(been(inJapan.id))).beenOn).toBeNull();
    expect(await datesOf(owner)).not.toHaveProperty(inJapan.id);
  });

  it('keeps the day a tick has when it’s ticked again', async () => {
    expect(data(await owner.agent.put(been(colosseum.id))).beenOn).toBe('2019-07-14');
  });

  it('lets an editor set the day by hand, or clear it; viewers see it', async () => {
    const res = await owner.agent.patch(been(inJapan.id)).send({ beenOn: '2003-03-03' });
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ landmarkId: inJapan.id, beenOn: '2003-03-03' });
    expect((await datesOf(viewer))[inJapan.id]).toBe('2003-03-03');
    expect(data(await owner.agent.patch(been(inJapan.id)).send({ beenOn: null }))).toEqual({ landmarkId: inJapan.id, beenOn: null });
    expect(await datesOf(owner)).not.toHaveProperty(inJapan.id);
    expect((await owner.agent.patch(been(inJapan.id)).send({ beenOn: '2003-03-03' })).status).toBe(200);
  });

  it('refuses a day that isn’t one a visit could have, a landmark not ticked, and anyone but an editor', async () => {
    for (const beenOn of ['2020-02-30', 'soon', '1899-12-31', '2999-01-01', undefined]) {
      expect((await owner.agent.patch(been(inJapan.id)).send({ beenOn })).status).toBe(400);
    }
    expect((await owner.agent.patch(been(otherInJapan.id)).send({ beenOn: '2003-03-03' })).status).toBe(404);
    expect((await viewer.agent.patch(been(inJapan.id)).send({ beenOn: '2004-04-04' })).status).toBe(403);
    const unverified = await signUp('TickDayUnverified', { verified: false });
    const own = await defaultMapOf(unverified.agent);
    expect((await unverified.agent.patch(`/api/maps/${own.id}/landmarks/${inJapan.id}/been`).send({ beenOn: '2004-04-04' })).status).toBe(403);
    expect((await datesOf(owner))[inJapan.id]).toBe('2003-03-03');
  });

  it('counts in the year in travel of its day, with the stamps, each landmark once', async () => {
    // The Colosseum's photo match confirmed: a stamp from the year's photos, and a tick that year
    const photo = data(await owner.agent.get(`/api/maps/${map.id}/photos`)).photos.find((p) => p.countryCode === 'IT');
    expect((await owner.agent.patch(`/api/photos/${photo.id}/landmarks/${colosseum.id}`).send({ confirmed: true })).status).toBe(200);
    const year2019 = await recapOf(2019);
    expect(year2019.stamps.count).toBe(1);
    expect(year2019.stamps.landmarks.map((l) => l.id)).toEqual([colosseum.id]);
    // The stop's landmark in 2021, the tick alone in 2012 and 2003 (a place been to that year)
    expect((await recapOf(2021)).stamps.landmarks.map((l) => l.id)).toEqual([farInItaly.id]);
    const year2003 = await recapOf(2003);
    expect(year2003).toMatchObject({ places: ['JP'], countries: 1, stamps: { count: 1 } });
    expect(year2003.firstReached).toEqual([{ countryCode: 'JP', on: '2003-03-03' }]);
    expect(year2003.years).toEqual(expect.arrayContaining([2003, 2012, 2019, 2021]));
    expect((await recapOf(2012)).stamps.landmarks.map((l) => l.id)).toEqual([eiffel.id]);
    // A viewer's year counts it too: nothing on a tick is hidden
    expect(data(await viewer.agent.get(`/api/maps/${map.id}/recap/2003`)).recap.stamps.count).toBe(1);
  });

  // The migration dates the ticks made before it by the same rules, from the map's own rows: run
  // here on this map's ticks with their days taken away, then rolled back
  it('has the migration date older ticks as a new tick is dated', async () => {
    const sql = readFileSync(new URL('../../prisma/migrations/20270102020000_landmark_visit_been_on/migration.sql', import.meta.url), 'utf8');
    const updates = sql
      .split('\n')
      .filter((line) => !line.trim().startsWith('--'))
      .join('\n')
      .split(';')
      .map((statement) => statement.trim())
      .filter((statement) => statement.startsWith('UPDATE'));
    expect(updates).toHaveLength(3);
    const ROLL_BACK = new Error('roll back');
    let days;
    await prisma
      .$transaction(async (tx) => {
        await tx.landmarkVisit.updateMany({ where: { mapId: map.id }, data: { beenOn: null } });
        for (const statement of updates) await tx.$executeRawUnsafe(statement);
        days = Object.fromEntries((await tx.landmarkVisit.findMany({ where: { mapId: map.id }, select: { landmarkId: true, beenOn: true } })).map((row) => [row.landmarkId, row.beenOn ? row.beenOn.toISOString().slice(0, 10) : null]));
        throw ROLL_BACK;
      })
      .catch((err) => {
        if (err !== ROLL_BACK) throw err;
      });
    expect(days).toEqual({ [colosseum.id]: '2019-07-14', [farInItaly.id]: '2021-05-03', [eiffel.id]: '2012-02-04', [inJapan.id]: null });
    // Rolled back: the day set by hand is still there
    expect((await datesOf(owner))[inJapan.id]).toBe('2003-03-03');
  });

  it('dates its passport stamp, and goes in "Your data"', async () => {
    const passport = data(await owner.agent.get(`/api/maps/${map.id}/passport`)).passport;
    const stampOf = (id) => passport.pages.flatMap((p) => p.stamps).find((s) => s.landmarkId === id);
    expect(stampOf(eiffel.id)).toMatchObject({ ticked: true, stampedOn: '2012-02-04' });
    expect(stampOf(inJapan.id)).toMatchObject({ ticked: true, stampedOn: '2003-03-03' });
    const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
    expect(exported.landmarksBeenTo.find((l) => l.landmarkId === eiffel.id)).toMatchObject({ beenOn: '2012-02-04', since: expect.any(String) });
  });
});
