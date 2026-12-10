import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { HOME_MAP, JO_MAP, SAM_MAP, db, del, freshStore, get, patch, post, put, registerAllRoutes, setVerified, signOut } from '../mockApi';
import { bucketItems as mockBucketItems } from '@/dev/mock/badgeStories';
import { bucketItems as serverBucketItems } from '../../../../../../server/src/utils/badgeStories.js';

// Mock mode's bucket list (docs/API.md "Bucket list"; 10 Dec 2026), as the server's
// controllers/bucketList.js, a tick being a moment of its item (handlers/moments.js)
beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const url = (map = HOME_MAP, rest = '') => `/api/maps/${map}/bucket-list${rest}`;
const list = async (map = HOME_MAP) => (await get(url(map))).data;
const itemNamed = async (title, map = HOME_MAP) => (await list(map)).items.find((item) => item.title === title);
// The test user is a viewer of Sam's map, and has no role on Jo's
const addToSams = (title) => {
  db().bucketItems.push({ id: 'bucket-sam', mapId: SAM_MAP, title, notes: null, countryCode: null, landmarkId: null, position: 0, createdById: 'mock-sam', createdAt: '2026-12-01T00:00:00.000Z', updatedAt: '2026-12-01T00:00:00.000Z' });
};

describe('the bucket list in mock mode', () => {
  it('lists the seed’s eight in order, two ticked off with their moments', async () => {
    const data = await list();
    expect(data.map).toEqual({ id: HOME_MAP, name: expect.any(String), splitUk: false, canEdit: true });
    expect(data.progress).toEqual({ items: 8, done: 2 });
    expect(data.items.map((item) => [item.title, item.done])).toEqual([
      ['Kiss at the top of the Eiffel Tower', true],
      ['Ride a gondola in Venice', true],
      ['Swim with dolphins', false],
      ['See the Northern Lights', false],
      ['Climb Kilimanjaro', false],
      ['See the cherry blossom in Kyoto', false],
      ['Walk the Inca Trail to Machu Picchu', false],
      ['Fly in a hot-air balloon', false],
    ]);
    const [eiffel, gondola, dolphins] = data.items;
    expect(eiffel).toMatchObject({ countryCode: 'FR', landmark: { id: 'lm-eiffel-tower', name: 'Eiffel Tower' } });
    expect(eiffel.moment).toMatchObject({ kind: 'BUCKET_LIST', bucketItemId: 'bucket-eiffel', happenedOn: '2019-04-14', tripId: 'trip-paris' });
    expect(eiffel.moment.photos).toEqual([expect.objectContaining({ id: 'photo-eiffel', displayUrl: expect.any(String) })]);
    expect(gondola.moment.spot).toEqual({ latitude: 45.43354, longitude: 12.33865, shared: false });
    expect(dolphins).toMatchObject({ countryCode: null, landmark: null, notes: 'Anywhere warm will do.', moment: null });
  });

  it('adds a thing with a place or none, taking a landmark’s place from it', async () => {
    const made = await post(url(), { title: '  Learn to surf  ' });
    expect(made.status).toBe(201);
    expect(made.data.item).toMatchObject({ title: 'Learn to surf', countryCode: null, landmark: null, position: 8, done: false });
    const petra = await post(url(), { title: 'See Petra', landmarkId: 'lm-petra' });
    expect(petra.data.item).toMatchObject({ countryCode: 'JO', landmark: { id: 'lm-petra' } });
    expect((await post(url(), { title: 'Wrong place', countryCode: 'FR', landmarkId: 'lm-petra' })).status).toBe(400);
    expect((await post(url(), { title: '' })).status).toBe(400);
    expect((await post(url(), { title: 'Nowhere', countryCode: 'ZZ' })).status).toBe(400);
  });

  it('holds 500 things at most', async () => {
    const now = new Date().toISOString();
    for (let i = db().bucketItems.length; i < 500; i += 1) {
      db().bucketItems.push({ id: `extra-${i}`, mapId: HOME_MAP, title: `Thing ${i}`, notes: null, countryCode: null, landmarkId: null, position: i, createdById: 'mock-user', createdAt: now, updatedAt: now });
    }
    const full = await post(url(), { title: 'One too many' });
    expect(full.status).toBe(409);
    expect(full.body.message).toBe('This bucket list has 500 things on it, the most a list can have.');
  });

  it('shows the list to everyone on the map; only editors write; no one else sees it', async () => {
    addToSams('Dive the Great Barrier Reef');
    const sams = await list(SAM_MAP);
    expect(sams.map.canEdit).toBe(false);
    expect(sams.items.map((item) => item.title)).toEqual(['Dive the Great Barrier Reef']);
    expect((await post(url(SAM_MAP), { title: 'Mine' })).status).toBe(403);
    expect((await patch(url(SAM_MAP, '/bucket-sam'), { title: 'Mine' })).status).toBe(403);
    expect((await get(url(JO_MAP))).status).toBe(404);
    signOut();
    expect((await get(url())).status).toBe(404);
  });

  it('needs a verified email to write, before anything is looked up', async () => {
    setVerified(false);
    expect((await post(url('no-such-map'), { title: 'Learn to surf' })).status).toBe(403);
    expect((await get(url())).status).toBe(200);
  });

  it('changes a thing, and renames its tick with it', async () => {
    const changed = await patch(url(HOME_MAP, '/bucket-gondola'), { title: 'Ride a gondola at night', notes: 'Under the Rialto' });
    expect(changed.data.item).toMatchObject({ title: 'Ride a gondola at night', notes: 'Under the Rialto', countryCode: 'IT' });
    expect(db().moments.find((m) => m.id === 'moment-bucket-gondola').title).toBe('Ride a gondola at night');
    expect((await patch(url(HOME_MAP, '/nope'), { title: 'x' })).status).toBe(404);
  });

  it('puts the list in a new order, every thing once', async () => {
    const ids = (await list()).items.map((item) => item.id);
    const reversed = [...ids].reverse();
    const moved = await put(url(HOME_MAP, '/order'), { itemIds: reversed });
    expect(moved.data.items.map((item) => item.id)).toEqual(reversed);
    expect(moved.data.progress).toEqual({ items: 8, done: 2 });
    expect((await put(url(HOME_MAP, '/order'), { itemIds: reversed.slice(1) })).status).toBe(400);
  });

  it('ticks one off with a moment of its own, once, taking the thing’s title', async () => {
    const tick = await post(`/api/maps/${HOME_MAP}/moments`, {
      bucketItemId: 'bucket-dolphins',
      kind: 'SAW_OR_DID',
      title: 'Something else',
      happenedOn: '2024-12-01',
      datePrecision: 'DAY',
      countryCode: 'MX',
      photoIds: ['photo-colosseum'],
    });
    expect(tick.status).toBe(201);
    expect(tick.data.moment).toMatchObject({ kind: 'BUCKET_LIST', title: 'Swim with dolphins', bucketItemId: 'bucket-dolphins', countryCode: 'MX' });
    expect((await itemNamed('Swim with dolphins')).done).toBe(true);
    expect((await list()).progress).toEqual({ items: 8, done: 3 });
    // Once only; never a bucket list moment without its thing
    expect((await post(`/api/maps/${HOME_MAP}/moments`, { bucketItemId: 'bucket-dolphins', countryCode: 'MX' })).status).toBe(409);
    expect((await post(`/api/maps/${HOME_MAP}/moments`, { kind: 'BUCKET_LIST', title: 'Loose', countryCode: 'MX' })).status).toBe(400);
    expect((await post(`/api/maps/${HOME_MAP}/moments`, { bucketItemId: 'nope', countryCode: 'MX' })).status).toBe(404);
    // A tick keeps its kind and its thing's title
    const id = tick.data.moment.id;
    expect((await patch(`/api/moments/${id}`, { title: 'Renamed' })).status).toBe(400);
    expect((await patch(`/api/moments/${id}`, { kind: 'SAW_OR_DID' })).status).toBe(400);
    expect((await patch(`/api/moments/${id}`, { text: 'In the bay at dawn' })).status).toBe(200);
    // Taking it off is deleting its moment
    expect((await del(`/api/moments/${id}`)).status).toBe(200);
    expect((await itemNamed('Swim with dolphins')).done).toBe(false);
  });

  it('never lets a viewer tick a thing off', async () => {
    addToSams('Dive the Great Barrier Reef');
    expect((await post(`/api/maps/${SAM_MAP}/moments`, { bucketItemId: 'bucket-sam', countryCode: 'AU' })).status).toBe(403);
  });

  it('shows a hidden tick to viewers as done, without its details', async () => {
    db().moments.find((m) => m.id === 'moment-bucket-eiffel').hidden = true;
    expect((await itemNamed('Kiss at the top of the Eiffel Tower')).moment).toMatchObject({ hidden: true });
    // On Sam's map, where the test user is a viewer
    addToSams('Dive the Great Barrier Reef');
    const now = new Date().toISOString();
    db().moments.push({ id: 'moment-sam-reef', mapId: SAM_MAP, kind: 'BUCKET_LIST', bucketItemId: 'bucket-sam', title: 'Dive the Great Barrier Reef', countryCode: 'AU', hidden: true, travellerIds: [], photoIds: [], createdAt: now, updatedAt: now });
    expect((await list(SAM_MAP)).items[0]).toMatchObject({ done: true, moment: null });
    expect((await list(SAM_MAP)).progress).toEqual({ items: 1, done: 1 });
  });

  it('deletes a thing with its tick; the photos stay', async () => {
    const gone = await del(url(HOME_MAP, '/bucket-eiffel'));
    expect(gone.data).toEqual({ itemId: 'bucket-eiffel', deleted: true });
    expect(db().moments.some((m) => m.id === 'moment-bucket-eiffel')).toBe(false);
    expect(db().photos.some((p) => p.id === 'photo-eiffel')).toBe(true);
    expect((await list()).progress).toEqual({ items: 7, done: 1 });
  });

  it('names the things a photo is a photo of, a hidden tick’s for editors only', async () => {
    expect((await get('/api/photos/photo-venice-grand-canal')).data.photo.bucketItems).toEqual([{ id: 'bucket-gondola', title: 'Ride a gondola in Venice' }]);
    expect((await get('/api/photos/photo-colosseum')).data.photo.bucketItems).toEqual([]);
  });

  it('names them through the map\'s share link too, never a hidden tick\'s, and never through a trip\'s link', async () => {
    const home = db().maps.find((m) => m.id === HOME_MAP);
    home.linkAccess = 'ANYONE_WITH_LINK';
    const venice = db().trips.find((t) => t.id === 'trip-venice');
    venice.linkAccess = 'ANYONE_WITH_LINK';
    signOut();
    const shared = async (code) => (await get(`/api/shared/${code}/photos/photo-venice-grand-canal`)).data.photo.bucketItems;
    expect(await shared(home.shareCode)).toEqual([{ id: 'bucket-gondola', title: 'Ride a gondola in Venice' }]);
    expect(await shared(venice.shareCode)).toEqual([]);
    db().moments.find((m) => m.bucketItemId === 'bucket-gondola').hidden = true;
    expect(await shared(home.shareCode)).toEqual([]);
  });

  it('gives the tick’s pin its thing, drawn gold on the map', async () => {
    const { data } = await get(`/api/maps/${HOME_MAP}`);
    expect(data.map.momentSpots.find((s) => s.id === 'moment-bucket-gondola')).toMatchObject({ bucketItemId: 'bucket-gondola' });
    expect(data.map.momentSpots.find((s) => s.id === 'moment-engaged')).toMatchObject({ bucketItemId: null });
  });
});

