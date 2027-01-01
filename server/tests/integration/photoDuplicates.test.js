// Photos already on a map (2 Jan 2027, the browser test run's finding 33: the scan uploaded the
// Paris and Rome photos a second time; docs/API.md "Uploading"): each photo's file hash is kept
// from its confirm, and POST /maps/:mapId/photos/duplicates says which of the hashes sent are on
// the map, for its editors only, counting only its live photos on a live map.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';
import { findPhotoHashesOnMap } from '../../src/domain/photos.js';
import { EVENT_MESSAGES } from '../../src/utils/responses/responses.js';

afterAll(cleanUp);

const hash = (n) => n.toString(16).padStart(64, '0');
const EIFFEL = 'ab'.repeat(32);
const COLOSSEUM = 'cd'.repeat(32);

describe('photos already on a map', () => {
  let owner;
  let editor;
  let viewer;
  let tripEditor;
  let stranger;
  let map;
  let otherMap;
  let trip;
  const check = (who, body, mapId = map.id) => who.agent.post(`/api/maps/${mapId}/photos/duplicates`).send(body);

  beforeAll(async () => {
    owner = await signUp('DupOwner');
    editor = await signUp('DupEditor');
    viewer = await signUp('DupViewer');
    tripEditor = await signUp('DupTripEditor');
    stranger = await signUp('DupStranger');
    map = await defaultMapOf(owner.agent);
    await prisma.mapMember.createMany({
      data: [
        { mapId: map.id, userId: editor.user.id, role: 'EDITOR' },
        { mapId: map.id, userId: viewer.user.id, role: 'VIEWER' },
      ],
    });
    trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Rome', startDate: '2026-05-01', endDate: '2026-05-04' })).trip;
    await prisma.tripMember.create({ data: { tripId: trip.id, userId: tripEditor.user.id, role: 'EDITOR' } });
    const created = await owner.agent.post('/api/maps').send({ name: 'Another map', groupType: 'SOLO', travellers: [{ name: 'Me' }] });
    expect(created.status).toBe(201);
    otherMap = data(created).map;
  });

  it('keeps the hash sent with a photo’s confirm, in lower case', async () => {
    const res = await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', contentHash: EIFFEL.toUpperCase() });
    expect(res.status).toBe(201);
    const row = await prisma.photo.findUnique({ where: { id: data(res).photo.id }, select: { contentHash: true } });
    expect(row.contentHash).toBe(EIFFEL);
    // …and never shows it, not even to its editors
    expect(JSON.stringify(data(res))).not.toContain(EIFFEL);
    expect(JSON.stringify(data(await owner.agent.get(`/api/photos/${data(res).photo.id}`)))).not.toContain(EIFFEL);
  });

  it('keeps none when none is sent, and refuses one that isn’t a hash', async () => {
    const res = await uploadPhoto(owner.agent, map.id, { countryCode: 'FR' });
    expect(res.status).toBe(201);
    expect((await prisma.photo.findUnique({ where: { id: data(res).photo.id } })).contentHash).toBeNull();
    expect((await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', contentHash: 'not-a-hash' })).status).toBe(400);
    expect((await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', contentHash: 'a'.repeat(63) })).status).toBe(400);
  });

  it('says which of the hashes sent are on the map, each once', async () => {
    // A second copy, added anyway: still said once
    expect((await uploadPhoto(owner.agent, map.id, { countryCode: 'FR', contentHash: EIFFEL })).status).toBe(201);
    const res = await check(owner, { hashes: [EIFFEL, hash(1), EIFFEL.toUpperCase()] });
    expect(res.status).toBe(200);
    expect(data(res)).toEqual({ hashes: [EIFFEL] });
  });

  it('answers the map’s editors, not its viewers (403) or anyone else (404)', async () => {
    expect(data(await check(editor, { hashes: [EIFFEL] }))).toEqual({ hashes: [EIFFEL] });
    expect((await check(viewer, { hashes: [EIFFEL] })).status).toBe(403);
    expect((await check(stranger, { hashes: [EIFFEL] })).status).toBe(404);
    // Without its trip, a trip-only editor has no role on the map at all (as for the presign)
    expect((await check(tripEditor, { hashes: [EIFFEL] })).status).toBe(404);
    expect((await check(owner, { hashes: [EIFFEL] }, 'not-a-map')).status).toBe(404);
  });

  it('tells a trip-only editor only about their trip’s photos, and a map editor about the whole map', async () => {
    expect((await uploadPhoto(owner.agent, map.id, { tripId: trip.id, countryCode: 'IT', contentHash: COLOSSEUM })).status).toBe(201);
    const onTrip = await check(tripEditor, { tripId: trip.id, hashes: [EIFFEL, COLOSSEUM] });
    expect(onTrip.status).toBe(200);
    expect(data(onTrip)).toEqual({ hashes: [COLOSSEUM] });
    expect(data(await check(editor, { tripId: trip.id, hashes: [EIFFEL, COLOSSEUM] })).hashes.sort()).toEqual([EIFFEL, COLOSSEUM].sort());
    expect((await check(stranger, { tripId: trip.id, hashes: [COLOSSEUM] })).status).toBe(404);
  });

  it('counts only this map’s photos', async () => {
    const other = 'ef'.repeat(32);
    expect((await uploadPhoto(owner.agent, otherMap.id, { countryCode: 'ES', contentHash: other })).status).toBe(201);
    expect(data(await check(owner, { hashes: [other] }))).toEqual({ hashes: [] });
    expect(data(await check(owner, { hashes: [other, EIFFEL] }, otherMap.id))).toEqual({ hashes: [other] });
  });

  it('forgets a deleted photo', async () => {
    const gone = '12'.repeat(32);
    const res = await uploadPhoto(owner.agent, map.id, { countryCode: 'DE', contentHash: gone });
    expect(data(await check(owner, { hashes: [gone] }))).toEqual({ hashes: [gone] });
    expect((await owner.agent.delete(`/api/photos/${data(res).photo.id}`)).status).toBe(200);
    expect(data(await check(owner, { hashes: [gone] }))).toEqual({ hashes: [] });
  });

  it('counts nothing on a map in the bin', async () => {
    const binned = '34'.repeat(32);
    const made = data(await owner.agent.post('/api/maps').send({ name: 'Soon binned', groupType: 'SOLO', travellers: [{ name: 'Me' }] })).map;
    expect((await uploadPhoto(owner.agent, made.id, { countryCode: 'PT', contentHash: binned })).status).toBe(201);
    expect((await owner.agent.delete(`/api/maps/${made.id}`)).status).toBe(200);
    expect((await check(owner, { hashes: [binned] }, made.id)).status).toBe(404);
    // …and the query itself leaves a binned map's photos out
    expect(await findPhotoHashesOnMap({ mapId: made.id, hashes: [binned] })).toEqual([]);
  });

  it(`takes up to 500 hashes at once, and refuses more or anything but hashes (400)`, async () => {
    const full = Array.from({ length: 500 }, (_, i) => hash(i + 10));
    expect((await check(owner, { hashes: [...full.slice(0, 499), EIFFEL] })).status).toBe(200);
    const over = await check(owner, { hashes: [...full, EIFFEL] });
    expect(over.status).toBe(400);
    expect(over.body.message).toBe('Check at most 500 photos at a time.');
    for (const body of [{}, { hashes: [] }, { hashes: 'x' }, { hashes: ['nope'] }]) {
      expect((await check(owner, body)).status, JSON.stringify(body)).toBe(400);
    }
    expect((await check(owner, { tripId: 'not-a-trip', hashes: [EIFFEL] })).status).toBe(404);
  });

  it('needs a verified email, as adding the photos does (403)', async () => {
    const unverified = await signUp('DupUnverified', { verified: false });
    const theirs = await defaultMapOf(unverified.agent);
    const res = await check(unverified, { hashes: [EIFFEL] }, theirs.id);
    expect(res.status).toBe(403);
    expect(res.body.message).toBe(EVENT_MESSAGES.contentNeedsVerifiedEmail);
  });
});
