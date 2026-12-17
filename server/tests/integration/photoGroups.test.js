// The photo album's folders and what you saw on a trip (docs/API.md "Photo folders", "Seen on a
// trip"; 15 Dec 2026, the user's wish): counted from the photos as the caller sees them, through
// the map and the share links too.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';
import { generateShareCode } from '../../src/utils/shareCodes.js';

afterAll(cleanUp);

const tripOn = (map, title, startDate, endDate, status = 'COMPLETED') =>
  prisma.trip.create({
    data: { mapId: map.id, shareCode: generateShareCode(), title, status, startDate: new Date(`${startDate}T00:00:00Z`), endDate: endDate ? new Date(`${endDate}T00:00:00Z`) : null },
  });

describe('photo folders', () => {
  let owner;
  let viewer;
  let map;
  let trip2012;
  let trip2020;
  let hiddenId;

  beforeAll(async () => {
    owner = await signUp('FoldersOwner');
    viewer = await signUp('FoldersViewer');
    map = await defaultMapOf(owner.agent);
    await prisma.travelMap.update({ where: { id: map.id }, data: { splitUk: true, linkAccess: 'ANYONE_WITH_LINK' } });
    await prisma.mapMember.create({ data: { mapId: map.id, userId: viewer.user.id, role: 'VIEWER' } });
    trip2012 = await tripOn(map, 'Vietnam 2012', '2012-03-01', '2012-03-10');
    trip2020 = await tripOn(map, 'Vietnam and Thailand', '2020-01-02', '2020-01-15');

    const up = (opts) => uploadPhoto(owner.agent, map.id, opts);
    await up({ countryCode: 'VN', tripId: trip2012.id, takenAt: '2012-03-02T09:00:00.000Z' });
    await up({ countryCode: 'VN', tripId: trip2012.id, takenAt: '2012-03-05T09:00:00.000Z' });
    await up({ countryCode: 'VN', tripId: trip2020.id, takenAt: '2020-01-03T09:00:00.000Z' });
    await up({ countryCode: 'TH', tripId: trip2020.id, takenAt: '2020-01-14T09:00:00.000Z' });
    await up({ countryCode: 'VN', takenAt: '2017-06-01T09:00:00.000Z' });
    // A UK photo with no nation on a split map is unplaced, as the lists put it
    await up({ countryCode: 'GB', takenAt: '2018-06-01T09:00:00.000Z' });
    const hidden = await up({ countryCode: 'TH', takenAt: '2019-01-01T09:00:00.000Z' });
    hiddenId = data(hidden).photo.id;
    await prisma.photo.update({ where: { id: hiddenId }, data: { hidden: true } });
  });

  it('counts every folder for an editor, hidden photos too', async () => {
    const res = await owner.agent.get(`/api/maps/${map.id}/photo-groups`);
    expect(res.status).toBe(200);
    const folders = data(res);
    expect(folders.total).toBe(7);
    expect(folders.countries.map((c) => [c.countryCode, c.count])).toEqual([
      ['TH', 2],
      ['VN', 4],
    ]);
    expect(folders.unplaced).toMatchObject({ count: 1 });
    expect(folders.trips.map((t) => [t.tripId, t.count])).toEqual([
      [trip2020.id, 2],
      [trip2012.id, 2],
    ]);
    expect(folders.noTrip).toMatchObject({ count: 3 });
    const vietnam = folders.groups.filter((g) => g.countryCode === 'VN').map((g) => [g.tripId, g.count]);
    expect(vietnam).toEqual(expect.arrayContaining([[null, 1], [trip2012.id, 2], [trip2020.id, 1]]));
    expect(folders.countries.find((c) => c.countryCode === 'VN')).toMatchObject({
      firstShotAt: '2012-03-02T09:00:00.000Z',
      lastShotAt: '2020-01-03T09:00:00.000Z',
    });
    expect(folders.trips[0].cover).toMatchObject({ tripId: trip2020.id, thumbUrl: expect.any(String) });
  });

  // The album's years and months (17 Dec 2026, the user's redesign): by the day taken
  it('counts the photos by the month taken, newest first, each month with its newest photo', async () => {
    const { months } = data(await owner.agent.get(`/api/maps/${map.id}/photo-groups`));
    expect(months.map((m) => [m.month, m.count])).toEqual([
      ['2020-01', 2],
      ['2019-01', 1],
      ['2018-06', 1],
      ['2017-06', 1],
      ['2012-03', 2],
    ]);
    expect(months[0].cover).toMatchObject({ takenAt: '2020-01-14T09:00:00.000Z', thumbUrl: expect.any(String) });
    expect(months.at(-1).cover.takenAt).toBe('2012-03-05T09:00:00.000Z');
    // A viewer: no month for the hidden photo
    const shown = data(await viewer.agent.get(`/api/maps/${map.id}/photo-groups`)).months;
    expect(shown.map((m) => m.month)).not.toContain('2019-01');
  });

  it('leaves hidden photos out for a viewer, and never names one as a cover', async () => {
    const folders = data(await viewer.agent.get(`/api/maps/${map.id}/photo-groups`));
    expect(folders.total).toBe(6);
    expect(folders.countries.find((c) => c.countryCode === 'TH').count).toBe(1);
    const covers = [...folders.countries, ...folders.trips, ...folders.groups].map((f) => f.cover?.id);
    expect(covers).not.toContain(hiddenId);
  });

  it('opens through the map’s share link, signed out, as a viewer', async () => {
    const { shareCode } = await prisma.travelMap.findUnique({ where: { id: map.id }, select: { shareCode: true } });
    const res = await anon().get(`/api/shared/${shareCode}/photo-groups`);
    expect(res.status).toBe(200);
    expect(data(res).total).toBe(6);
  });

  it('is 404 to anyone not on the map, and to a bad id', async () => {
    const stranger = await signUp('FoldersStranger');
    expect((await stranger.agent.get(`/api/maps/${map.id}/photo-groups`)).status).toBe(404);
    expect((await owner.agent.get('/api/maps/not-an-id/photo-groups')).status).toBe(404);
  });

  it('lists the photos on no trip, and newest taken first', async () => {
    const noTrip = data(await owner.agent.get(`/api/maps/${map.id}/photos?tripId=none`));
    expect(noTrip.photos).toHaveLength(3);
    expect(noTrip.photos.every((p) => p.tripId === null)).toBe(true);
    const vietnamNoTrip = data(await owner.agent.get(`/api/maps/${map.id}/photos?tripId=none&country=VN`));
    expect(vietnamNoTrip.photos).toHaveLength(1);
    const recent = data(await owner.agent.get(`/api/maps/${map.id}/photos?order=recent`));
    const taken = recent.photos.map((p) => p.takenAt);
    expect(taken).toEqual([...taken].sort().reverse());
    expect(taken[0]).toBe('2020-01-14T09:00:00.000Z');
    // First added first, each with the day it was added (17 Dec 2026)
    const added = data(await owner.agent.get(`/api/maps/${map.id}/photos?order=firstAdded`)).photos;
    expect(added).toHaveLength(7);
    expect(added.every((p) => typeof p.addedAt === 'string')).toBe(true);
    expect(added.map((p) => p.addedAt)).toEqual([...added.map((p) => p.addedAt)].sort());
    expect(added[0].takenAt).toBe('2012-03-02T09:00:00.000Z');
    // A month's photos, by the day taken
    const february = data(await owner.agent.get(`/api/maps/${map.id}/photos?shotFrom=2020-01-01&shotTo=2020-02-01`)).photos;
    expect(february).toHaveLength(2);
    // A trip's own list keeps its trip whatever it's sent
    const tripList = data(await owner.agent.get(`/api/trips/${trip2012.id}/photos?tripId=none`));
    expect(tripList.photos).toHaveLength(2);
  });
});