describe('the bucket list’s badges in mock mode', () => {
  it('shows them once a map has a list: the first earned, half way three more, and a badge for each year', async () => {
    const { data } = await get(`/api/maps/${HOME_MAP}/badges`);
    const bucket = Object.fromEntries(data.badges.filter((b) => b.group === 'bucket').map((b) => [b.key, b]));
    expect(Object.keys(bucket)).toEqual(['bucket-1', 'bucket-5', 'bucket-10', 'bucket-25', 'bucket-50', 'bucket-100', 'bucket-half', 'bucket-all', 'bucket-year-2019', 'bucket-year-2026']);
    expect(bucket['bucket-year-2019']).toMatchObject({ year: 2019, have: 1, need: 1, earnedAt: expect.any(String) });
    expect(bucket['bucket-1'].earnedAt).not.toBeNull();
    expect(bucket['bucket-half']).toMatchObject({ have: 2, need: 5, earnedAt: null });
    expect(bucket['bucket-all']).toMatchObject({ have: 2, need: 10, earnedAt: null });
    // Sam's map has no list: no bucket list badges
    const sams = (await get(`/api/maps/${SAM_MAP}/badges`)).data;
    expect(sams.badges.some((b) => b.group === 'bucket')).toBe(false);
  });

  it('tells the first badge’s story with the first thing done', async () => {
    const { data } = await get(`/api/maps/${HOME_MAP}/badges/bucket-1`);
    expect(data.story).toMatchObject({ kind: 'bucket', need: 1, have: 1, earnedWith: 0 });
    expect(data.story.items).toEqual([{ itemId: 'bucket-eiffel', title: 'Kiss at the top of the Eiffel Tower', code: 'FR', on: '2019-04-14', datePrecision: 'DAY', year: 2019 }]);
  });

  it('tells a year\'s story with everything ticked off that year', async () => {
    const { data } = await get(`/api/maps/${HOME_MAP}/badges/bucket-year-2026`);
    expect(data.story).toMatchObject({ measure: 'bucketYear', year: 2026, earnedWith: 0 });
    expect(data.story.items.map((item) => item.title)).toEqual(['Ride a gondola in Venice']);
  });

  it('orders a story’s ticks as the server does, a hidden one’s day and place kept from viewers', () => {
    const ticks = [
      { bucketItemId: 'b', title: 'B', countryCode: 'IS', happenedOn: '2024-02-01', datePrecision: 'MONTH', hidden: true, createdAt: '2026-12-01T00:00:00.000Z' },
      { bucketItemId: 'a', title: 'A', countryCode: 'MX', happenedOn: '2019-07-14', datePrecision: 'DAY', hidden: false, createdAt: '2026-12-02T00:00:00.000Z' },
      { bucketItemId: 'c', title: 'C', countryCode: null, happenedOn: null, datePrecision: null, hidden: false, createdAt: '2026-12-03T00:00:00.000Z' },
    ];
    const asDates = (rows) => rows.map((t) => ({ ...t, happenedOn: t.happenedOn ? new Date(t.happenedOn) : null, createdAt: new Date(t.createdAt) }));
    for (const includeHidden of [true, false]) {
      expect(mockBucketItems(ticks, { includeHidden })).toEqual(serverBucketItems(asDates(ticks), { includeHidden }));
    }
    expect(mockBucketItems(ticks, { includeHidden: false })[0]).toEqual({ itemId: 'a', title: 'A', code: 'MX', on: '2019-07-14', datePrecision: 'DAY', year: 2019 });
  });
});

describe('“Your data” in mock mode', () => {
  it('carries the list in order, each tick by its moment', async () => {
    const home = (await get(`/api/users/export/maps/${HOME_MAP}`)).data.map;
    expect(home.bucketList).toHaveLength(8);
    expect(home.bucketList[0]).toEqual({
      id: 'bucket-eiffel',
      title: 'Kiss at the top of the Eiffel Tower',
      notes: null,
      countryCode: 'FR',
      landmark: 'Eiffel Tower',
      done: true,
      momentId: 'moment-bucket-eiffel',
      added: expect.any(String),
    });
    expect(home.moments.find((m) => m.id === 'moment-bucket-eiffel').bucketItemId).toBe('bucket-eiffel');
    expect(home.moments.find((m) => m.id === 'moment-engaged').bucketItemId).toBeNull();
  });
});
