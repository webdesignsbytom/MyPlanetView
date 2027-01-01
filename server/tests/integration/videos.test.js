// First Class videos in Mux (docs/API.md "Videos"): uploaded straight to Mux, saved with a
// ticket, PROCESSING until Mux converts them (its notice or a check when an editor opens
// one), then played by anyone who can see them from signed links.
import crypto from 'node:crypto';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { PASSWORD, anon, cleanUp, data, defaultMapOf, givePlan, prisma, signUp, uploadVideo } from './helpers.js';

afterAll(cleanUp);

const assets = () => globalThis.__fakeMux.assets;
const uploads = () => globalThis.__fakeMux.uploads;
const tokenOf = (url) => JSON.parse(Buffer.from(new URL(url).searchParams.get('token').split('.')[1], 'base64url').toString());
const notice = (body, { secret = process.env.MUX_WEBHOOK_SECRET, time = Math.floor(Date.now() / 1000) } = {}) => {
  const raw = JSON.stringify(body);
  const sig = crypto.createHmac('sha256', secret).update(`${time}.${raw}`).digest('hex');
  return anon().post('/api/videos/stream-webhook').set('Content-Type', 'application/json').set('Mux-Signature', `t=${time},v1=${sig}`).send(raw);
};

describe('videos', () => {
  let owner;
  let viewer;
  let map;

  beforeAll(async () => {
    owner = await signUp('VideoOwner');
    viewer = await signUp('VideoViewer');
    map = await defaultMapOf(owner.agent);
    await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' });
  });

  it('are First Class only, and never go through the photo upload', async () => {
    expect((await uploadVideo(owner.agent, map.id)).status).toBe(403);
    await givePlan(owner.user.id, { plan: 'REGULAR' });
    const business = await uploadVideo(owner.agent, map.id);
    expect(business.status).toBe(403);
    expect(business.body.message).toMatch(/First Class/);
    expect(business.body).toMatchObject({ limit: 'videos', used: null, max: null });
    await givePlan(owner.user.id, { plan: 'PREMIUM' });
    expect(data(await owner.agent.get(`/api/maps/${map.id}`)).map.uploadRules.videos).toMatchObject({ perCountry: 20, maxSeconds: 180 });
    const viaPhotos = await owner.agent.post(`/api/maps/${map.id}/photos/presign`).send({ kind: 'VIDEO', files: [] });
    expect(viaPhotos.status).toBe(400);
  });

  it('start a signed, 1080p upload from the site only, then save it as processing', async () => {
    const res = await uploadVideo(owner.agent, map.id, { caption: 'Geysir going off', countryCode: 'IS' });
    expect(res.status).toBe(201);
    const saved = data(res).photo;
    expect(saved).toMatchObject({ kind: 'VIDEO', durationS: 90, countryCode: 'IS', videoState: 'PROCESSING', thumbUrl: null, videoUrl: null, latitude: null });
    expect(uploads().get(res.uploadId)).toMatchObject({
      cors_origin: 'http://localhost:5173',
      timeout: 6 * 60 * 60,
      new_asset_settings: { playback_policies: ['signed'], max_resolution_tier: '1080p', passthrough: saved.id },
    });
    const asset = assets().get(res.streamUid);
    expect(await prisma.photo.findUnique({ where: { id: saved.id } })).toMatchObject({
      streamUid: res.streamUid,
      streamPlaybackId: asset.playback_ids[0].id,
      videoBytes: 90_000_000,
    });

    // Not shown below editor until it's converted
    expect((await viewer.agent.get(`/api/photos/${saved.id}`)).status).toBe(404);
    expect(data(await viewer.agent.get(`/api/maps/${map.id}/photos`)).photos.map((p) => p.id)).not.toContain(saved.id);
    expect(data(await owner.agent.get(`/api/maps/${map.id}/photos`)).photos.find((p) => p.id === saved.id)).toMatchObject({ videoState: 'PROCESSING' });
  });

  it('become ready from Mux’s notice, and play from signed Mux links', async () => {
    const res = await uploadVideo(owner.agent, map.id, { countryCode: 'NO', durationS: 30 });
    const id = data(res).photo.id;
    globalThis.__fakeMuxReady(res.streamUid, { duration: 29.4 });
    // A notice about something other than a video changes nothing
    expect((await notice({ type: 'video.upload.asset_created', data: { id: res.uploadId } })).body).toMatchObject({ updated: 0 });
    const signedNotice = await notice({ type: 'video.asset.ready', data: assets().get(res.streamUid) });
    expect(signedNotice.status).toBe(200);
    expect(signedNotice.body).toMatchObject({ received: true, updated: 1 });

    const forViewer = data(await viewer.agent.get(`/api/photos/${id}`)).photo;
    expect(forViewer).toMatchObject({ kind: 'VIDEO', durationS: 30 });
    expect(forViewer).not.toHaveProperty('videoState');
    const playbackId = assets().get(res.streamUid).playback_ids[0].id;
    expect(forViewer.videoUrl).toMatch(new RegExp(`^https://stream\\.mux\\.com/${playbackId}\\.m3u8\\?token=[\\w-]+\\.[\\w-]+\\.[\\w-]+$`));
    expect(forViewer.thumbUrl).toMatch(new RegExp(`^https://image\\.mux\\.com/${playbackId}/thumbnail\\.jpg\\?token=`));
    // Each token is the video's, signed with the environment's key: one to play, one per thumbnail size
    expect(tokenOf(forViewer.videoUrl)).toMatchObject({ sub: playbackId, aud: 'v', kid: 'it-signing-key' });
    expect(tokenOf(forViewer.thumbUrl)).toMatchObject({ sub: playbackId, aud: 't', height: 400, time: 1 });
    expect(tokenOf(forViewer.displayUrl)).toMatchObject({ aud: 't', height: 1080 });

    const listed = data(await viewer.agent.get(`/api/maps/${map.id}/photos?order=taken&display=1`)).photos.find((p) => p.id === id);
    expect(listed).toMatchObject({ videoUrl: expect.stringContaining('.m3u8'), displayUrl: expect.stringContaining('image.mux.com') });
    expect(data(await viewer.agent.get(`/api/maps/${map.id}/photos`)).photos.find((p) => p.id === id)).not.toHaveProperty('videoUrl');
  });

  it('refuse a notice with a bad or stale signature', async () => {
    const body = { type: 'video.asset.ready', data: { id: 'x', status: 'ready' } };
    expect((await notice(body, { secret: 'wrong' })).status).toBe(400);
    expect((await notice(body, { time: Math.floor(Date.now() / 1000) - 3600 })).status).toBe(400);
  });

  it('catch up when an editor opens one whose notice never came', async () => {
    const res = await uploadVideo(owner.agent, map.id, { countryCode: 'SE' });
    const id = data(res).photo.id;
    globalThis.__fakeMuxReady(res.streamUid, { duration: 61 });
    expect(data(await owner.agent.get(`/api/photos/${id}`)).photo).toMatchObject({ durationS: 61, videoUrl: expect.stringContaining('.m3u8') });
    expect((await viewer.agent.get(`/api/photos/${id}`)).status).toBe(200);
  });

  it('check the upload: finished, started here, by this person, not saved twice', async () => {
    // Mux hasn't taken the file yet: 409 with `waiting`, and the same ticket saves it once it has
    // (the browser asks again rather than sending the whole video twice; 1 Jan 2027)
    const unfinished = await uploadVideo(owner.agent, map.id, { skipUpload: true, countryCode: 'EE' });
    expect(unfinished.status).toBe(409);
    expect(unfinished.body).toMatchObject({ waiting: true, message: expect.stringMatching(/hasn’t finished/) });
    globalThis.__fakeMuxUploaded(unfinished.uploadId);
    const later = await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: unfinished.ticket, countryCode: 'EE' });
    expect(later.status).toBe(201);
    // A cap's 409 never says `waiting`
    expect((await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: unfinished.ticket })).body.waiting).toBeUndefined();
    const done = await uploadVideo(owner.agent, map.id, { countryCode: 'DK' });
    expect((await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: done.ticket })).status).toBe(409);
    expect((await viewer.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: done.ticket })).status).toBe(400);
    expect((await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: `${done.ticket}x` })).status).toBe(400);
  });

  it('wait a moment for Mux to make the video when the save comes straight after the upload', async () => {
    const start = await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send({ bytes: 1000, durationS: 20, contentType: 'video/mp4', countryCode: 'LT' });
    const uploadId = data(start).uploadUrl.split('/').pop();
    setTimeout(() => globalThis.__fakeMuxUploaded(uploadId), 1000);
    const saved = await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: data(start).ticket, countryCode: 'LT' });
    expect(saved.status).toBe(201);
    expect(uploads().get(uploadId)).toMatchObject({ status: 'asset_created' });
  });

  it('refuse an upload Mux couldn’t use, and one Mux measures as too long (deleting it)', async () => {
    const start = async () => {
      const res = await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send({ bytes: 1000, durationS: 60, contentType: 'video/mp4' });
      return { ticket: data(res).ticket, uploadId: data(res).uploadUrl.split('/').pop() };
    };
    const timedOut = await start();
    uploads().get(timedOut.uploadId).status = 'timed_out';
    const refused = await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: timedOut.ticket });
    expect(refused.status).toBe(400);
    expect(refused.body.message).toMatch(/couldn’t be read/);

    const long = await start();
    const assetId = globalThis.__fakeMuxUploaded(long.uploadId);
    globalThis.__fakeMuxReady(assetId, { duration: 240 });
    const tooLong = await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: long.ticket });
    expect(tooLong.status).toBe(400);
    expect(tooLong.body.message).toMatch(/3 minutes/);
    expect(assets().has(assetId)).toBe(false);
  });

  it('fail when Mux measures one already saved as too long, and delete it in Mux', async () => {
    const res = await uploadVideo(owner.agent, map.id, { countryCode: 'EE', durationS: 170 });
    globalThis.__fakeMuxReady(res.streamUid, { duration: 400 });
    expect((await notice({ type: 'video.asset.ready', data: assets().get(res.streamUid) })).body).toMatchObject({ updated: 1 });
    expect(await prisma.photo.findUnique({ where: { id: data(res).photo.id } })).toMatchObject({ videoState: 'FAILED' });
    expect(assets().has(res.streamUid)).toBe(false);
  });

  it('refuse a wrong length, type or size before anything uploads', async () => {
    expect((await uploadVideo(owner.agent, map.id, { durationS: 181 })).status).toBe(400);
    expect((await uploadVideo(owner.agent, map.id, { contentType: 'video/webm' })).status).toBe(400);
    expect((await uploadVideo(owner.agent, map.id, { bytes: 600 * 1024 * 1024 })).status).toBe(413);
  });

  // 2 Jan 2027, the browser test run's finding 50: Mux's refusal reached the upload box as
  // "Mux POST /video/v1/uploads failed (400)"
  it('say plainly when Mux fails, keeping Mux’s own words for the log alone', async () => {
    const PLAIN = 'That video couldn’t be uploaded. Please try again later.';
    const body = { bytes: 1000, durationS: 20, contentType: 'video/mp4' };
    const started = data(await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send(body));
    const before = await prisma.photo.count({ where: { mapId: map.id } });
    globalThis.__fakeMux.refusing = 400;
    try {
      const start = await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send(body);
      expect(start.status).toBe(502);
      expect(start.body).toEqual({ status: 'error', message: PLAIN });
      // Saving one whose upload Mux can't be asked about
      const save = await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: started.ticket });
      expect(save.status).toBe(502);
      expect(save.body).toEqual({ status: 'error', message: PLAIN });
      expect(JSON.stringify([start.body, save.body])).not.toMatch(/Mux|video\/v1|400/);
    } finally {
      globalThis.__fakeMux.refusing = null;
    }
    expect(await prisma.photo.count({ where: { mapId: map.id } })).toBe(before);
    // The log has what Mux said, against the person, as an error
    const where = { actorId: owner.user.id, domain: 'photos', action: 'service-error' };
    await vi.waitFor(async () => {
      if ((await prisma.appEvent.count({ where })) < 2) throw new Error('not logged yet');
    }, { timeout: 10_000, interval: 50 });
    const logged = await prisma.appEvent.findMany({ where, select: { level: true, statusCode: true, message: true } });
    expect(logged).toEqual(
      expect.arrayContaining([
        { level: 'ERROR', statusCode: 502, message: 'Start video upload failed: Mux POST /video/v1/uploads failed (400)' },
        { level: 'ERROR', statusCode: 502, message: expect.stringMatching(/^Save video failed: Mux GET \/video\/v1\/uploads\/\S+ failed \(400\)$/) },
      ])
    );
    // Once Mux answers again, the same ticket saves it
    globalThis.__fakeMuxUploaded(started.uploadUrl.split('/').pop());
    expect((await owner.agent.post(`/api/maps/${map.id}/videos`).send({ ticket: started.ticket })).status).toBe(201);
  });

  it('have their own cap per country, counted in the storage too', async () => {
    const existing = await prisma.photo.count({ where: { mapId: map.id, countryCode: 'IS', kind: 'VIDEO' } });
    await prisma.photo.createMany({
      data: [...Array(20 - existing)].map((_, i) => ({
        mapId: map.id, uploaderId: owner.user.id, countryCode: 'IS', kind: 'VIDEO', durationS: 10, width: 1920, height: 1080,
        streamUid: `filler-${map.id}-${i}`, streamPlaybackId: `pb-filler-${i}`, videoState: 'READY', videoBytes: 1000,
      })),
    });
    const full = await uploadVideo(owner.agent, map.id, { countryCode: 'IS' });
    expect(full.status).toBe(409);
    expect(full.body.message).toBe('20 of 20 videos of Iceland on this map.');
  });

  it('are deleted from Mux with their row, and orphans by the daily clean-up', async () => {
    const res = await uploadVideo(owner.agent, map.id, { countryCode: 'FI', ready: true });
    const id = data(res).photo.id;
    expect((await owner.agent.delete(`/api/photos/${id}`)).status).toBe(200);
    expect(assets().has(res.streamUid)).toBe(false);

    // An upload never saved, seven hours old: the clean-up deletes its video; a new one,
    // and a saved one as old, it leaves
    const { deleteOrphanStreamVideos } = await import('../../src/services/stream/videos.js');
    const sevenHoursAgo = String(Math.floor((Date.now() - 7 * 60 * 60 * 1000) / 1000));
    const unsaved = async () => {
      const start = await owner.agent.post(`/api/maps/${map.id}/videos/upload`).send({ bytes: 1000, durationS: 5, contentType: 'video/mp4' });
      return globalThis.__fakeMuxUploaded(data(start).uploadUrl.split('/').pop());
    };
    const oldId = await unsaved();
    assets().get(oldId).created_at = sevenHoursAgo;
    const freshId = await unsaved();
    const kept = await uploadVideo(owner.agent, map.id, { countryCode: 'LV', ready: true });
    assets().get(kept.streamUid).created_at = sevenHoursAgo;
    const result = await deleteOrphanStreamVideos();
    expect(result.deleted).toBeGreaterThanOrEqual(1);
    expect(assets().has(oldId)).toBe(false);
    expect(assets().has(freshId)).toBe(true);
    expect(assets().has(kept.streamUid)).toBe(true);
  });

  it('are held to their shape by the database', async () => {
    const row = { mapId: map.id, uploaderId: owner.user.id, width: 10, height: 10 };
    await expect(prisma.photo.create({ data: { ...row, kind: 'VIDEO', durationS: 5 } })).rejects.toThrow();
    await expect(prisma.photo.create({ data: { ...row, kind: 'PHOTO', streamUid: 'x', streamPlaybackId: 'p', videoState: 'READY', videoBytes: 1 } })).rejects.toThrow();
    // A video needs its playback id
    await expect(prisma.photo.create({ data: { ...row, kind: 'VIDEO', durationS: 5, streamUid: 'y', videoState: 'READY', videoBytes: 1 } })).rejects.toThrow();
  });
});

