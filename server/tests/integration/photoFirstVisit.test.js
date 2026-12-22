// A photo dates its country's first visit (22 Dec 2026, the user's wish: an upload on the map dates
// the country it puts there, as the photo scan does, and the map celebrates a new one: the save's
// `newPlace`; docs/API.md "Photos", utils/photoDay.js, domain/maps.js markPhotoPlaceInDB).
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, givePlan, prisma, signUp, uploadPhoto, uploadVideo } from './helpers.js';

afterAll(cleanUp);

const NAIROBI = { latitude: -1.2864, longitude: 36.8172 };
const PARIS = { latitude: 48.8566, longitude: 2.3522 };
const TOKYO = { latitude: 35.6762, longitude: 139.6503 };
const SOUTH_POLE = { latitude: -89.95, longitude: 10 };

describe('a photo dates its country’s first visit', () => {
  let owner;
  let map;
  const visitOf = (code) => prisma.countryVisit.findUnique({ where: { mapId_countryCode: { mapId: map.id, countryCode: code } } });
  const firstVisit = async (code) => (await visitOf(code))?.firstVisitedOn?.toISOString().slice(0, 10) ?? null;

  beforeAll(async () => {
    owner = await signUp('FirstVisitOwner');
    map = await defaultMapOf(owner.agent);
  });

  it('marks a new country visited from the day the camera wrote, and says it’s new', async () => {
    // 00:30 on 5 May where it was taken is 23:30 on 4 May in UTC: the camera's day counts
    const res = await uploadPhoto(owner.agent, map.id, { ...NAIROBI, takenAt: '2019-05-04T23:30:00.000Z', takenOn: '2019-05-05' });
    expect(res.status).toBe(201);
    expect(data(res).newPlace).toBe('KE');
    expect(await visitOf('KE')).toMatchObject({ status: 'VISITED', source: 'PHOTO' });
    expect(await firstVisit('KE')).toBe('2019-05-05');
  });

  it('moves it earlier for an older photo, never later, and a second photo isn’t new', async () => {
    const older = await uploadPhoto(owner.agent, map.id, { ...NAIROBI, takenAt: '2018-02-10T09:00:00.000Z' });
    expect(data(older).newPlace).toBeNull();
    expect(await firstVisit('KE')).toBe('2018-02-10');
    await uploadPhoto(owner.agent, map.id, { ...NAIROBI, takenAt: '2024-07-01T09:00:00.000Z' });
    expect(await firstVisit('KE')).toBe('2018-02-10');
  });

  it('dates a country set by hand only where the photo is earlier', async () => {
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/FR`).send({ status: 'LIVED', firstVisitedOn: '2020-01-01' })).status).toBe(200);
    const later = await uploadPhoto(owner.agent, map.id, { ...PARIS, takenAt: '2021-06-01T12:00:00.000Z' });
    expect(data(later).newPlace).toBeNull();
    expect(await firstVisit('FR')).toBe('2020-01-01');
    await uploadPhoto(owner.agent, map.id, { ...PARIS, takenAt: '2015-08-14T12:00:00.000Z' });
    expect(await firstVisit('FR')).toBe('2015-08-14');
    // Still lived in
    expect((await visitOf('FR')).status).toBe('LIVED');
  });

  it('counts a wish come true as new', async () => {
    expect((await owner.agent.put(`/api/maps/${map.id}/visits/JP`).send({ status: 'WANT_TO_GO' })).status).toBe(200);
    const res = await uploadPhoto(owner.agent, map.id, { ...TOKYO, takenAt: '2022-04-03T03:00:00.000Z' });
    expect(data(res).newPlace).toBe('JP');
    expect(await visitOf('JP')).toMatchObject({ status: 'VISITED' });
    expect(await firstVisit('JP')).toBe('2022-04-03');
  });

  it('gives no date to a photo with none: the day it was uploaded is no visit', async () => {
    const res = await uploadPhoto(owner.agent, map.id, { countryCode: 'PE', takenAt: null });
    expect(data(res).newPlace).toBe('PE');
    expect(await visitOf('PE')).toMatchObject({ status: 'VISITED', firstVisitedOn: null });
  });

  it('dates the South Pole and the Antarctica it brings', async () => {
    const res = await uploadPhoto(owner.agent, map.id, { ...SOUTH_POLE, takenAt: '2017-12-14T12:00:00.000Z' });
    expect(data(res).newPlace).toBe('XS');
    expect(await firstVisit('XS')).toBe('2017-12-14');
    expect(await firstVisit('AQ')).toBe('2017-12-14');
  });

  it('dates a country when an unplaced photo is given it, and says it’s new', async () => {
    const unplaced = data(await uploadPhoto(owner.agent, map.id, { takenAt: '2016-03-03T23:30:00.000Z' })).photo;
    expect(unplaced.countryCode).toBeNull();
    const res = await owner.agent.patch(`/api/photos/${unplaced.id}`).send({ countryCode: 'CL', takenOn: '2016-03-04' });
    expect(res.status).toBe(200);
    expect(data(res).newPlace).toBe('CL');
    expect(await firstVisit('CL')).toBe('2016-03-04');
    // Given it again: nothing new
    expect(data(await owner.agent.patch(`/api/photos/${unplaced.id}`).send({ caption: 'Santiago' })).newPlace).toBeNull();
  });

  it('moves the date earlier when a photo’s own date changes, and never marks a visit taken off', async () => {
    const photo = data(await uploadPhoto(owner.agent, map.id, { ...NAIROBI, takenAt: '2023-01-01T12:00:00.000Z' })).photo;
    expect((await owner.agent.patch(`/api/photos/${photo.id}`).send({ takenAt: '2010-09-09T12:00:00.000Z' })).status).toBe(200);
    expect(await firstVisit('KE')).toBe('2010-09-09');
    // Kenya taken off the map by hand: a new date on its photo doesn't put it back
    expect((await owner.agent.delete(`/api/maps/${map.id}/visits/KE`)).status).toBe(200);
    expect((await owner.agent.patch(`/api/photos/${photo.id}`).send({ takenAt: '2009-01-01T12:00:00.000Z' })).status).toBe(200);
    expect(await visitOf('KE')).toBeNull();
  });

  it('dates a video’s country by the day it was recorded', async () => {
    const traveller = await signUp('FirstVisitVideo');
    await givePlan(traveller.user.id, { plan: 'PREMIUM' });
    const videoMap = await defaultMapOf(traveller.agent);
    const res = await uploadVideo(traveller.agent, videoMap.id, { countryCode: 'IS', takenAt: '2021-09-20T22:00:00.000Z' });
    expect(res.status).toBe(201);
    expect(data(res).newPlace).toBe('IS');
    const visit = await prisma.countryVisit.findUnique({ where: { mapId_countryCode: { mapId: videoMap.id, countryCode: 'IS' } } });
    expect(visit.firstVisitedOn.toISOString().slice(0, 10)).toBe('2021-09-20');
  });
});
