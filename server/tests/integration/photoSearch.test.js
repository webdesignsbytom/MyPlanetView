// A map's photo tags and search (docs/API.md "Photo tags and search"; 15 Dec 2026, the user's
// wish: "a search by tag button" in the photo album, docs/history/HISTORY.md job 11): the map's tags with
// counts, the photo lists filtered by a tag, words, a moment's kind or a One Shot, what a search
// finds, and an editor tagging many photos at once, renaming and deleting a tag. As the caller
// sees the map: never a hidden photo (or a hidden moment's) below editor, share links too.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';
import { generateShareCode } from '../../src/utils/shareCodes.js';

afterAll(cleanUp);

const ids = (res) => data(res).photos.map((photo) => photo.id).sort();
const tagsOf = async (id) => (await prisma.photo.findUnique({ where: { id }, select: { tags: true } })).tags;

describe('photo tags and search', () => {
  let owner;
  let viewer;
  let stranger;
  let map;
  let trip;
  let shareCode;
  // The photos: Vietnam's sunset (on the trip), France's Sunset, a hidden sunset, an untagged one
  let vn;
  let fr;
  let hidden;
  let plain;

  beforeAll(async () => {
    owner = await signUp('SearchOwner');
    viewer = await signUp('SearchViewer');
    stranger = await signUp('SearchStranger');
    map = await defaultMapOf(owner.agent);
    shareCode = (await prisma.travelMap.update({ where: { id: map.id }, data: { linkAccess: 'ANYONE_WITH_LINK' }, select: { shareCode: true } })).shareCode;
    await prisma.mapMember.create({ data: { mapId: map.id, userId: viewer.user.id, role: 'VIEWER' } });
    trip = await prisma.trip.create({
      data: { mapId: map.id, shareCode: generateShareCode(), title: 'Sunny days in Vietnam', status: 'COMPLETED', startDate: new Date('2019-07-01T00:00:00Z'), endDate: new Date('2019-07-20T00:00:00Z') },
    });
    const up = async (opts) => data(await uploadPhoto(owner.agent, map.id, opts)).photo;
    vn = await up({ countryCode: 'VN', tripId: trip.id, caption: 'Sunset over Ha Long Bay', takenAt: '2019-07-04T18:00:00.000Z' });
    fr = await up({ countryCode: 'FR', caption: 'Old town at dusk', takenAt: '2021-05-01T18:00:00.000Z' });
    hidden = await up({ countryCode: 'FR', caption: 'A secret sunset', takenAt: '2021-05-02T18:00:00.000Z' });
    plain = await up({ countryCode: 'VN', takenAt: '2020-02-02T10:00:00.000Z' });
    await prisma.photo.update({ where: { id: vn.id }, data: { tags: ['sunset', 'boat'] } });
    await prisma.photo.update({ where: { id: fr.id }, data: { tags: ['Sunset'] } });
    await prisma.photo.update({ where: { id: hidden.id }, data: { tags: ['sunset', 'secret'], hidden: true } });

    // A safari moment with Vietnam's photo (shown), a hidden one with France's; a lion seen in France's
    const safari = await prisma.moment.create({ data: { mapId: map.id, kind: 'SAFARI', title: 'Boat safari', countryCode: 'VN' } });
    await prisma.momentPhoto.create({ data: { momentId: safari.id, photoId: vn.id } });
    const secret = await prisma.moment.create({ data: { mapId: map.id, kind: 'SAFARI', title: 'Night safari', countryCode: 'FR', hidden: true } });
    await prisma.momentPhoto.create({ data: { momentId: secret.id, photoId: fr.id } });
    const lion = await prisma.oneShot.create({ data: { mapId: map.id, itemKey: 'lion', countryCode: 'FR' } });
    await prisma.oneShotPhoto.create({ data: { oneShotId: lion.id, photoId: fr.id } });
  });

  describe('the map’s tags', () => {
    it('lists each tag once whatever its capitals, with its photos, hidden ones for an editor', async () => {
      const res = await owner.agent.get(`/api/maps/${map.id}/tags`);
      expect(res.status).toBe(200);
      expect(data(res).tags).toEqual([
        { tag: 'sunset', count: 3 },
        { tag: 'boat', count: 1 },
        { tag: 'secret', count: 1 },
      ]);
    });

    it('counts only what a viewer sees, through the map and its share link alike', async () => {
      const expected = [
        { tag: 'boat', count: 1 },
        { tag: 'sunset', count: 2 },
      ].sort((a, b) => b.count - a.count || a.tag.localeCompare(b.tag));
      expect(data(await viewer.agent.get(`/api/maps/${map.id}/tags`)).tags).toEqual(expected);
      const shared = await anon().get(`/api/shared/${shareCode}/tags`);
      expect(shared.status).toBe(200);
      expect(data(shared).tags).toEqual(expected);
    });

    it('is a 404 to anyone not on the map', async () => {
      expect((await stranger.agent.get(`/api/maps/${map.id}/tags`)).status).toBe(404);
      expect((await stranger.agent.get(`/api/maps/${map.id}/photo-search?q=sun`)).status).toBe(404);
    });
  });

  describe('the photo lists’ filters', () => {
    it('finds a tag whatever its capitals, hidden photos for an editor only', async () => {
      expect(ids(await owner.agent.get(`/api/maps/${map.id}/photos?tag=SUNSET`))).toEqual([vn.id, fr.id, hidden.id].sort());
      expect(ids(await viewer.agent.get(`/api/maps/${map.id}/photos?tag=sunset`))).toEqual([vn.id, fr.id].sort());
      expect(ids(await viewer.agent.get(`/api/maps/${map.id}/photos?tag=secret`))).toEqual([]);
      expect(ids(await owner.agent.get(`/api/maps/${map.id}/photos?tag=nothing`))).toEqual([]);
    });

    it('narrows with the other filters: a tag in a country, on a trip, in a year', async () => {
      expect(ids(await owner.agent.get(`/api/maps/${map.id}/photos?tag=sunset&country=FR`))).toEqual([fr.id, hidden.id].sort());
      expect(ids(await owner.agent.get(`/api/trips/${trip.id}/photos?tag=sunset`))).toEqual([vn.id]);
      expect(ids(await owner.agent.get(`/api/maps/${map.id}/photos?tag=sunset&shotFrom=2021-01-01&shotTo=2022-01-01`))).toEqual([fr.id, hidden.id].sort());
    });

    it('finds words in a caption, a moment’s kind (never a hidden moment below editor) and a One Shot', async () => {
      expect(ids(await viewer.agent.get(`/api/maps/${map.id}/photos?q=SUNSET`))).toEqual([vn.id]);
      expect(ids(await owner.agent.get(`/api/maps/${map.id}/photos?q=sunset`))).toEqual([vn.id, hidden.id].sort());
      expect(ids(await owner.agent.get(`/api/maps/${map.id}/photos?momentKind=SAFARI`))).toEqual([vn.id, fr.id].sort());
      expect(ids(await viewer.agent.get(`/api/maps/${map.id}/photos?momentKind=SAFARI`))).toEqual([vn.id]);
      expect(ids(await viewer.agent.get(`/api/maps/${map.id}/photos?oneShot=lion`))).toEqual([fr.id]);
    });

    it('works through the share link, and refuses one that can’t be', async () => {
      const shared = await anon().get(`/api/shared/${shareCode}/photos?tag=sunset`);
      expect(shared.status).toBe(200);
      expect(ids(shared)).toEqual([vn.id, fr.id].sort());
      expect((await owner.agent.get(`/api/maps/${map.id}/photos?tag=%20`)).status).toBe(400);
      expect((await owner.agent.get(`/api/maps/${map.id}/photos?momentKind=PARTY`)).status).toBe(400);
      expect((await owner.agent.get(`/api/maps/${map.id}/photos?oneShot=unicorn`)).status).toBe(400);
    });
  });

  describe('the search', () => {
    it('finds tags, places, trips, years, moments, One Shots and captions, with their photos', async () => {
      const results = data(await owner.agent.get(`/api/maps/${map.id}/photo-search?q=sun`)).results;
      expect(results).toEqual([
        { kind: 'tag', value: 'sunset', label: 'sunset', count: 3 },
        { kind: 'trip', value: trip.id, label: 'Sunny days in Vietnam', count: 1 },
        { kind: 'caption', value: 'sun', label: 'sun', count: 2 },
      ]);
      const more = data(await owner.agent.get(`/api/maps/${map.id}/photo-search?q=viet`)).results;
      expect(more).toEqual([
        { kind: 'country', value: 'VN', label: 'Vietnam', count: 2 },
        { kind: 'trip', value: trip.id, label: 'Sunny days in Vietnam', count: 1 },
      ]);
      expect(data(await owner.agent.get(`/api/maps/${map.id}/photo-search?q=2021`)).results).toEqual([{ kind: 'year', value: '2021', label: '2021', count: 2 }]);
      expect(data(await owner.agent.get(`/api/maps/${map.id}/photo-search?q=safari`)).results).toEqual([{ kind: 'moment', value: 'SAFARI', label: 'Safari', count: 2 }]);
      expect(data(await owner.agent.get(`/api/maps/${map.id}/photo-search?q=lion`)).results).toEqual([expect.objectContaining({ kind: 'oneShot', value: 'lion', count: 1 })]);
    });

    it('finds only what a viewer sees, through the share link too, and wants some words', async () => {
      const results = data(await viewer.agent.get(`/api/maps/${map.id}/photo-search?q=se`)).results;
      expect(results.find((r) => r.kind === 'tag' && r.value === 'secret')).toBeUndefined();
      expect(results.find((r) => r.kind === 'tag' && r.value === 'sunset')).toMatchObject({ count: 2 });
      const safari = data(await anon().get(`/api/shared/${shareCode}/photo-search?q=safari`)).results;
      expect(safari).toEqual([{ kind: 'moment', value: 'SAFARI', label: 'Safari', count: 1 }]);
      expect((await owner.agent.get(`/api/maps/${map.id}/photo-search?q=%20`)).status).toBe(400);
      expect((await anon().get(`/api/shared/${shareCode}/photo-search`)).status).toBe(400);
    });
  });

  describe('changing tags across the map', () => {
    it('tags many photos at once: never twice, never past 20, never another map’s', async () => {
      const other = data(await uploadPhoto(stranger.agent, (await defaultMapOf(stranger.agent)).id, { countryCode: 'FR' })).photo;
      const full = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' })).photo;
      await prisma.photo.update({ where: { id: full.id }, data: { tags: Array.from({ length: 20 }, (_, i) => `t${i}`) } });
      const res = await owner.agent.post(`/api/maps/${map.id}/tags`).send({ tag: '#Golden hour', photoIds: [vn.id, plain.id, fr.id, full.id, other.id] });
      expect(res.status).toBe(200);
      expect(data(res)).toMatchObject({ tag: 'Golden hour', tagged: 3, already: 0, full: 1, missing: 1 });
      expect(data(res).tags).toContainEqual({ tag: 'Golden hour', count: 3 });
      expect(await tagsOf(vn.id)).toEqual(['sunset', 'boat', 'Golden hour']);
      expect(await tagsOf(other.id)).toEqual([]);
      const again = await owner.agent.post(`/api/maps/${map.id}/tags`).send({ tag: 'golden HOUR', photoIds: [vn.id] });
      expect(data(again)).toMatchObject({ tagged: 0, already: 1 });
      await prisma.photo.update({ where: { id: full.id }, data: { tags: [] } });
    });

    it('renames a tag on every photo that has it, keeping its place and never doubling one', async () => {
      await prisma.photo.update({ where: { id: plain.id }, data: { tags: ['dusk', 'Golden hour'] } });
      const res = await owner.agent.patch(`/api/maps/${map.id}/tags`).send({ from: 'golden hour', to: 'Dusk' });
      expect(res.status).toBe(200);
      expect(data(res)).toMatchObject({ tag: 'Dusk', photos: 3 });
      expect(await tagsOf(vn.id)).toEqual(['sunset', 'boat', 'Dusk']);
      // It had "dusk" already: the first of the two stays
      expect(await tagsOf(plain.id)).toEqual(['dusk']);
    });

    it('deletes a tag from every photo that has it, whatever its capitals', async () => {
      const res = await owner.agent.delete(`/api/maps/${map.id}/tags?tag=SUNSET`);
      expect(res.status).toBe(200);
      expect(data(res).photos).toBe(3);
      expect(await tagsOf(vn.id)).toEqual(['boat', 'Dusk']);
      expect(await tagsOf(fr.id)).toEqual(['Dusk']);
      expect(await tagsOf(hidden.id)).toEqual(['secret']);
      expect(data(res).tags.map((t) => t.tag)).not.toContain('sunset');
    });

    it('is for the map’s editors with a verified email, and refuses what can’t be', async () => {
      expect((await viewer.agent.post(`/api/maps/${map.id}/tags`).send({ tag: 'x', photoIds: [vn.id] })).status).toBe(403);
      expect((await viewer.agent.patch(`/api/maps/${map.id}/tags`).send({ from: 'boat', to: 'ship' })).status).toBe(403);
      expect((await viewer.agent.delete(`/api/maps/${map.id}/tags?tag=boat`)).status).toBe(403);
      expect((await stranger.agent.delete(`/api/maps/${map.id}/tags?tag=boat`)).status).toBe(404);
      expect((await anon().post(`/api/maps/${map.id}/tags`).send({ tag: 'x', photoIds: [vn.id] })).status).toBe(401);
      expect((await owner.agent.post(`/api/maps/${map.id}/tags`).send({ tag: 'x', photoIds: [] })).status).toBe(400);
      expect((await owner.agent.patch(`/api/maps/${map.id}/tags`).send({ from: 'boat' })).status).toBe(400);
      expect((await owner.agent.delete(`/api/maps/${map.id}/tags`)).status).toBe(400);
      const unverified = await signUp('SearchUnverified', { verified: false });
      const theirMap = await defaultMapOf(unverified.agent);
      expect((await unverified.agent.delete(`/api/maps/${theirMap.id}/tags?tag=boat`)).status).toBe(403);
      expect(await tagsOf(vn.id)).toEqual(['boat', 'Dusk']);
    });
  });
});
