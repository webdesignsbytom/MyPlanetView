// The passport (docs/API.md, "Passport"): a page per country in the order they were first
// visited, a stamp per landmark with a confirmed photo, the photo a stamp shows, and what
// viewers and share links see.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { ORIGINAL_SIZES, anon, cleanUp, data, defaultMapOf, givePlan, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const EIFFEL = { latitude: 48.8583, longitude: 2.29448 };

describe('the passport', () => {
  let owner;
  let viewer;
  let stranger;
  let map;
  let eiffelId;
  let first;
  let second;

  const passportOf = async (agent) => {
    const res = await agent.get(`/api/maps/${map.id}/passport`);
    expect(res.status).toBe(200);
    return data(res).passport;
  };
  const pageOf = (passport, code) => passport.pages.find((p) => p.countryCode === code);
  const eiffelStamp = (passport) => pageOf(passport, 'FR')?.stamps.find((s) => s.name === 'Eiffel Tower');
  const confirm = (photoId) => owner.agent.patch(`/api/photos/${photoId}/landmarks/${eiffelId}`).send({ confirmed: true });

  beforeAll(async () => {
    owner = await signUp('PassportOwner');
    viewer = await signUp('PassportViewer');
    stranger = await signUp('PassportStranger');
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    eiffelId = data(await owner.agent.get('/api/landmarks?country=FR')).landmarks.find((l) => l.name === 'Eiffel Tower').id;
  });

  it('stamps a landmark only once a photo of it is confirmed', async () => {
    const res = await uploadPhoto(owner.agent, map.id, { ...EIFFEL, takenAt: '2025-04-02T09:30:00.000Z' });
    expect(res.status).toBe(201);
    first = data(res).photo;

    // The photo marks France visited, but a GPS suggestion isn't a stamp yet
    let passport = await passportOf(owner.agent);
    expect(pageOf(passport, 'FR')).toMatchObject({ status: 'VISITED', enteredOn: '2025-04-02', stamps: [] });
    expect(pageOf(passport, 'FR').toStamp.map((l) => l.name)).toContain('Eiffel Tower');

    expect((await confirm(first.id)).status).toBe(200);
    passport = await passportOf(owner.agent);
    expect(eiffelStamp(passport)).toMatchObject({ landmarkId: eiffelId, stampedOn: '2025-04-02', photoCount: 1, photoChosen: false });
    expect(eiffelStamp(passport).photo).toMatchObject({ id: first.id, thumbUrl: expect.any(String) });
    expect(pageOf(passport, 'FR').toStamp.map((l) => l.name)).not.toContain('Eiffel Tower');
    expect(passport.totals).toMatchObject({ countries: 1, landmarks: 1 });
    expect(passport.map).toMatchObject({ id: map.id, ownerName: 'PassportOwner' });
    // The match remembers its map and when it was confirmed
    expect(await prisma.photoLandmark.findFirst({ where: { photoId: first.id, landmarkId: eiffelId } })).toMatchObject({
      mapId: map.id,
      confirmed: true,
      confirmedAt: expect.any(Date),
    });
  });

  it('orders the pages by first visit, and leaves out "want to go"', async () => {
    await owner.agent.put(`/api/maps/${map.id}/visits/JP`).send({ status: 'VISITED', firstVisitedOn: '2019-03-01' });
    await owner.agent.put(`/api/maps/${map.id}/visits/IS`).send({ status: 'WANT_TO_GO' });
    const passport = await passportOf(owner.agent);
    expect(passport.pages.map((p) => p.countryCode)).toEqual(['JP', 'FR']);
    expect(pageOf(passport, 'JP')).toMatchObject({ enteredOn: '2019-03-01', stamps: [] });
  });

  // 24 Nov 2026, the user's report: Japan, marked visited today (so dated today), came before
  // places marked earlier today with no date; and a country lived in long before its first photo
  // came after places visited since
  it('keeps the pages in the order visited: undated ones on the day they were marked, a first visit before its photos', async () => {
    const today = new Date().toISOString().slice(0, 10);
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/DO`).send({ status: 'VISITED' })).status).toBe(200);
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/DZ`).send({ status: 'VISITED' })).status).toBe(200);
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/KE`).send({ status: 'VISITED', firstVisitedOn: today })).status).toBe(200);
    // France, first visited in 2000, long before its photo
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/FR`).send({ status: 'VISITED', firstVisitedOn: '2000-01-01' })).status).toBe(200);
    // Iceland, a wish since the test before, visited today: marked now, so after Kenya
    const iceland = await owner.agent.put(`/api/maps/${map.id}/visits/IS`).send({ status: 'VISITED', firstVisitedOn: today });
    expect(iceland.status).toBe(200);
    expect(Date.parse(data(iceland).visit.markedAt)).toBeGreaterThan(Date.now() - 60_000);
    const passport = await passportOf(owner.agent);
    expect(passport.pages.map((p) => p.countryCode)).toEqual(['FR', 'JP', 'DO', 'DZ', 'KE', 'IS']);
    expect(pageOf(passport, 'FR').enteredOn).toBe('2000-01-01');
    // Undated pages still say so
    expect(pageOf(passport, 'DO').enteredOn).toBeNull();
    // The map's reply says when each was marked
    const visits = data(await owner.agent.get(`/api/maps/${map.id}`)).map.visits;
    expect(visits.every((v) => typeof v.markedAt === 'string')).toBe(true);

    for (const code of ['DO', 'DZ', 'KE']) await owner.agent.delete(`/api/maps/${map.id}/visits/${code}`);
    await owner.agent.put(`/api/maps/${map.id}/visits/IS`).send({ status: 'WANT_TO_GO', firstVisitedOn: null });
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/FR`).send({ status: 'VISITED', firstVisitedOn: null })).status).toBe(200);
  });

  it('shows the photo an editor picks, and never a hidden one below editor', async () => {
    second = data(await uploadPhoto(owner.agent, map.id, { ...EIFFEL, takenAt: '2026-01-05T12:00:00.000Z' })).photo;
    expect((await confirm(second.id)).status).toBe(200);
    expect(eiffelStamp(await passportOf(owner.agent))).toMatchObject({ photoCount: 2, photo: { id: first.id } });

    const url = `/api/maps/${map.id}/passport/stamps/${eiffelId}/photo`;
    expect((await owner.agent.put(url).send({ photoId: second.id })).status).toBe(200);
    expect(eiffelStamp(await passportOf(owner.agent))).toMatchObject({ photo: { id: second.id }, photoChosen: true });
    expect(eiffelStamp(await passportOf(viewer.agent))).toMatchObject({ photo: { id: second.id } });
    expect(eiffelStamp(await passportOf(viewer.agent))).not.toHaveProperty('photoChosen');

    // Hidden: the viewer gets the earliest photo they can see, and the count leaves it out
    await owner.agent.patch(`/api/photos/${second.id}`).send({ hidden: true });
    expect(eiffelStamp(await passportOf(viewer.agent))).toMatchObject({ photo: { id: first.id }, photoCount: 1 });
    expect(eiffelStamp(await passportOf(owner.agent))).toMatchObject({ photo: { id: second.id }, photoCount: 2 });

    // Every photo of it hidden: no stamp for the viewer, but the landmark is still listed
    await owner.agent.patch(`/api/photos/${first.id}`).send({ hidden: true });
    const forViewer = await passportOf(viewer.agent);
    expect(eiffelStamp(forViewer)).toBeUndefined();
    expect(forViewer.totals.landmarks).toBe(0);
    // The owner asks for it as a viewer sees it (the passport video, job 8): the same
    const asViewer = data(await owner.agent.get(`/api/maps/${map.id}/passport?as=viewer`)).passport;
    expect(eiffelStamp(asViewer)).toBeUndefined();
    expect(asViewer.totals.landmarks).toBe(0);
    expect(asViewer.map.canEdit).toBe(false);
    // A viewer asking so sees what they always see, and a stranger still nothing
    expect((await viewer.agent.get(`/api/maps/${map.id}/passport?as=viewer`)).status).toBe(200);
    expect((await stranger.agent.get(`/api/maps/${map.id}/passport?as=viewer`)).status).toBe(404);
    await owner.agent.patch(`/api/photos/${first.id}`).send({ hidden: false });
    await owner.agent.patch(`/api/photos/${second.id}`).send({ hidden: false });

    // Back to the earliest
    expect((await owner.agent.delete(url)).status).toBe(200);
    expect(eiffelStamp(await passportOf(owner.agent))).toMatchObject({ photo: { id: first.id }, photoChosen: false });
  });

  it('only takes a confirmed photo of that landmark, from an editor', async () => {
    const url = `/api/maps/${map.id}/passport/stamps/${eiffelId}/photo`;
    const elsewhere = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'JP' })).photo;
    expect((await owner.agent.put(url).send({ photoId: elsewhere.id })).status).toBe(400);
    expect((await owner.agent.put(url).send({ photoId: 'not-an-id' })).status).toBe(400);
    expect((await viewer.agent.put(url).send({ photoId: first.id })).status).toBe(403);
    expect((await stranger.agent.put(url).send({ photoId: first.id })).status).toBe(404);
    expect((await stranger.agent.get(`/api/maps/${map.id}/passport`)).status).toBe(404);
  });

  it('drops a picked photo with its match', async () => {
    const url = `/api/maps/${map.id}/passport/stamps/${eiffelId}/photo`;
    expect((await owner.agent.put(url).send({ photoId: second.id })).status).toBe(200);
    expect(await prisma.landmarkCover.count({ where: { mapId: map.id } })).toBe(1);
    expect((await owner.agent.delete(`/api/photos/${second.id}/landmarks/${eiffelId}`)).status).toBe(200);
    expect(await prisma.landmarkCover.count({ where: { mapId: map.id } })).toBe(0);
    expect(eiffelStamp(await passportOf(owner.agent))).toMatchObject({ photo: { id: first.id }, photoCount: 1 });
  });

  it('gives a page with only stamps no status, even when it is marked "want to go"', async () => {
    // A landmark in Italy confirmed on a photo placed in France (as at a border)
    const colosseum = data(await owner.agent.get('/api/landmarks?country=IT')).landmarks.find((l) => l.name === 'Colosseum');
    const photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })).photo;
    expect((await owner.agent.post(`/api/photos/${photo.id}/landmarks`).send({ landmarkId: colosseum.id })).status).toBe(201);
    await owner.agent.put(`/api/maps/${map.id}/visits/IT`).send({ status: 'WANT_TO_GO' });
    const italy = (await passportOf(owner.agent)).pages.find((p) => p.countryCode === 'IT');
    expect(italy).toMatchObject({ status: null, stamps: [expect.objectContaining({ name: 'Colosseum' })] });
    await owner.agent.delete(`/api/photos/${photo.id}`);
    await owner.agent.delete(`/api/maps/${map.id}/visits/IT`);
  });

  it('opens through a map link, never a trip link', async () => {
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    const res = await anon().get(`/api/shared/${shareCode}/passport`);
    expect(res.status).toBe(200);
    expect(eiffelStamp(data(res).passport)).toMatchObject({ photo: { id: first.id } });
    expect(eiffelStamp(data(res).passport)).not.toHaveProperty('photoChosen');

    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ startDate: '2019-04-10', endDate: '2019-04-12', title: 'Paris' })).trip;
    await owner.agent.patch(`/api/trips/${trip.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const tripCode = data(await owner.agent.get(`/api/trips/${trip.id}/sharing`)).shareCode;
    expect((await anon().get(`/api/shared/${tripCode}/passport`)).status).toBe(404);
    expect((await anon().get('/api/shared/AAAA-BBBB-CCCC/passport')).status).toBe(404);
  });

  it('wears the owner’s plan on its cover, for everyone who opens it', async () => {
    expect((await passportOf(owner.agent)).map.plan).toEqual({ id: 'FREE', name: 'Economy' });
    await givePlan(owner.user.id, { plan: 'PREMIUM' });
    expect((await passportOf(viewer.agent)).map.plan).toEqual({ id: 'PREMIUM', name: 'First Class' });
    await givePlan(owner.user.id, { plan: 'REGULAR' });
    expect((await passportOf(owner.agent)).map.plan).toEqual({ id: 'REGULAR', name: 'Business' });
  });

  it('shows the moments that happened at a stamped landmark, hidden ones to editors only', async () => {
    // The owner is on Business by now (the test above): the original is kept
    const photo = data(await uploadPhoto(owner.agent, map.id, { ...EIFFEL, takenAt: '2025-06-01T10:00:00.000Z', sizes: ORIGINAL_SIZES })).photo;
    expect((await confirm(photo.id)).status).toBe(200);
    const moment = (title, extra = {}) =>
      owner.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', title, countryCode: 'FR', landmarkId: eiffelId, ...extra });
    expect((await moment('Picnic on the Champ de Mars', { happenedOn: '2025-06-01', datePrecision: 'DAY' })).status).toBe(201);
    expect((await moment('A secret proposal plan', { hidden: true })).status).toBe(201);

    const mine = eiffelStamp(await passportOf(owner.agent)).moments;
    expect(mine.map((m) => m.title)).toEqual(['Picnic on the Champ de Mars', 'A secret proposal plan']);
    expect(mine[0]).toMatchObject({ happenedOn: '2025-06-01', datePrecision: 'DAY', kind: 'SAW_OR_DID' });
    const theirs = eiffelStamp(await passportOf(viewer.agent)).moments;
    expect(theirs.map((m) => m.title)).toEqual(['Picnic on the Champ de Mars']);
  });

  it('lists a landmark’s photos for the stamp picker, whichever country they were placed in', async () => {
    // A photo of the tower placed in Belgium (taken across a border, say), matched by hand
    const border = data(
      await uploadPhoto(owner.agent, map.id, { countryCode: 'BE', takenAt: '2024-01-05T08:00:00.000Z', sizes: ORIGINAL_SIZES })
    ).photo;
    expect((await owner.agent.post(`/api/photos/${border.id}/landmarks`).send({ landmarkId: eiffelId })).status).toBe(201);
    // A GPS suggestion that isn't confirmed doesn't count
    const suggested = data(await uploadPhoto(owner.agent, map.id, { ...EIFFEL, takenAt: '2023-01-01T08:00:00.000Z', sizes: ORIGINAL_SIZES })).photo;

    const listed = async (agent, query = `landmark=${eiffelId}`) => {
      const res = await agent.get(`/api/maps/${map.id}/photos?${query}`);
      expect(res.status).toBe(200);
      return data(res).photos.map((p) => p.id);
    };
    const mine = await listed(owner.agent);
    // Oldest taken first: the Belgian one leads, and the suggestion isn't there
    expect(mine[0]).toBe(border.id);
    expect(mine).toContain(first.id);
    expect(mine).not.toContain(suggested.id);
    const france = await listed(owner.agent, 'country=FR');
    expect(france).not.toContain(border.id);

    // Below editor, hidden photos stay out; a bad id is a 400
    expect((await owner.agent.patch(`/api/photos/${border.id}`).send({ hidden: true })).status).toBe(200);
    expect(await listed(viewer.agent)).not.toContain(border.id);
    expect(await listed(owner.agent)).toContain(border.id);
    expect((await owner.agent.get(`/api/maps/${map.id}/photos?landmark=nope`)).status).toBe(400);
    expect((await stranger.agent.get(`/api/maps/${map.id}/photos?landmark=${eiffelId}`)).status).toBe(404);
  });

  it('names the stamped landmarks with the map, to mark their pins; a hidden photo’s only for editors', async () => {
    const montId = data(await owner.agent.get('/api/landmarks?country=FR')).landmarks.find((l) => l.name === 'Mont-Saint-Michel').id;
    const hiddenPhoto = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', sizes: ORIGINAL_SIZES })).photo;
    expect((await owner.agent.post(`/api/photos/${hiddenPhoto.id}/landmarks`).send({ landmarkId: montId })).status).toBe(201);
    expect((await owner.agent.patch(`/api/photos/${hiddenPhoto.id}`).send({ hidden: true })).status).toBe(200);

    const stampedFor = async (agent) => {
      const res = await agent.get(`/api/maps/${map.id}`);
      expect(res.status).toBe(200);
      return data(res).map.stampedLandmarkIds;
    };
    const mine = await stampedFor(owner.agent);
    expect(mine).toEqual(expect.arrayContaining([eiffelId, montId]));
    expect(data(await owner.agent.get(`/api/maps/${map.id}`)).map.stats.landmarks).toBe(mine.length);
    const theirs = await stampedFor(viewer.agent);
    expect(theirs).toContain(eiffelId);
    expect(theirs).not.toContain(montId);
  });
});

