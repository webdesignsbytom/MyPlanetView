// Challenges for almost anything (docs/history/HISTORY.md job 23; docs/API.md "Friends challenges"): the
// measures counted from the maps, all time, hand ticks with photos asked for, "since you last
// looked", what people add with a photo as proof, settling, the win badges and the daily refresh.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';
import { refreshChallenges } from '../../src/services/travel/challenges.js';
import { handOnStartedChallengesInDB } from '../../src/domain/challenges.js';

const DAY_MS = 24 * 60 * 60 * 1000;
const day = (offset) => new Date(Date.now() + offset * DAY_MS).toISOString().slice(0, 10);
const at = (offset) => `${day(offset)}T12:00:00.000Z`;
const SPAN = { startsOn: day(-100), endsOn: day(100) };

afterAll(async () => {
  await cleanUp();
});

const join = (who, challenge, mapId) => who.agent.post(`/api/challenges/join/${challenge.joinCode}`).send({ mapId });
const view = async (who, challenge) => data(await who.agent.get(`/api/challenges/${challenge.id}`)).challenge;
const me = (board) => board.members.find((m) => m.isYou);

describe('challenges for almost anything', () => {
  let ann;
  let bo;
  let annMap;
  let boMap;
  let eiffel;
  let colosseum;

  beforeAll(async () => {
    ann = await signUp('CkAnn');
    bo = await signUp('CkBo');
    annMap = await defaultMapOf(ann.agent);
    boMap = await defaultMapOf(bo.agent);
    const fr = data(await ann.agent.get('/api/landmarks?country=FR')).landmarks;
    eiffel = fr.find((l) => l.name === 'Eiffel Tower');
    colosseum = data(await ann.agent.get('/api/landmarks?country=IT')).landmarks.find((l) => l.name === 'Colosseum');
  });

  describe('all time, counted from the maps', () => {
    let landmarks;

    beforeAll(async () => {
      // Ann: the Eiffel Tower stamped by a photo years ago, the Colosseum ticked by hand
      const photo = data(await uploadPhoto(ann.agent, annMap.id, { countryCode: 'FR', takenAt: at(-2000) })).photo;
      expect((await ann.agent.post(`/api/photos/${photo.id}/landmarks`).send({ landmarkId: eiffel.id })).status).toBe(201);
      expect((await ann.agent.put(`/api/maps/${annMap.id}/landmarks/${colosseum.id}/been`)).status).toBeLessThan(300);
      const res = await ann.agent.post('/api/challenges').send({ title: 'Most landmarks ever', measure: 'LANDMARKS', allTime: true, mapId: annMap.id });
      expect(res.status, JSON.stringify(res.body)).toBe(201);
      landmarks = data(res).challenge;
    });

    it('counts everything on the map, hand ticks too, and says how many a photo backs', () => {
      expect(landmarks).toMatchObject({ allTime: true, startsOn: null, endsOn: null, status: 'RUNNING', finalResultsOn: null });
      expect(me(landmarks)).toMatchObject({ count: 2, provedCount: 1 });
    });

    it('asks for a photo of each hand tick, with where to add it', () => {
      expect(landmarks.unproved.total).toBe(1);
      expect(landmarks.unproved.items).toEqual([{ kind: 'landmark', landmarkId: colosseum.id, name: 'Colosseum', code: 'IT' }]);
    });

    it('counts only what a photo backs when the starter says so', async () => {
      const changed = data(await ann.agent.patch(`/api/challenges/${landmarks.id}`).send({ photosOnly: true })).challenge;
      expect(changed.photosOnly).toBe(true);
      expect(me(changed)).toMatchObject({ count: 1, provedCount: 1 });
      // Still asked for: it would count with a photo
      expect(changed.unproved.total).toBe(1);
      await ann.agent.patch(`/api/challenges/${landmarks.id}`).send({ photosOnly: false });
    });

    it('never becomes a challenge with dates; only its starter finishes it', async () => {
      expect((await ann.agent.patch(`/api/challenges/${landmarks.id}`).send(SPAN)).status).toBe(400);
      expect((await join(bo, landmarks, boMap.id)).status).toBe(201);
      expect((await bo.agent.post(`/api/challenges/${landmarks.id}/finish`)).status).toBe(403);
    });

    describe('since you last looked', () => {
      it('says nothing on a first look, then what changed once seen', async () => {
        expect((await view(ann, landmarks)).news).toBeNull();
        expect((await ann.agent.post(`/api/challenges/${landmarks.id}/seen`)).status).toBe(204);
        expect((await view(ann, landmarks)).news).toBeNull();

        // Bo ticks four landmarks: he goes ahead
        const four = data(await bo.agent.get('/api/landmarks?country=FR')).landmarks.slice(0, 4);
        expect(four).toHaveLength(4);
        for (const landmark of four) expect((await bo.agent.put(`/api/maps/${boMap.id}/landmarks/${landmark.id}/been`)).status).toBeLessThan(300);
        const after = await view(ann, landmarks);
        expect(after.news).toMatchObject({ rankBefore: 1, rankNow: 2, joined: [] });
        expect(after.news.gains).toEqual([expect.objectContaining({ name: 'CkBo', isYou: false })]);
        expect(after.members.find((m) => m.name === 'CkBo').gain).toBeGreaterThan(0);
      });

      it('marks the list from the kept standings, until seen', async () => {
        const listed = data(await ann.agent.get('/api/challenges')).challenges.find((c) => c.id === landmarks.id);
        expect(listed).toMatchObject({ myRank: 2, news: { rankBefore: 1, rankNow: 2 } });
        await ann.agent.post(`/api/challenges/${landmarks.id}/seen`);
        expect(data(await ann.agent.get('/api/challenges')).challenges.find((c) => c.id === landmarks.id).news).toBeNull();
      });

      it('never marks the list for what you did yourself', async () => {
        const another = data(await ann.agent.get('/api/landmarks?country=IT')).landmarks.find((l) => l.id !== colosseum.id);
        const been = `/api/maps/${annMap.id}/landmarks/${another.id}/been`;
        expect((await ann.agent.put(been)).status).toBeLessThan(300);
        // The board says it, as her own gain; the list (and so the site bar's dot) doesn't
        const board = await view(ann, landmarks);
        expect(me(board).count).toBe(3);
        expect(board.news.gains).toEqual([expect.objectContaining({ name: 'CkAnn', isYou: true, gain: 1 })]);
        expect(data(await ann.agent.get('/api/challenges')).challenges.find((c) => c.id === landmarks.id).news).toBeNull();
        // As before, for the rest of the run
        expect((await ann.agent.delete(been)).status).toBeLessThan(300);
        expect(me(await view(ann, landmarks)).count).toBe(2);
      });
    });

    it('settles when its starter finishes it: medals, a result each, and the winner’s badge', async () => {
      const finished = data(await ann.agent.post(`/api/challenges/${landmarks.id}/finish`)).challenge;
      expect(finished).toMatchObject({ settled: true, status: 'ENDED' });
      expect(finished.members.map((m) => [m.name, m.rank, m.medal])).toEqual([
        ['CkBo', 1, 'GOLD'],
        ['CkAnn', 2, 'SILVER'],
      ]);
      expect(finished.result).toMatchObject({ rank: 2, medal: 'SILVER', memberCount: 2, seen: false });
      expect((await ann.agent.post(`/api/challenges/${landmarks.id}/finish`)).status).toBe(409);
      expect((await ann.agent.patch(`/api/challenges/${landmarks.id}`).send({ title: 'Again' })).status).toBe(409);

      // Bo's map earns the first win badge when its badges next load, with its story
      const badges = data(await bo.agent.get(`/api/maps/${boMap.id}/badges`));
      expect(badges.newlyEarned).toContain('challenge-wins-1');
      expect(badges.badges.find((b) => b.key === 'challenge-wins-3')).toMatchObject({ have: 1, need: 3 });
      const story = data(await bo.agent.get(`/api/maps/${boMap.id}/badges/challenge-wins-1`)).story;
      expect(story).toMatchObject({ kind: 'challenges', have: 1, need: 1 });
      expect(story.items).toEqual([{ title: 'Most landmarks ever', measure: 'LANDMARKS', on: day(0), memberCount: 2 }]);
      // Ann's map shows the group (it has counted in one), none earned
      const annBadges = data(await ann.agent.get(`/api/maps/${annMap.id}/badges`)).badges;
      expect(annBadges.find((b) => b.key === 'challenge-wins-1')).toMatchObject({ have: 0, earnedAt: null });

      // Seeing the result once
      await bo.agent.post(`/api/challenges/${landmarks.id}/seen`);
      expect((await view(bo, landmarks)).result).toMatchObject({ medal: 'GOLD', seen: true });
    });

    it('keeps the results when the challenge is deleted, and the badge', async () => {
      expect((await ann.agent.delete(`/api/challenges/${landmarks.id}`)).status).toBe(200);
      expect(await prisma.friendChallengeResult.count({ where: { userId: bo.user.id, medal: 'GOLD' } })).toBe(1);
      const badges = data(await bo.agent.get(`/api/maps/${boMap.id}/badges`)).badges;
      expect(badges.find((b) => b.key === 'challenge-wins-1').earnedAt).not.toBeNull();
    });
  });

  describe('a list to do, each thing ticked with a photo', () => {
    let list;
    let things;
    let annPhoto;

    beforeAll(async () => {
      const res = await ann.agent.post('/api/challenges').send({
        title: 'Do it before we’re 40',
        measure: 'CHECKLIST',
        ...SPAN,
        items: ['The Mongol Rally', 'A zipline', { oneShotKey: 'skydive' }],
        mapId: annMap.id,
      });
      expect(res.status, JSON.stringify(res.body)).toBe(201);
      list = data(res).challenge;
      things = list.items;
      expect((await join(bo, list, boMap.id)).status).toBe(201);
      annPhoto = data(await uploadPhoto(ann.agent, annMap.id, { countryCode: 'MN', takenAt: at(-5) })).photo;
    });

    it('lists its things, all of them the target', () => {
      expect(things.map((t) => [t.title, t.oneShotKey, t.doneByYou, t.doneCount])).toEqual([
        ['The Mongol Rally', null, false, 0],
        ['A zipline', null, false, 0],
        ['A skydive', 'skydive', false, 0],
      ]);
      expect(list).toMatchObject({ target: null, aim: 3 });
    });

    it('takes a photo on your own counting map, shown, from the dates', async () => {
      const add = (who, body) => who.agent.post(`/api/challenges/${list.id}/proofs`).send(body);
      const boPhoto = data(await uploadPhoto(bo.agent, boMap.id, { countryCode: 'MN', takenAt: at(-5) })).photo;
      expect((await add(ann, { photoId: boPhoto.id, itemId: things[0].id })).status).toBe(400);
      const old = data(await uploadPhoto(ann.agent, annMap.id, { countryCode: 'MN', takenAt: at(-500) })).photo;
      expect((await add(ann, { photoId: old.id, itemId: things[0].id })).status).toBe(400);
      const hidden = data(await uploadPhoto(ann.agent, annMap.id, { countryCode: 'MN', takenAt: at(-5) })).photo;
      await ann.agent.patch(`/api/photos/${hidden.id}`).send({ hidden: true });
      expect((await add(ann, { photoId: hidden.id, itemId: things[0].id })).status).toBe(400);
      expect((await add(ann, { photoId: annPhoto.id, amount: 2 })).status).toBe(400);
      expect((await add({ agent: anon() }, { photoId: annPhoto.id, itemId: things[0].id })).status).toBe(401);

      const res = await add(ann, { photoId: annPhoto.id, itemId: things[0].id, note: 'We made it to Ulaanbaatar' });
      expect(res.status, JSON.stringify(res.body)).toBe(201);
      const after = data(res).challenge;
      expect(me(after)).toMatchObject({ count: 1, provedCount: 1 });
      expect(after.items[0]).toMatchObject({ doneByYou: true, doneCount: 1 });
      // Ticked once
      expect((await add(ann, { photoId: annPhoto.id, itemId: things[0].id })).status).toBe(409);
      // The list can't change now someone has ticked a thing
      expect((await ann.agent.patch(`/api/challenges/${list.id}`).send({ items: ['Something else'] })).status).toBe(409);
    });

    it('shows the proof to everyone in it, never where it was taken', async () => {
      const seen = await view(bo, list);
      expect(seen.proofs).toHaveLength(1);
      const [proof] = seen.proofs;
      expect(proof).toMatchObject({ name: 'CkAnn', isYou: false, itemId: things[0].id, note: 'We made it to Ulaanbaatar', amount: null });
      expect(Object.keys(proof.photo).sort()).toEqual(['caption', 'displayUrl', 'height', 'id', 'takenOn', 'thumbUrl', 'width']);
      expect(JSON.stringify(seen)).not.toMatch(/latitude|longitude|countryCode|tripId/);
    });

    it('ticks a One Shot thing from the map, when it has a photo', async () => {
      const boShot = data(await uploadPhoto(bo.agent, boMap.id, { countryCode: 'NZ', takenAt: at(-3) })).photo;
      expect((await bo.agent.put(`/api/maps/${boMap.id}/one-shots/skydive`).send({ seenOn: day(-3), countryCode: 'NZ', photoIds: [boShot.id] })).status).toBe(201);
      const seen = await view(bo, list);
      expect(me(seen).count).toBe(1);
      expect(seen.items[2]).toMatchObject({ doneByYou: true });
    });

    it('takes the result off when its photo is deleted', async () => {
      expect((await ann.agent.delete(`/api/photos/${annPhoto.id}`)).status).toBe(200);
      const after = await view(ann, list);
      expect(me(after).count).toBe(0);
      expect(after.proofs).toHaveLength(0);
    });
  });

  describe('your own results', () => {
    it('adds up each person’s numbers, each with a photo', async () => {
      const res = await bo.agent.post('/api/challenges').send({ title: 'Most dives', measure: 'OWN_RESULTS', resultName: 'dives', ...SPAN, mapId: boMap.id });
      expect(res.status, JSON.stringify(res.body)).toBe(201);
      const dives = data(res).challenge;
      const photo = async () => data(await uploadPhoto(bo.agent, boMap.id, { countryCode: 'EG', takenAt: at(-2) })).photo.id;
      await bo.agent.post(`/api/challenges/${dives.id}/proofs`).send({ photoId: await photo(), amount: 3 });
      const after = data(await bo.agent.post(`/api/challenges/${dives.id}/proofs`).send({ photoId: await photo() })).challenge;
      expect(after).toMatchObject({ resultName: 'dives' });
      expect(me(after).count).toBe(4);
      // One taken off by its owner
      const done = data(await bo.agent.delete(`/api/challenges/${dives.id}/proofs/${after.proofs[0].id}`)).challenge;
      expect(me(done).count).toBe(3);
    });
  });

  describe('distance', () => {
    it('counts km on completed trips in the dates, in km', async () => {
      const cy = await signUp('CkCy');
      const cyMap = await defaultMapOf(cy.agent);
      await cy.agent.patch(`/api/maps/${cyMap.id}`).send({ homeCountryCode: 'GB' });
      const trip = data(await cy.agent.post(`/api/maps/${cyMap.id}/trips`).send({ title: 'Rome', startDate: day(-20), endDate: day(-15) })).trip;
      await cy.agent.post(`/api/trips/${trip.id}/stops`).send({ countryCode: 'IT', landmarkId: colosseum.id });
      expect((await cy.agent.patch(`/api/trips/${trip.id}`).send({ status: 'COMPLETED' })).status).toBe(200);
      const made = data(await cy.agent.post('/api/challenges').send({ title: '1,000 miles', measure: 'DISTANCE', ...SPAN, target: 1609, mapId: cyMap.id })).challenge;
      // The UK's pin to the Colosseum and back: about 3,500 km
      expect(me(made).count).toBeGreaterThan(3000);
      expect(me(made).count).toBeLessThan(4000);
      expect(me(made)).toMatchObject({ reachedTarget: true, provedCount: 0 });
      expect(made.unproved.items).toEqual([{ kind: 'trip', tripId: trip.id, name: 'Rome' }]);
    });
  });

  describe('finishing with dates, and the daily refresh', () => {
    it('settles after its 7 days’ final count, by the daily run or the first look', async () => {
      const res = await ann.agent.post('/api/challenges').send({ title: 'Last year', measure: 'COUNTRIES', startsOn: day(-60), endsOn: day(-30), mapId: annMap.id });
      const past = data(res).challenge;
      expect(past.status).toBe('ENDED');
      // Joining is closed once its last day has gone
      expect((await join(bo, past, boMap.id)).status).toBe(409);
      // Its first look settled it already
      expect(past.settled).toBe(true);

      const fresh = data(await ann.agent.post('/api/challenges').send({ title: 'This month', measure: 'COUNTRIES', startsOn: day(-10), endsOn: day(10), mapId: annMap.id })).challenge;
      await prisma.friendChallenge.update({ where: { id: fresh.id }, data: { startsOn: new Date(day(-40)), endsOn: new Date(day(-20)), countedAt: new Date(0) } });
      const { count } = await refreshChallenges({ budgetMs: 10_000 });
      expect(count).toBeGreaterThan(0);
      const row = await prisma.friendChallenge.findUnique({ where: { id: fresh.id }, select: { settledAt: true } });
      expect(row.settledAt).not.toBeNull();
      expect(await prisma.friendChallengeResult.count({ where: { challengeId: fresh.id } })).toBe(1);
    });
  });

  describe('when a starter’s account goes', () => {
    it('hands each challenge they started to the longest-standing person left in it', async () => {
      const di = await signUp('CkDi');
      const diMap = await defaultMapOf(di.agent);
      const shared = data(await di.agent.post('/api/challenges').send({ title: 'Ours', measure: 'COUNTRIES', allTime: true, mapId: diMap.id })).challenge;
      const alone = data(await di.agent.post('/api/challenges').send({ title: 'Mine alone', measure: 'COUNTRIES', allTime: true, mapId: diMap.id })).challenge;
      expect((await join(bo, shared, boMap.id)).status).toBe(201);
      expect(await handOnStartedChallengesInDB(di.user.id)).toBe(2);
      expect((await prisma.friendChallenge.findUnique({ where: { id: shared.id }, select: { createdById: true } })).createdById).toBe(bo.user.id);
      expect(await prisma.friendChallenge.findUnique({ where: { id: alone.id } })).toBeNull();
    });
  });

  describe('each measure counted from real rows, a photo backing some', () => {
    let em;
    let emMap;
    const board = async (measure, extra = {}) => {
      const res = await em.agent.post('/api/challenges').send({ title: measure, measure, allTime: true, mapId: emMap.id, ...extra });
      expect(res.status, JSON.stringify(res.body)).toBe(201);
      return me(data(res).challenge);
    };

    beforeAll(async () => {
      em = await signUp('CkEm');
      emMap = await defaultMapOf(em.agent);
    });

    it('World Heritage Sites: only the sites among the landmarks', async () => {
      const [site, other] = await Promise.all([
        prisma.landmark.findFirst({ where: { isUnesco: true }, select: { id: true }, orderBy: { slug: 'asc' } }),
        prisma.landmark.findFirst({ where: { isUnesco: false }, select: { id: true }, orderBy: { slug: 'asc' } }),
      ]);
      for (const landmark of [site, other]) expect((await em.agent.put(`/api/maps/${emMap.id}/landmarks/${landmark.id}/been`)).status).toBeLessThan(300);
      expect(await board('LANDMARKS')).toMatchObject({ count: 2, provedCount: 0 });
      expect(await board('WORLD_HERITAGE')).toMatchObject({ count: 1, provedCount: 0 });
    });

    it('capitals: a tick, backed by a photo taken near it', async () => {
      expect((await em.agent.put(`/api/maps/${emMap.id}/capitals/Q90/been`)).status).toBe(200);
      expect(await board('CAPITALS')).toMatchObject({ count: 1, provedCount: 0 });
      await uploadPhoto(em.agent, emMap.id, { latitude: 48.86, longitude: 2.35, takenAt: at(-30) });
      expect(await board('CAPITALS')).toMatchObject({ count: 1, provedCount: 1 });
    });

    // 26 Dec 2026, the user's rule: a country with several capitals counts once
    it('capitals: a country’s second and third capitals add nothing', async () => {
      // Pretoria, Cape Town and Bloemfontein: South Africa, once
      for (const key of ['Q3926', 'Q5465', 'Q37701']) expect((await em.agent.put(`/api/maps/${emMap.id}/capitals/${key}/been`)).status).toBe(200);
      expect(await board('CAPITALS')).toMatchObject({ count: 2, provedCount: 1 });
    });

    it('One Shots: one list or all, backed by the tick’s photos', async () => {
      const lionPhoto = data(await uploadPhoto(em.agent, emMap.id, { countryCode: 'KE', takenAt: at(-40) })).photo;
      expect((await em.agent.put(`/api/maps/${emMap.id}/one-shots/lion`).send({ seenOn: day(-40), countryCode: 'KE', photoIds: [lionPhoto.id] })).status).toBe(201);
      expect((await em.agent.put(`/api/maps/${emMap.id}/one-shots/skydive`).send({ seenOn: day(-41), countryCode: 'NZ' })).status).toBe(201);
      expect(await board('ONE_SHOTS')).toMatchObject({ count: 2, provedCount: 1 });
      expect(await board('ONE_SHOTS', { oneShotList: 'WILDLIFE' })).toMatchObject({ count: 1, provedCount: 1 });
    });

    it('the bucket list: things ticked off, backed by the tick’s photos', async () => {
      const item = data(await em.agent.post(`/api/maps/${emMap.id}/bucket-list`).send({ title: 'See the pyramids' })).item;
      expect((await em.agent.post(`/api/maps/${emMap.id}/moments`).send({ bucketItemId: item.id, countryCode: 'EG', happenedOn: day(-50) })).status).toBe(201);
      expect(await board('BUCKET_LIST')).toMatchObject({ count: 1, provedCount: 0 });
    });

    it('flights: each in the log, a boarding pass backing it', async () => {
      const add = (source, flights) => em.agent.post(`/api/maps/${emMap.id}/flights`).send({ source, flights });
      expect((await add('BOARDING_PASS', [{ from: 'LHR', to: 'CDG', flownOn: day(-60), carrier: 'BA', flightNumber: '304' }])).status).toBe(201);
      expect((await add('MANUAL', [{ from: 'CDG', to: 'LHR', flownOn: day(-55) }])).status).toBe(201);
      expect(await board('FLIGHTS')).toMatchObject({ count: 2, provedCount: 1 });
    });

    it('days away: every day of a completed trip, backed by its photos', async () => {
      const trip = data(await em.agent.post(`/api/maps/${emMap.id}/trips`).send({ title: 'Lisbon', startDate: day(-70), endDate: day(-66) })).trip;
      await em.agent.post(`/api/trips/${trip.id}/stops`).send({ countryCode: 'PT' });
      expect((await em.agent.patch(`/api/trips/${trip.id}`).send({ status: 'COMPLETED' })).status).toBe(200);
      expect(await board('DAYS_AWAY')).toMatchObject({ count: 5, provedCount: 0 });
      await uploadPhoto(em.agent, emMap.id, { countryCode: 'PT', tripId: trip.id, takenAt: at(-68) });
      expect(await board('DAYS_AWAY')).toMatchObject({ count: 5, provedCount: 5 });
    });

    it('countries in the dates: only what happened in them', async () => {
      const dated = await board('COUNTRIES', { allTime: false, startsOn: day(-45), endsOn: day(-35) });
      // Kenya's lion photo (day -40) falls in them; Portugal's trip (day -70), the photo in Paris
      // (day -30) and the places marked by hand today don't. Its dates are over, so its first look
      // settled it: the result keeps the count, never how many have a photo
      expect(dated).toMatchObject({ count: 1, provedCount: null });
    });
  });

  describe('an all-time challenge with a target', () => {
    it('isn’t over while its starter is alone, already past it; it ends once a friend counts', async () => {
      // Ann has a landmark photo from years ago: past a target of 1 the moment it's made
      const made = data(await ann.agent.post('/api/challenges').send({ title: 'First to a landmark', measure: 'LANDMARKS', allTime: true, target: 1, mapId: annMap.id })).challenge;
      expect(made).toMatchObject({ status: 'RUNNING', settled: false });
      expect(me(made)).toMatchObject({ reachedTarget: true });
      // Bo joins: two count, so it's settled, Ann first there
      const joined = data(await join(bo, made, boMap.id)).challenge;
      expect(joined).toMatchObject({ settled: true, status: 'ENDED' });
      expect(joined.members.map((m) => [m.name, m.rank, m.medal])).toEqual([
        ['CkAnn', 1, 'GOLD'],
        ['CkBo', 2, 'SILVER'],
      ]);
    });
  });

  describe('proofs that stop counting, and leaving', () => {
    let fi;
    let fiMap;
    let list;
    const add = (body) => fi.agent.post(`/api/challenges/${list.id}/proofs`).send(body);
    const photoOn = async (mapId) => data(await uploadPhoto(fi.agent, mapId, { countryCode: 'NZ', takenAt: at(-2) })).photo;

    beforeAll(async () => {
      fi = await signUp('CkFi');
      fiMap = await defaultMapOf(fi.agent);
      list = data(await ann.agent.post('/api/challenges').send({ title: 'Jump', measure: 'CHECKLIST', ...SPAN, items: ['A bungee jump', 'A zipline'], mapId: annMap.id })).challenge;
      expect((await join(fi, list, fiMap.id)).status).toBe(201);
    });

    it('lets a thing be proved again once its photo is hidden', async () => {
      const first = await photoOn(fiMap.id);
      expect((await add({ photoId: first.id, itemId: list.items[0].id })).status).toBe(201);
      const second = await photoOn(fiMap.id);
      expect((await add({ photoId: second.id, itemId: list.items[0].id })).status).toBe(409);
      await fi.agent.patch(`/api/photos/${first.id}`).send({ hidden: true });
      expect(me(await view(fi, list)).count).toBe(0);
      const again = await add({ photoId: second.id, itemId: list.items[0].id });
      expect(again.status, JSON.stringify(again.body)).toBe(201);
      expect(me(data(again).challenge).count).toBe(1);
      // Replaced: one proof for the thing
      expect(await prisma.friendChallengeProof.count({ where: { challengeId: list.id, userId: fi.user.id, itemId: list.items[0].id } })).toBe(1);
    });

    it('lets a thing be proved again from another map that now counts', async () => {
      const other = data(await fi.agent.post('/api/maps').send({ name: 'Fi’s other map', groupType: 'SOLO', travellers: [{ name: 'Fi' }] })).map;
      expect((await fi.agent.patch(`/api/challenges/${list.id}/me`).send({ mapId: other.id })).status).toBe(200);
      expect(me(await view(fi, list)).count).toBe(0);
      const there = await photoOn(other.id);
      expect((await add({ photoId: there.id, itemId: list.items[0].id })).status).toBe(201);
      expect(me(await view(fi, list)).count).toBe(1);
    });

    it('takes their proofs off when they leave', async () => {
      expect(await prisma.friendChallengeProof.count({ where: { challengeId: list.id, userId: fi.user.id } })).toBe(1);
      expect((await fi.agent.delete(`/api/challenges/${list.id}/me`)).status).toBe(200);
      expect(await prisma.friendChallengeProof.count({ where: { challengeId: list.id, userId: fi.user.id } })).toBe(0);
    });
  });

  it('puts the challenges in "Your data"', async () => {
    const exported = data(await bo.agent.get('/api/users/export'));
    expect(exported.friendsChallenges.in.map((c) => c.title)).toEqual(expect.arrayContaining(['Do it before we’re 40', 'Most dives']));
    expect(exported.friendsChallenges.results).toEqual(expect.arrayContaining([expect.objectContaining({ title: 'Most landmarks ever', place: 1, medal: 'GOLD', of: 2 })]));
    expect(exported.friendsChallenges.proofs.some((p) => p.challenge === 'Most dives')).toBe(true);
  });
});