// A map or an account deleted for good takes its videos out of Mux at once (1 Jan 2027: they used
// to wait for the daily clean-up, which never got past the first few thousand videos)
describe('videos deleted with their map or account', () => {
  const assetsNow = () => globalThis.__fakeMux.assets;

  it('go from Mux when their map is deleted for good', async () => {
    const person = await signUp('VideoMapGone');
    await givePlan(person.user.id, { plan: 'PREMIUM' });
    const map = await defaultMapOf(person.agent);
    const video = await uploadVideo(person.agent, map.id, { countryCode: 'NO', ready: true });
    expect(video.status).toBe(201);
    expect(assetsNow().has(video.streamUid)).toBe(true);
    // The bin's purge deletes each expired map with deleteMapWithFiles (mapBin.test.js runs the
    // purge; a main map never goes in the bin, so this one is deleted by it directly)
    const { deleteMapWithFiles } = await import('../../src/services/travel/maps.js');
    await deleteMapWithFiles(map.id);
    expect(await prisma.travelMap.findUnique({ where: { id: map.id } })).toBeNull();
    expect(assetsNow().has(video.streamUid)).toBe(false);
  });

  it('go from Mux with the account, but one left on someone else’s map stays', async () => {
    const leaver = await signUp('VideoLeaver');
    const host = await signUp('VideoHost');
    await givePlan(leaver.user.id, { plan: 'PREMIUM' });
    await givePlan(host.user.id, { plan: 'PREMIUM' });
    const own = await defaultMapOf(leaver.agent);
    const hosted = await defaultMapOf(host.agent);
    expect((await host.agent.post(`/api/maps/${hosted.id}/members`).send({ email: leaver.email, role: 'EDITOR' })).status).toBeLessThan(300);
    const mine = await uploadVideo(leaver.agent, own.id, { countryCode: 'SE', ready: true });
    const leftBehind = await uploadVideo(leaver.agent, hosted.id, { countryCode: 'SE', ready: true });
    expect([mine.status, leftBehind.status]).toEqual([201, 201]);

    expect((await leaver.agent.post('/api/auth/delete-user').send({ password: PASSWORD })).status).toBe(200);
    // Their own map had nobody to pass to, so it went, and its video with it
    expect(assetsNow().has(mine.streamUid)).toBe(false);
    // The one on the host's map is the host's now (the leaver kept the default: leave photos)
    expect(assetsNow().has(leftBehind.streamUid)).toBe(true);
    expect(await prisma.photo.findUnique({ where: { id: data(leftBehind).photo.id }, select: { uploaderId: true } })).toEqual({ uploaderId: host.user.id });
  });
});