// 16 Dec 2026, the user's wish: more travel stats on the back page, counted as the map's
// statistics count them
describe('the passport’s travel stats', () => {
  let owner;
  let viewer;
  let map;

  beforeAll(async () => {
    [owner, viewer] = await Promise.all([signUp('PassportStatsOwner'), signUp('PassportStatsViewer')]);
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ homeCountryCode: 'GB' })).status).toBe(200);
  });

  const totalsOf = async (agent) => {
    const res = await agent.get(`/api/maps/${map.id}/passport`);
    expect(res.status).toBe(200);
    return data(res).passport.totals;
  };

  it('starts at nothing', async () => {
    expect(await totalsOf(owner.agent)).toMatchObject({ unCountries: 0, capitals: 0, flights: 0, daysAway: 0, distanceKm: 0 });
  });

  it('counts the UN member states, the capitals ticked, the flights, and a completed trip’s days and distance', async () => {
    // France and Greenland visited: France is a UN member, Greenland isn't
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/GL`).send({ status: 'VISITED' })).status).toBe(200);
    expect((await owner.agent.put(`/api/maps/${map.id}/capitals/Q90/been`)).status).toBe(200);
    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Paris', startDate: '2025-06-01', endDate: '2025-06-07' })).trip;
    expect((await owner.agent.post(`/api/trips/${trip.id}/stops`).send({ countryCode: 'FR' })).status).toBe(201);
    expect((await owner.agent.patch(`/api/trips/${trip.id}`).send({ status: 'COMPLETED' })).status).toBe(200);
    const flights = [
      { from: 'LHR', to: 'CDG', flownOn: '2025-06-01' },
      { from: 'CDG', to: 'LHR', flownOn: '2025-06-07' },
    ];
    expect((await owner.agent.post(`/api/maps/${map.id}/flights`).send({ tripId: trip.id, flights })).status).toBe(201);

    const totals = await totalsOf(owner.agent);
    expect(totals).toMatchObject({ countries: 2, unCountries: 1, capitals: 1, flights: 2, daysAway: 7 });
    // The same as the map's statistics: the trip home and back, and Greenland home and back
    const stats = data(await owner.agent.get(`/api/maps/${map.id}`)).map.stats;
    expect(totals.daysAway).toBe(stats.daysAway);
    expect(totals.distanceKm).toBe(stats.distanceKm);
    expect(totals.distanceKm).toBeGreaterThan(4000);
    // Everyone on the map sees the same
    expect(await totalsOf(viewer.agent)).toMatchObject({ unCountries: 1, capitals: 1, flights: 2, daysAway: 7, distanceKm: totals.distanceKm });
  });
});

// 2 Jan 2027, the browser test run: on a map split into the UK's nations the passport's countries
// were one more than the stats' (the UK, marked before its nations, counted beside them). It
// counts as the stats do now (utils/ukNations.js countedCountryCodes); the pages stay as they were
describe('the passport’s countries on a map split into the UK’s nations', () => {
  const passportOf = async (agent, mapId) => data(await agent.get(`/api/maps/${mapId}/passport`)).passport;
  const statsOf = async (agent, mapId) => data(await agent.get(`/api/maps/${mapId}`)).map.stats;
  const mark = async (agent, mapId, codes) => {
    for (const code of codes) expect((await agent.put(`/api/maps/${mapId}/visits/${code}`).send({ status: 'VISITED' })).status).toBe(200);
  };

  it('counts the nations once each and the UK not beside them, as the stats do', async () => {
    const owner = await signUp('PassportSplitOwner');
    const map = await defaultMapOf(owner.agent);
    await prisma.travelMap.update({ where: { id: map.id }, data: { splitUk: true } });
    // The UK marked before its nations were chosen, then England and Scotland, and France
    await mark(owner.agent, map.id, ['GB', 'XE', 'XC', 'FR']);
    const [passport, stats] = await Promise.all([passportOf(owner.agent, map.id), statsOf(owner.agent, map.id)]);
    expect(stats.countries).toBe(3);
    expect(passport.totals.countries).toBe(stats.countries);
    // Each nation keeps its own page, and the UK's page stays
    expect(passport.pages.map((page) => page.countryCode).sort()).toEqual(['FR', 'GB', 'XC', 'XE']);
  });

  it('counts the UK while no nation is marked, as the stats do', async () => {
    const owner = await signUp('PassportSplitUkOnly');
    const map = await defaultMapOf(owner.agent);
    await prisma.travelMap.update({ where: { id: map.id }, data: { splitUk: true } });
    await mark(owner.agent, map.id, ['GB', 'FR']);
    const [passport, stats] = await Promise.all([passportOf(owner.agent, map.id), statsOf(owner.agent, map.id)]);
    expect(stats.countries).toBe(2);
    expect(passport.totals.countries).toBe(2);
  });

  it('leaves a map that isn’t split as it was', async () => {
    const owner = await signUp('PassportWholeUk');
    const map = await defaultMapOf(owner.agent);
    expect((await owner.agent.patch(`/api/maps/${map.id}`).send({ splitUk: false })).status).toBe(200);
    await mark(owner.agent, map.id, ['GB', 'FR', 'JP']);
    const [passport, stats] = await Promise.all([passportOf(owner.agent, map.id), statsOf(owner.agent, map.id)]);
    expect(stats.countries).toBe(3);
    expect(passport.totals.countries).toBe(3);
    expect(passport.pages.map((page) => page.countryCode).sort()).toEqual(['FR', 'GB', 'JP']);
  });
});
