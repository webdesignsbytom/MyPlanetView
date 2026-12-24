// The heavy traveller (prisma/seed/heavyTraveller.js): a First Class map full of trips and
// photos, its files in the (fake) private bucket, and everything on it read back through the
// API as the site reads it.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, givePlan, inBucket, prisma, signUp } from './helpers.js';
import { plannedPhotos, seedHeavyTraveller } from '../../prisma/seed/heavyTraveller.js';
import { HEAVY_BUCKET_LIST, HEAVY_GOALS, HEAVY_MOMENTS, HEAVY_ONE_SHOTS, HEAVY_SHOWS, HEAVY_TRIPS } from '../../prisma/seed/data/heavyTraveller.js';
import { PHOTO_PREFIX } from '../../src/services/s3/mediaService.js';

afterAll(cleanUp);

describe('the heavy traveller', () => {
  let owner;
  let map;
  let counts;
  let trips;
  const planned = plannedPhotos();
  const tripId = (key) => trips.find((t) => t.title === HEAVY_TRIPS.find((h) => h.key === key).title).id;

  beforeAll(async () => {
    owner = await signUp('Heavy');
    await givePlan(owner.user.id, { plan: 'PREMIUM', interval: 'YEAR' });
    map = await defaultMapOf(owner.agent);
    counts = await seedHeavyTraveller({ email: owner.email });
    trips = data(await owner.agent.get(`/api/maps/${map.id}/trips`)).trips;
  }, 240_000);

  it('makes every photo as a First Class upload: thumb, display and original, at an upload’s keys', async () => {
    expect(counts).toMatchObject({ trips: HEAVY_TRIPS.length, photos: planned.length, oneShots: HEAVY_ONE_SHOTS.length, shows: HEAVY_SHOWS.length, games: 1 });
    const photos = await prisma.photo.findMany({
      where: { mapId: map.id },
      select: { id: true, uploaderId: true, variants: { select: { size: true, media: { select: { key: true, bytes: true, ownerId: true } } } } },
    });
    expect(photos).toHaveLength(planned.length);
    for (const photo of photos) {
      expect(photo.variants.map((v) => v.size).sort()).toEqual(['DISPLAY', 'ORIGINAL', 'THUMB']);
      for (const { media } of photo.variants) {
        expect(media.key).toMatch(new RegExp(`^${PHOTO_PREFIX}${map.id}/${photo.id}/(thumb|display|original)-[A-Za-z0-9]+\\.webp$`));
        expect(inBucket(media.key)).toBe(true);
        expect(media.bytes).toBeGreaterThan(0);
        expect(media.ownerId).toBe(owner.user.id);
      }
    }
  });

  // 21 Dec 2026, the user's report: the viewers showed a thumbnail of another crop and shape round
  // the photo. Each thumbnail is the display copy made small, as an upload's is
  it('gives every photo a thumbnail of its display copy’s shape, 400 pixels at most', async () => {
    const variants = await prisma.photoVariant.findMany({ where: { photo: { mapId: map.id } }, select: { photoId: true, size: true, width: true, height: true } });
    const byPhoto = Map.groupBy(variants, (v) => v.photoId);
    expect(byPhoto.size).toBe(planned.length);
    for (const sizes of byPhoto.values()) {
      const thumb = sizes.find((v) => v.size === 'THUMB');
      const display = sizes.find((v) => v.size === 'DISPLAY');
      expect(Math.max(thumb.width, thumb.height)).toBeLessThanOrEqual(400);
      expect(Math.abs(thumb.width / thumb.height - display.width / display.height) / (display.width / display.height)).toBeLessThan(0.01);
    }
  });

  it('is Maya’s solo map, shared by link, with dozens of places and a passport full of stamps', async () => {
    const reply = data(await owner.agent.get(`/api/maps/${map.id}`)).map;
    expect(reply).toMatchObject({ name: "Maya's world", groupType: 'SOLO' });
    expect((await prisma.travelMap.findUnique({ where: { id: map.id }, select: { linkAccess: true } })).linkAccess).toBe('ANYONE_WITH_LINK');
    expect(reply.travellers[0]).toMatchObject({ name: 'Maya', lastName: 'Lindqvist', birthCountryCode: 'SE', homeCountryCode: 'GB' });
    expect(reply.uploadRules.plan).toBe('PREMIUM');
    expect(reply.stats.countries).toBeGreaterThanOrEqual(45);
    expect(reply.visits.find((v) => v.countryCode === 'GB')).toMatchObject({ status: 'LIVED' });
    expect(reply.visits.filter((v) => v.status === 'WANT_TO_GO').length).toBeGreaterThan(3);
    // Tied as "Add strings automatically" ties them: each trip's route, then the rest in order
    expect(reply.strings.filter((s) => s.kind === 'VISITED').length).toBeGreaterThan(20);
    expect(reply.strings.some((s) => s.kind === 'PLANNED')).toBe(true);

    const { passport } = data(await owner.agent.get(`/api/maps/${map.id}/passport`));
    expect(passport.totals.landmarks).toBeGreaterThan(80);
    expect(passport.pages.length).toBeGreaterThanOrEqual(40);
  });

  it('has three Vietnam trips, so Vietnam’s photos open as three trip albums', async () => {
    const groups = data(await owner.agent.get(`/api/maps/${map.id}/photo-groups`));
    const vietnam = groups.groups.filter((g) => g.countryCode === 'VN' && g.tripId);
    expect(vietnam.map((g) => g.tripId).sort()).toEqual([tripId('vietnam-2012'), tripId('vietnam-2015'), tripId('vietnam-2020')].sort());
    // Photos on no trip and unplaced ones have their folders too
    expect(groups.noTrip.count).toBeGreaterThan(40);
    expect(groups.unplaced.count).toBe(4);
    expect(groups.trips.length).toBe(HEAVY_TRIPS.filter((t) => t.status !== 'PLANNED').length);
    // Every trip with photos has its cover
    const covered = await prisma.trip.count({ where: { mapId: map.id, coverPhotoId: { not: null } } });
    expect(covered).toBe(groups.trips.length);
  });

  it('lists the newest taken first: the trip she’s on now', async () => {
    const { photos } = data(await owner.agent.get(`/api/maps/${map.id}/photos?order=recent&limit=5`));
    const christmas = tripId('christmas-2026');
    expect(photos.every((p) => p.tripId === christmas)).toBe(true);
  });

  it('shows what she saw on the safari: the landmarks photographed and ticked, and the animals', async () => {
    const seen = data(await owner.agent.get(`/api/trips/${tripId('safari-2016')}/seen`));
    const how = Object.fromEntries(seen.landmarks.map((l) => [l.slug, l.how]));
    expect(how).toMatchObject({ 'maasai-mara': 'photo', 'serengeti-national-park': 'photo', 'mount-kilimanjaro': 'tick' });
    expect(seen.oneShots.map((s) => s.itemKey)).toEqual(expect.arrayContaining(['lion', 'leopard', 'african-elephant', 'rhino', 'giraffe']));
  });

  it('has One Shots with their photos, moments, a bucket list half ticked, goals and flights', async () => {
    const { oneShots } = data(await owner.agent.get(`/api/maps/${map.id}/one-shots`));
    expect(oneShots).toHaveLength(HEAVY_ONE_SHOTS.length);
    // Photos only on the items that are the place photographed (the rest show the item's picture)
    const withPhotos = await prisma.oneShot.findMany({ where: { mapId: map.id, photos: { some: {} } }, select: { itemKey: true } });
    expect(withPhotos.map((s) => s.itemKey).sort()).toEqual(HEAVY_ONE_SHOTS.filter((s) => s.photos).map((s) => s.itemKey).sort());

    const ticked = HEAVY_BUCKET_LIST.filter((b) => b.tick).length;
    expect(await prisma.moment.count({ where: { mapId: map.id } })).toBe(HEAVY_MOMENTS.length + ticked);
    expect(await prisma.momentPhoto.count({ where: { moment: { mapId: map.id } } })).toBeGreaterThan(40);
    expect(await prisma.bucketItem.count({ where: { mapId: map.id } })).toBe(HEAVY_BUCKET_LIST.length);
    expect(await prisma.moment.count({ where: { mapId: map.id, bucketItemId: { not: null } } })).toBe(ticked);
    expect(await prisma.goal.count({ where: { mapId: map.id } })).toBe(HEAVY_GOALS.length);

    const { flights } = data(await owner.agent.get(`/api/maps/${map.id}/flights`));
    expect(flights.length).toBe(counts.flights);
    expect(flights.length).toBeGreaterThan(50);
  });

  it('has its saved slideshows and a guess game, each opening by its link', async () => {
    const shows = await prisma.photoShow.findMany({ where: { mapId: map.id }, select: { code: true, title: true, photoIds: true } });
    expect(shows.map((s) => s.title).sort()).toEqual(HEAVY_SHOWS.map((s) => s.title).sort());
    for (const show of shows) {
      expect(show.photoIds.length).toBeGreaterThan(2);
      const res = await anon().get(`/api/show/${show.code}`);
      expect(res.status).toBe(200);
      expect(data(res).show.photoCount).toBe(show.photoIds.length);
    }
    const game = await prisma.guessGame.findFirstOrThrow({ where: { mapId: map.id }, select: { code: true, photoIds: true } });
    expect(game.photoIds).toHaveLength(8);
    expect((await anon().get(`/api/guess/${game.code}`)).status).toBe(200);
  });

  it('sends her postcards and pins her favourite places, a pin visited on every Vietnam trip', async () => {
    expect(await prisma.postcard.count({ where: { senderId: owner.user.id } })).toBe(4);
    const pho = await prisma.mapPin.findFirstOrThrow({ where: { mapId: map.id, countryCode: 'VN' }, select: { visits: { select: { photos: true } } } });
    expect(pho.visits).toHaveLength(3);
    expect(pho.visits.every((v) => v.photos.length === 1)).toBe(true);
  });
});
