// The bucket list (docs/API.md "Bucket list"; 10 Dec 2026, the user's wish): a map's own list
// of things to do, written, reordered and ticked off by its owner alone (1 Jan 2027), read by
// everyone on the map, each ticked off by a moment of the kind BUCKET_LIST, with its badges.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

describe('the bucket list', () => {
  let owner;
  let viewer;
  let outsider;
  let unverified;
  let map;
  let traveller;
  const url = (rest = '') => `/api/maps/${map.id}/bucket-list${rest}`;
  const listOf = async (who) => data(await who.agent.get(url()));
  const add = (who, body) => who.agent.post(url()).send(body);
  const tick = (who, itemId, body = {}) =>
    who.agent.post(`/api/maps/${map.id}/moments`).send({ bucketItemId: itemId, countryCode: 'MX', happenedOn: '2019-07-14', ...body });

  beforeAll(async () => {
    [owner, viewer, outsider] = await Promise.all([signUp('BucketOwner'), signUp('BucketViewer'), signUp('BucketOutsider')]);
    unverified = await signUp('BucketUnverified', { verified: false });
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    traveller = data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers[0];
  });

  it('starts empty, with no bucket list badges', async () => {
    expect(await listOf(owner)).toEqual({
      // The map it's on, for the list's own page
      map: { id: map.id, name: map.name, splitUk: expect.any(Boolean), canEdit: true },
      items: [],
      progress: { items: 0, done: 0 },
    });
    const { badges } = data(await owner.agent.get(`/api/maps/${map.id}/badges`));
    expect(badges.some((b) => b.group === 'bucket')).toBe(false);
  });

  it('adds things in order, with a place or none', async () => {
    const first = await add(owner, { title: 'Swim with dolphins' });
    expect(first.status).toBe(201);
    expect(data(first).item).toMatchObject({ title: 'Swim with dolphins', notes: null, countryCode: null, landmark: null, position: 0, done: false, moment: null });
    const second = await add(owner, { title: '  See the Northern Lights ', notes: 'In winter', countryCode: 'IS' });
    expect(data(second).item).toMatchObject({ title: 'See the Northern Lights', notes: 'In winter', countryCode: 'IS', position: 1 });
    expect((await listOf(owner)).items.map((i) => i.title)).toEqual(['Swim with dolphins', 'See the Northern Lights']);
  });

  it('takes a landmark’s place from the landmark', async () => {
    const eiffel = await prisma.landmark.findFirst({ where: { countryCode: 'FR' }, select: { id: true, name: true } });
    const res = await add(owner, { title: 'Picnic under it', landmarkId: eiffel.id });
    expect(res.status).toBe(201);
    expect(data(res).item).toMatchObject({ countryCode: 'FR', landmark: { id: eiffel.id, name: eiffel.name } });
    // A landmark that isn't in the place given
    expect((await add(owner, { title: 'Wrong place', countryCode: 'IT', landmarkId: eiffel.id })).status).toBe(400);
  });

  it('refuses a title missing, a place that isn’t one, and a landmark that isn’t real', async () => {
    expect((await add(owner, { title: '' })).status).toBe(400);
    expect((await add(owner, { title: 'Somewhere', countryCode: 'QQ' })).status).toBe(400);
    expect((await add(owner, { title: 'Somewhere', landmarkId: '00000000-0000-4000-8000-000000000000' })).status).toBe(400);
  });

  it('shows the list to everyone on the map; only its owner writes; no one else sees it', async () => {
    expect((await listOf(viewer)).items).toHaveLength(3);
    expect((await listOf(viewer)).map.canEdit).toBe(false);
    expect((await add(viewer, { title: 'Mine' })).status).toBe(403);
    expect((await outsider.agent.get(url())).status).toBe(404);
    expect((await add(outsider, { title: 'Mine' })).status).toBe(404);
    expect((await anon().get(url())).status).toBe(401);
  });

  it('needs a verified email to write', async () => {
    const theirs = await defaultMapOf(unverified.agent);
    expect((await unverified.agent.post(`/api/maps/${theirs.id}/bucket-list`).send({ title: 'Climb a mountain' })).status).toBe(403);
    expect((await unverified.agent.get(`/api/maps/${theirs.id}/bucket-list`)).status).toBe(200);
  });

  it('changes an item, and moves a place with its landmark', async () => {
    const { items } = await listOf(owner);
    const picnic = items.find((i) => i.title === 'Picnic under it');
    const res = await owner.agent.patch(url(`/${picnic.id}`)).send({ title: 'A picnic in Paris', countryCode: 'IT' });
    expect(res.status).toBe(200);
    // A new place the landmark isn't in takes the landmark off
    expect(data(res).item).toMatchObject({ title: 'A picnic in Paris', countryCode: 'IT', landmark: null });
    expect((await owner.agent.patch(url(`/${picnic.id}`)).send({ title: '' })).status).toBe(400);
    expect((await owner.agent.patch(url('/00000000-0000-4000-8000-000000000000')).send({ title: 'x' })).status).toBe(404);
  });

  it('puts the list in a new order, every item once', async () => {
    const ids = (await listOf(owner)).items.map((i) => i.id);
    const res = await owner.agent.put(url('/order')).send({ itemIds: [ids[2], ids[0], ids[1]] });
    expect(res.status).toBe(200);
    expect(data(res).items.map((i) => i.id)).toEqual([ids[2], ids[0], ids[1]]);
    expect((await owner.agent.put(url('/order')).send({ itemIds: [ids[0], ids[1]] })).status).toBe(400);
    expect((await viewer.agent.put(url('/order')).send({ itemIds: ids })).status).toBe(403);
  });

  it('ticks one off with a moment: when, where, the pin, who and its photos', async () => {
    const dolphins = (await listOf(owner)).items.find((i) => i.title === 'Swim with dolphins');
    const photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'MX' })).photo;
    const res = await tick(owner, dolphins.id, {
      kind: 'WEDDING',
      title: 'Something else',
      spot: { latitude: 20.63, longitude: -87.07, shared: true },
      travellerIds: [traveller.id],
      photoIds: [photo.id],
      text: 'Off Cozumel',
    });
    expect(res.status).toBe(201);
    // Its kind and title are the item's, whatever was sent
    expect(data(res).moment).toMatchObject({ kind: 'BUCKET_LIST', title: 'Swim with dolphins', bucketItemId: dolphins.id, happenedOn: '2019-07-14' });

    const item = (await listOf(owner)).items.find((i) => i.id === dolphins.id);
    expect(item.done).toBe(true);
    expect(item.moment).toMatchObject({ countryCode: 'MX', text: 'Off Cozumel', travellerIds: [traveller.id], spot: { latitude: 20.63, longitude: -87.07, shared: true } });
    expect(item.moment.photos).toEqual([{ id: photo.id, thumbUrl: expect.any(String), displayUrl: expect.any(String) }]);
    expect((await listOf(owner)).progress).toEqual({ items: 3, done: 1 });

    // Its pin is the map's, as a moment's; its photo is tagged with the item
    const detail = data(await owner.agent.get(`/api/maps/${map.id}`)).map;
    expect(detail.momentSpots.find((s) => s.bucketItemId === dolphins.id)).toMatchObject({ kind: 'BUCKET_LIST', title: 'Swim with dolphins' });
    expect(data(await viewer.agent.get(`/api/photos/${photo.id}`)).photo.bucketItems).toEqual([{ id: dolphins.id, title: 'Swim with dolphins' }]);
    // And through the map's share link, as a viewer sees it
    await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' });
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    expect(data(await anon().get(`/api/shared/${shareCode}/photos/${photo.id}`)).photo.bucketItems).toEqual([{ id: dolphins.id, title: 'Swim with dolphins' }]);
  });

  it('ticks a thing off once, and only for the map’s owner', async () => {
    const dolphins = (await listOf(owner)).items.find((i) => i.title === 'Swim with dolphins');
    expect((await tick(owner, dolphins.id)).status).toBe(409);
    const lights = (await listOf(owner)).items.find((i) => i.title === 'See the Northern Lights');
    expect((await tick(viewer, lights.id, { countryCode: 'IS' })).status).toBe(403);
    expect((await tick(owner, '00000000-0000-4000-8000-000000000000')).status).toBe(404);
  });

  it('never makes a bucket list moment without an item, nor changes a tick’s kind or title', async () => {
    const plain = await owner.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'BUCKET_LIST', title: 'Sneaky', countryCode: 'FR' });
    expect(plain.status).toBe(400);
    const dolphins = (await listOf(owner)).items.find((i) => i.title === 'Swim with dolphins');
    const momentId = dolphins.moment.id;
    expect((await owner.agent.patch(`/api/moments/${momentId}`).send({ kind: 'SAW_OR_DID' })).status).toBe(400);
    expect((await owner.agent.patch(`/api/moments/${momentId}`).send({ title: 'Other words' })).status).toBe(400);
    // The same title, and everything else, change as any moment's
    const ok = await owner.agent.patch(`/api/moments/${momentId}`).send({ title: 'Swim with dolphins', kind: 'BUCKET_LIST', happenedOn: '2019-07' });
    expect(ok.status).toBe(200);
    expect(data(ok).moment).toMatchObject({ happenedOn: '2019-07-01', datePrecision: 'MONTH' });
    // A plain moment can't become one
    const other = data(await owner.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', title: 'A day out', countryCode: 'FR' })).moment;
    expect((await owner.agent.patch(`/api/moments/${other.id}`).send({ kind: 'BUCKET_LIST' })).status).toBe(400);
  });

  it('renames its tick when the item is renamed', async () => {
    const dolphins = (await listOf(owner)).items.find((i) => i.title === 'Swim with dolphins');
    await owner.agent.patch(url(`/${dolphins.id}`)).send({ title: 'Swim with wild dolphins' });
    const moment = await prisma.moment.findUnique({ where: { id: dolphins.moment.id }, select: { title: true } });
    expect(moment.title).toBe('Swim with wild dolphins');
  });

  it('shows a hidden tick to viewers as done, without its details', async () => {
    const dolphins = (await listOf(owner)).items.find((i) => i.title === 'Swim with wild dolphins');
    await owner.agent.patch(`/api/moments/${dolphins.moment.id}`).send({ hidden: true });
    const seen = (await listOf(viewer)).items.find((i) => i.id === dolphins.id);
    expect(seen).toMatchObject({ done: true, moment: null });
    // Its photo doesn't say so to a viewer, or through the share link
    const photoId = dolphins.moment.photos[0].id;
    expect(data(await viewer.agent.get(`/api/photos/${photoId}`)).photo.bucketItems).toEqual([]);
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    expect(data(await anon().get(`/api/shared/${shareCode}/photos/${photoId}`)).photo.bucketItems).toEqual([]);
    await owner.agent.patch(`/api/moments/${dolphins.moment.id}`).send({ hidden: false });
  });

  it('awards the first thing done, and shows the bucket list badges once there’s a list', async () => {
    const { badges, newlyEarned } = data(await owner.agent.get(`/api/maps/${map.id}/badges`));
    expect(newlyEarned).toContain('bucket-1');
    expect(badges.find((b) => b.key === 'bucket-1')).toMatchObject({ earnedAt: expect.any(String) });
    expect(badges.find((b) => b.key === 'bucket-all')).toMatchObject({ have: 1, need: 10, earnedAt: null });
    // A badge for the year it was done in, with everything ticked off that year
    expect(newlyEarned).toContain('bucket-year-2019');
    expect(badges.find((b) => b.key === 'bucket-year-2019')).toMatchObject({ group: 'bucket', year: 2019, have: 1, need: 1, earnedAt: expect.any(String) });
    const year = data(await owner.agent.get(`/api/maps/${map.id}/badges/bucket-year-2019`)).story;
    expect(year).toMatchObject({ measure: 'bucketYear', year: 2019, earnedWith: 0, items: [{ title: 'Swim with wild dolphins', year: 2019 }] });
    expect(data(await owner.agent.get(`/api/maps/${map.id}/badge-stories`)).stories['bucket-year-2019']).toMatchObject({ year: 2019 });
    const { story } = data(await owner.agent.get(`/api/maps/${map.id}/badges/bucket-1`));
    expect(story).toMatchObject({ kind: 'bucket', earnedWith: 0, items: [{ title: 'Swim with wild dolphins', code: 'MX', on: '2019-07-01' }] });
    // A hidden tick's story keeps its day and place from a viewer (its title is on the list anyway)
    const tick = story.items[0];
    const dolphins = (await listOf(owner)).items.find((i) => i.id === tick.itemId);
    await owner.agent.patch(`/api/moments/${dolphins.moment.id}`).send({ hidden: true });
    const seen = data(await viewer.agent.get(`/api/maps/${map.id}/badges/bucket-1`)).story;
    expect(seen.items).toEqual([{ itemId: dolphins.id, title: 'Swim with wild dolphins', code: null, on: null, datePrecision: null, year: null }]);
    // Its year's badge, awarded, stays listed; its story shows the viewer nothing of the hidden tick
    expect(data(await viewer.agent.get(`/api/maps/${map.id}/badges`)).badges.find((b) => b.key === 'bucket-year-2019')).toMatchObject({ earnedAt: expect.any(String) });
    expect(data(await viewer.agent.get(`/api/maps/${map.id}/badges/bucket-year-2019`)).story).toMatchObject({ items: [], earnedWith: null });
    await owner.agent.patch(`/api/moments/${dolphins.moment.id}`).send({ hidden: false });
  });

  it('takes a tick off by deleting its moment, and keeps the badge', async () => {
    const dolphins = (await listOf(owner)).items.find((i) => i.title === 'Swim with wild dolphins');
    expect((await owner.agent.delete(`/api/moments/${dolphins.moment.id}`)).status).toBe(200);
    expect((await listOf(owner)).items.find((i) => i.id === dolphins.id)).toMatchObject({ done: false, moment: null });
    const { badges } = data(await owner.agent.get(`/api/maps/${map.id}/badges`));
    expect(badges.find((b) => b.key === 'bucket-1').earnedAt).not.toBeNull();
    expect(badges.find((b) => b.key === 'bucket-year-2019')).toMatchObject({ year: 2019, have: 1, earnedAt: expect.any(String) });
  });

  it('deletes an item with its tick; the photos stay', async () => {
    const lights = (await listOf(owner)).items.find((i) => i.title === 'See the Northern Lights');
    const photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'IS' })).photo;
    const moment = data(await tick(owner, lights.id, { countryCode: 'IS', photoIds: [photo.id] })).moment;
    expect((await viewer.agent.delete(url(`/${lights.id}`))).status).toBe(403);
    expect((await owner.agent.delete(url(`/${lights.id}`))).status).toBe(200);
    expect(await prisma.moment.findUnique({ where: { id: moment.id } })).toBeNull();
    expect(await prisma.photo.findUnique({ where: { id: photo.id } })).not.toBeNull();
    expect((await listOf(owner)).items.map((i) => i.title)).not.toContain('See the Northern Lights');
  });

  it('carries the list in “Your data”, each tick by its moment', async () => {
    const exported = data(await owner.agent.get(`/api/users/export/maps/${map.id}`)).map;
    expect(exported.bucketList.map((b) => b.title)).toContain('Swim with wild dolphins');
    expect(exported.bucketList.every((b) => b.done === Boolean(b.momentId))).toBe(true);
  });
});