describe('seen on a trip', () => {
  let owner;
  let map;
  let trip;
  let otherTrip;
  let bay;
  let hue;
  let hoiAn;

  beforeAll(async () => {
    owner = await signUp('SeenOwner');
    map = await defaultMapOf(owner.agent);
    [bay, hue, hoiAn] = await Promise.all(
      ['ha-long-bay', 'hue-monuments-imperial-city', 'hoi-an-ancient-town'].map((slug) => prisma.landmark.findUnique({ where: { slug } }))
    );
    trip = await prisma.trip.create({
      data: {
        mapId: map.id,
        shareCode: generateShareCode(),
        title: 'Vietnam 2015',
        status: 'COMPLETED',
        startDate: new Date('2015-05-10T00:00:00Z'),
        endDate: new Date('2015-05-20T00:00:00Z'),
        linkAccess: 'ANYONE_WITH_LINK',
        stops: {
          create: [
            { position: 0, countryCode: 'VN', landmarkId: hoiAn.id },
            { position: 1, countryCode: 'VN', landmarkId: hue.id },
          ],
        },
      },
    });
    otherTrip = await tripOn(map, 'Vietnam 2020', '2020-01-02', '2020-01-12');
    await prisma.tripStop.create({ data: { tripId: otherTrip.id, position: 0, countryCode: 'VN' } });

    // Ha Long Bay stamped by a photo on the trip; Hoi An ticked and one of its stops; Hue a stop, not ticked
    const onBay = { countryCode: 'VN', tripId: trip.id, latitude: bay.latitude, longitude: bay.longitude, takenAt: '2015-05-12T08:00:00.000Z' };
    const first = data(await uploadPhoto(owner.agent, map.id, onBay)).photo;
    await prisma.photoLandmark.updateMany({ where: { photoId: first.id, landmarkId: bay.id }, data: { confirmed: true, confirmedAt: new Date() } });
    await prisma.landmarkVisit.create({ data: { mapId: map.id, landmarkId: hoiAn.id } });

    // A bear seen on the trip's days in Vietnam; a tiger on another trip; an elephant whose photo is on the trip
    const elephantPhoto = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'VN', tripId: trip.id, takenAt: '2015-05-15T08:00:00.000Z' })).photo;
    await prisma.oneShot.create({ data: { mapId: map.id, itemKey: 'brown-bear', seenOn: new Date('2015-05-14T00:00:00Z'), datePrecision: 'DAY', countryCode: 'VN' } });
    await prisma.oneShot.create({ data: { mapId: map.id, itemKey: 'tiger', seenOn: new Date('2020-01-05T00:00:00Z'), datePrecision: 'DAY', countryCode: 'VN' } });
    await prisma.oneShot.create({ data: { mapId: map.id, itemKey: 'asian-elephant', photos: { create: [{ photoId: elephantPhoto.id, position: 0 }] } } });
  });

  it('lists the landmarks stamped by its photos and the stops ticked, and the One Shots seen on it', async () => {
    const res = await owner.agent.get(`/api/trips/${trip.id}/seen`);
    expect(res.status).toBe(200);
    const seen = data(res);
    expect(seen.landmarks.map((l) => [l.slug, l.how, l.photoCount])).toEqual([
      ['ha-long-bay', 'photo', 1],
      ['hoi-an-ancient-town', 'tick', 0],
    ]);
    expect(seen.landmarks[0].photo).toMatchObject({ thumbUrl: expect.any(String) });
    expect(seen.oneShots.map((s) => s.itemKey).sort()).toEqual(['asian-elephant', 'brown-bear']);
    expect(seen.oneShots.find((s) => s.itemKey === 'brown-bear')).toMatchObject({ seenOn: '2015-05-14', datePrecision: 'DAY', countryCode: 'VN', photo: null });
    expect(seen.oneShots.find((s) => s.itemKey === 'asian-elephant').photo).toMatchObject({ id: expect.any(String) });
  });

  it('lists only that trip’s', async () => {
    const seen = data(await owner.agent.get(`/api/trips/${otherTrip.id}/seen`));
    expect(seen.landmarks).toEqual([]);
    expect(seen.oneShots.map((s) => s.itemKey)).toEqual(['tiger']);
  });

  it('opens through the trip’s share link, and never a map’s', async () => {
    const shared = await anon().get(`/api/shared/${trip.shareCode}/seen`);
    expect(shared.status).toBe(200);
    expect(data(shared).landmarks).toHaveLength(2);
    const mapShare = await prisma.travelMap.findUnique({ where: { id: map.id }, select: { shareCode: true } });
    expect((await anon().get(`/api/shared/${mapShare.shareCode}/seen`)).status).toBe(404);
  });

  it('is 404 to anyone not on the trip', async () => {
    const stranger = await signUp('SeenStranger');
    expect((await stranger.agent.get(`/api/trips/${trip.id}/seen`)).status).toBe(404);
  });
});
