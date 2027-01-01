// The Economy traveller (prisma/seed/economyTraveller.js): a free map filled to the plan's
// limits, its photos the copies an Economy upload keeps, its friends challenges and Vs group
// with other accounts, everything read back through the API as the site reads it.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, inBucket, prisma, signUp, uploadPhoto } from './helpers.js';
import { plannedEconomyPhotos, seedEconomyTraveller } from '../../prisma/seed/economyTraveller.js';
import {
  ECONOMY_BUCKET_LIST,
  ECONOMY_CHALLENGES,
  ECONOMY_COUNTRIES,
  ECONOMY_GOALS,
  ECONOMY_MOMENTS,
  ECONOMY_ONE_SHOTS,
  ECONOMY_PINS,
  ECONOMY_POSTCARDS,
  ECONOMY_SHOWS,
  ECONOMY_TRIPS,
  ECONOMY_VS_GROUP,
} from '../../prisma/seed/data/economyTraveller.js';
import { PHOTO_PREFIX } from '../../src/services/s3/mediaService.js';

afterAll(cleanUp);

describe('the Economy traveller', () => {
  let owner;
  let map;
  let counts;
  let friends;
  const planned = plannedEconomyPhotos();

  beforeAll(async () => {
    owner = await signUp('Economy');
    // The dev seed's other accounts, as test accounts with empty maps
    const [sam, maya, alex] = await Promise.all(['Sam', 'Maya', 'Alex'].map((label) => signUp(label)));
    friends = { sam, maya, alex };
    const stand = { 'user@gmail.com': sam.email, 'traveller@gmail.com': maya.email, 'tom@gmail.com': alex.email };
    const swap = (email) => stand[email] ?? email;
    const challenges = ECONOMY_CHALLENGES.map((c) => ({ ...c, startedBy: swap(c.startedBy), members: c.members.map(swap) }));
    const vsGroup = { ...ECONOMY_VS_GROUP, startedBy: swap(ECONOMY_VS_GROUP.startedBy), members: ECONOMY_VS_GROUP.members.map(swap) };
    map = await defaultMapOf(owner.agent);
    counts = await seedEconomyTraveller({ email: owner.email, friends: { challenges, vsGroup } });
  }, 240_000);

  it('makes every photo as an Economy upload: thumb, display and a print copy, never an original', async () => {
    expect(counts).toMatchObject({ trips: ECONOMY_TRIPS.length, photos: planned.length, oneShots: ECONOMY_ONE_SHOTS.length, shows: ECONOMY_SHOWS.length, games: 1 });
    const photos = await prisma.photo.findMany({
      where: { mapId: map.id },
      select: { id: true, variants: { select: { size: true, media: { select: { key: true, ownerId: true } } } } },
    });
    expect(photos).toHaveLength(planned.length);
    for (const photo of photos) {
      expect(photo.variants.map((v) => v.size).sort()).toEqual(['DISPLAY', 'PRINT', 'THUMB']);
      for (const { media } of photo.variants) {
        expect(media.key).toMatch(new RegExp(`^${PHOTO_PREFIX}${map.id}/${photo.id}/(thumb|display|print)-[A-Za-z0-9]+\\.webp$`));
        expect(inBucket(media.key)).toBe(true);
        expect(media.ownerId).toBe(owner.user.id);
      }
    }
  });

  it('is Ella’s Economy map: 15 countries been to, each holding exactly 30 photos', async () => {
    const reply = data(await owner.agent.get(`/api/maps/${map.id}`)).map;
    expect(reply).toMatchObject({ name: "Ella's travels", groupType: 'SOLO' });
    expect(reply.travellers[0]).toMatchObject({ name: 'Ella', lastName: 'Brooks', homeCountryCode: 'GB' });
    expect(reply.uploadRules.plan).toBe('FREE');
    expect(reply.stats.countries).toBe(15);
    expect(reply.visits.find((v) => v.countryCode === 'GB')).toMatchObject({ status: 'LIVED' });
    expect(reply.visits.filter((v) => v.status === 'WANT_TO_GO').length).toBeGreaterThan(3);

    const perCountry = await prisma.photo.groupBy({ by: ['countryCode'], where: { mapId: map.id, countryCode: { not: null } }, _count: { _all: true } });
    expect(Object.fromEntries(perCountry.map((g) => [g.countryCode, g._count._all]))).toEqual(Object.fromEntries(ECONOMY_COUNTRIES.map((code) => [code, 30])));

    const { passport } = data(await owner.agent.get(`/api/maps/${map.id}/passport`));
    expect(passport.totals.landmarks).toBeGreaterThan(40);
  });

  it('is full: one more photo of any of her countries is refused with the plan’s numbers', async () => {
    const res = await uploadPhoto(owner.agent, map.id, { countryCode: 'JP', countryHint: 'JP' });
    expect(res.status).toBe(409);
    expect(res.body).toMatchObject({ limit: 'photosPerCountry', used: 30, max: 30 });
  });

  it('has her trips, photos on no trip and unplaced ones, each trip with photos its cover', async () => {
    const groups = data(await owner.agent.get(`/api/maps/${map.id}/photo-groups`));
    expect(groups.trips.length).toBe(ECONOMY_TRIPS.filter((t) => t.status !== 'PLANNED').length);
    expect(groups.noTrip.count).toBeGreaterThan(40);
    expect(groups.unplaced.count).toBe(planned.filter((p) => !p.countryCode).length);
    expect(await prisma.trip.count({ where: { mapId: map.id, coverPhotoId: { not: null } } })).toBe(groups.trips.length);
  });

  it('has One Shots, moments, a bucket list half ticked, goals, pins, postcards and flights', async () => {
    const { oneShots } = data(await owner.agent.get(`/api/maps/${map.id}/one-shots`));
    expect(oneShots).toHaveLength(ECONOMY_ONE_SHOTS.length);
    const ticked = ECONOMY_BUCKET_LIST.filter((b) => b.tick).length;
    expect(await prisma.moment.count({ where: { mapId: map.id } })).toBe(ECONOMY_MOMENTS.length + ticked);
    expect(await prisma.bucketItem.count({ where: { mapId: map.id } })).toBe(ECONOMY_BUCKET_LIST.length);
    expect(await prisma.goal.count({ where: { mapId: map.id } })).toBe(ECONOMY_GOALS.length);
    expect(await prisma.mapPin.count({ where: { mapId: map.id } })).toBe(ECONOMY_PINS.length);
    const cards = await prisma.postcard.findMany({ where: { senderId: owner.user.id }, select: { kind: true } });
    expect(cards).toHaveLength(ECONOMY_POSTCARDS.length);
    expect(cards.every((c) => c.kind === 'COUNTRY')).toBe(true);
    const { flights } = data(await owner.agent.get(`/api/maps/${map.id}/flights`));
    expect(flights.length).toBe(counts.flights);
  });

  it('has Economy’s two saved slideshows and a guess game, each opening by its link', async () => {
    const shows = await prisma.photoShow.findMany({ where: { mapId: map.id }, select: { code: true, photoIds: true } });
    expect(shows).toHaveLength(2);
    for (const show of shows) {
      expect(show.photoIds.length).toBeGreaterThan(2);
      expect((await anon().get(`/api/show/${show.code}`)).status).toBe(200);
    }
    const game = await prisma.guessGame.findFirstOrThrow({ where: { mapId: map.id }, select: { code: true, photoIds: true } });
    expect(game.photoIds).toHaveLength(8);
    expect((await anon().get(`/api/guess/${game.code}`)).status).toBe(200);
  });

  it('is in five friends challenges, with her proofs, and won the finished one', async () => {
    const { challenges } = data(await owner.agent.get('/api/challenges'));
    expect(challenges).toHaveLength(ECONOMY_CHALLENGES.length);
    for (const c of challenges) expect((await owner.agent.get(`/api/challenges/${c.id}`)).status).toBe(200);

    const rows = await prisma.friendChallenge.findMany({
      where: { entries: { some: { userId: owner.user.id } } },
      select: { title: true, measure: true, settledAt: true, _count: { select: { entries: true, items: true, proofs: true } } },
    });
    const byMeasure = Object.fromEntries(rows.map((r) => [r.measure, r]));
    const checklist = ECONOMY_CHALLENGES.find((c) => c.measure === 'CHECKLIST');
    expect(byMeasure.CHECKLIST._count).toMatchObject({ items: checklist.items.length, proofs: checklist.items.filter((i) => i.proof).length });
    expect(byMeasure.OWN_RESULTS._count.proofs).toBe(ECONOMY_CHALLENGES.find((c) => c.measure === 'OWN_RESULTS').proofs.length);
    expect(byMeasure.COUNTRIES._count.entries).toBe(3);

    // The finished one is settled: her flights in 2025 beat her friends' none
    expect(byMeasure.FLIGHTS.settledAt).not.toBeNull();
    const flown2025 = ECONOMY_TRIPS.flatMap((t) => t.flights ?? []).filter(([, , on]) => on.startsWith('2025-')).length;
    expect(flown2025).toBeGreaterThan(0);
    const results = await prisma.friendChallengeResult.findMany({ where: { measure: 'FLIGHTS', userId: { in: [owner.user.id, friends.sam.user.id, friends.alex.user.id] } }, select: { userId: true, rank: true, medal: true, count: true } });
    expect(results).toHaveLength(3);
    expect(results.find((r) => r.userId === owner.user.id)).toMatchObject({ rank: 1, medal: 'GOLD', count: flown2025 });
  });

  it('is in a Vs group with two friends', async () => {
    const group = await prisma.vsGroup.findFirstOrThrow({ where: { createdById: owner.user.id }, select: { title: true, members: { select: { userId: true, mapId: true } } } });
    expect(group.title).toBe(ECONOMY_VS_GROUP.title);
    expect(group.members.map((m) => m.userId).sort()).toEqual([owner.user.id, friends.sam.user.id, friends.maya.user.id].sort());
    expect(group.members.every((m) => m.mapId)).toBe(true);
  });
});