// 1 Jan 2027, the user's decision: the list is its owner's alone. The map's co-owners and editors
// read it without changing it, and someone added to one of its trips can't untick a thing by
// deleting a tick put on that trip (the bug hunt: they could).
describe('only the map’s owner changes the bucket list', () => {
  let owner;
  let coOwner;
  let editor;
  let tripEditor;
  let map;
  let trip;
  let item;
  let ticked;
  const url = (rest = '') => `/api/maps/${map.id}/bucket-list${rest}`;
  const tickOnTrip = (who, itemId) =>
    who.agent.post(`/api/maps/${map.id}/moments`).send({ bucketItemId: itemId, tripId: trip.id, countryCode: 'EG', happenedOn: '2021-03-02' });

  beforeAll(async () => {
    [owner, coOwner, editor, tripEditor] = await Promise.all([signUp('ListOwner'), signUp('ListCoOwner'), signUp('ListEditor'), signUp('ListTripEditor')]);
    map = data(await owner.agent.post('/api/maps').send({ name: 'Our list', groupType: 'COUPLE', travellers: [{ name: 'Me' }, { name: 'Partner' }] })).map;
    const partner = data(await owner.agent.get(`/api/maps/${map.id}`)).map.travellers.find((t) => t.name === 'Partner');
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: coOwner.email, role: 'CO_OWNER', travellerId: partner.id })).status).toBe(201);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: editor.email, role: 'EDITOR' })).status).toBe(201);
    trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Cairo', startDate: '2021-03-01', endDate: '2021-03-05' })).trip;
    expect((await owner.agent.post(`/api/trips/${trip.id}/members`).send({ email: tripEditor.email, role: 'EDITOR' })).status).toBe(201);
    item = data(await owner.agent.post(url()).send({ title: 'See the pyramids', countryCode: 'EG' })).item;
    const nile = data(await owner.agent.post(url()).send({ title: 'Sail the Nile', countryCode: 'EG' })).item;
    // The owner ticks one off, on the trip
    const res = await tickOnTrip(owner, nile.id);
    expect(res.status).toBe(201);
    ticked = { itemId: nile.id, momentId: data(res).moment.id };
  });

  it('lets the co-owner and an editor read it, never write it', async () => {
    expect(data(await owner.agent.get(url())).map.canEdit).toBe(true);
    for (const who of [coOwner, editor]) {
      const list = data(await who.agent.get(url()));
      expect(list.map.canEdit).toBe(false);
      expect(list.items).toHaveLength(2);
      const added = await who.agent.post(url()).send({ title: 'Mine' });
      expect(added.status).toBe(403);
      expect(added.body.message).toBe("Only the map's owner can change its bucket list.");
      expect((await who.agent.patch(url(`/${item.id}`)).send({ title: 'Changed' })).status).toBe(403);
      expect((await who.agent.put(url('/order')).send({ itemIds: [ticked.itemId, item.id] })).status).toBe(403);
      expect((await who.agent.delete(url(`/${item.id}`))).status).toBe(403);
    }
    expect(data(await owner.agent.get(url())).items.map((i) => i.title)).toEqual(['See the pyramids', 'Sail the Nile']);
  });

  it('lets no one else tick a thing off, change a tick or take one off, a trip-only editor included', async () => {
    for (const who of [coOwner, editor, tripEditor]) {
      expect((await tickOnTrip(who, item.id)).status).toBe(403);
      expect((await who.agent.patch(`/api/moments/${ticked.momentId}`).send({ hidden: true })).status).toBe(403);
      expect((await who.agent.delete(`/api/moments/${ticked.momentId}`)).status).toBe(403);
    }
    const { items } = data(await owner.agent.get(url()));
    expect(items.map((i) => [i.title, i.done])).toEqual([['See the pyramids', false], ['Sail the Nile', true]]);
    // Their own moments on the trip stay theirs to change
    const own = await tripEditor.agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', title: 'A felucca ride', tripId: trip.id, countryCode: 'EG' });
    expect(own.status).toBe(201);
    expect((await tripEditor.agent.delete(`/api/moments/${data(own).moment.id}`)).status).toBe(200);
    // The owner takes the tick off
    expect((await owner.agent.delete(`/api/moments/${ticked.momentId}`)).status).toBe(200);
    expect(data(await owner.agent.get(url())).items.every((i) => !i.done)).toBe(true);
  });
});
