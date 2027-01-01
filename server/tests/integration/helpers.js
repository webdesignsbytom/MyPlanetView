// Shared by the integration tests: signed-in agents, photo uploads, clean-up.
import request from 'supertest';
import { afterAll } from 'vitest';

// Every integration test imports this file, so the guard holds whichever config
// runs them: they create and delete real rows, so never against a real database.
const databaseName = (() => {
  try {
    return new URL(process.env.DATABASE_URL || '').pathname.replace(/^\//, '');
  } catch {
    return '';
  }
})();
if (!/_test$/.test(databaseName)) {
  throw new Error(
    `Integration tests only run against a database whose name ends in "_test" (got "${databaseName || 'nothing'}"). ` +
      'Use npm run test:integration with DATABASE_URL pointing at a migrated test database.'
  );
}

const { default: app } = await import('../../src/server.js');
const { prisma } = await import('../../src/prisma.js');

export { prisma };

// One server for all of a file's agents, listening from the start (26 Dec 2026). Given the app,
// supertest wraps it in one server per agent, and the request that starts it listening closes it
// when that request ends: requests at the same moment on one agent (sameMoment.test.js) then had
// a kept-alive connection cut under them (ECONNRESET in CI, 25 and 26 Dec). A server that is
// already listening is never closed by a request.
const server = app.listen(0);
server.unref();
afterAll(() => new Promise((resolve) => server.close(() => resolve())));

// A trusted origin (better-auth checks it on cookie requests; CORS allows it)
export const ORIGIN = 'http://localhost:5173';
// Meets the password rules (src/utils/passwordRules.js)
export const PASSWORD = 'Integration-Test-Password-1';

const RUN = `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;
let counter = 0;
const createdUserIds = new Set();

/** A unique test address that no real person has. */
export const testEmail = (label) =>
  `it-${RUN}-${++counter}-${String(label).replace(/[^a-z0-9]+/gi, '-')}@example.test`.toLowerCase();

/** An anonymous visitor. */
export const anon = () => request.agent(server).set('Origin', ORIGIN);

/** The payload of a `{ status, data }` reply. */
export const data = (res) => res.body?.data;

/**
 * Sign up a new user; returns their agent (cookies kept) and DB row. Verified by default,
 * as adding content needs a verified email; pass `{ verified: false }` for the other case.
 */
// Every test account signs up in pounds, as the site's tests were written in them (docs/API.md
// "Prices in your currency"); `currency: null` sends none, as a browser that guessed nothing
export async function signUp(label = 'user', { verified = true, currency = 'GBP' } = {}) {
  const email = testEmail(label);
  const agent = request.agent(server).set('Origin', ORIGIN);
  const res = await agent.post('/api/auth/sign-up/email').send({ agreedToTerms: true, email, password: PASSWORD, name: label, ...(currency ? { currency } : {}) });
  if (res.status !== 200) throw new Error(`Sign-up failed (${res.status}): ${JSON.stringify(res.body)}`);
  let user = await prisma.user.findUniqueOrThrow({ where: { email } });
  createdUserIds.add(user.id);
  if (verified) user = await prisma.user.update({ where: { id: user.id }, data: { emailVerified: true } });
  return { agent, user, email, name: label };
}

/** Remember a user made some other way (e.g. by accepting an invite), for clean-up. */
export const trackUser = (userId) => createdUserIds.add(userId);

/** The user's default map (made by the sign-up hook). */
export async function defaultMapOf(agent) {
  const res = await agent.get('/api/maps');
  if (res.status !== 200) throw new Error(`GET /api/maps failed (${res.status})`);
  return data(res).maps.find((m) => m.isDefault);
}

/**
 * Give a user a plan and extra maps as the Stripe webhook would leave them: a
 * Subscription row with a status that counts (no Stripe involved). Every test user
 * starts on Economy with one map slot.
 */
export async function givePlan(userId, { plan = 'FREE', extraMaps = 0, status = 'active', interval = 'MONTH' } = {}) {
  const fields = { plan, extraMaps, status, interval, stripeSubscriptionId: `sub_it_${userId}` };
  return prisma.subscription.upsert({
    where: { userId },
    create: { userId, stripeCustomerId: `cus_it_${userId}`, ...fields },
    update: fields,
  });
}

const fakeR2 = () => globalThis.__fakeR2;
export const sentEmails = () => globalThis.__sentEmails;

const FILES = {
  THUMB: { contentType: 'image/jpeg', bytes: 40_000, width: 400, height: 300 },
  DISPLAY: { contentType: 'image/jpeg', bytes: 400_000, width: 1600, height: 1200 },
  ORIGINAL: { contentType: 'image/jpeg', bytes: 4_000_000, width: 4000, height: 3000 },
  PRINT: { contentType: 'image/jpeg', bytes: 1_000_000, width: 2400, height: 1800 },
};
// A video's file (its ORIGINAL): 90 seconds of 1080p is about 90 MB
const VIDEO_FILE = { contentType: 'video/mp4', bytes: 90_000_000, width: 1920, height: 1080 };
export const VIDEO_SIZES = ['THUMB', 'DISPLAY', 'ORIGINAL'];

// The copies a photo keeps follow the map owner's plan: Economy (every test user, unless
// givePlan says otherwise) a print copy, Business and First Class the original
const ECONOMY_SIZES = ['THUMB', 'DISPLAY', 'PRINT'];
export const ORIGINAL_SIZES = ['THUMB', 'DISPLAY', 'ORIGINAL'];

/**
 * The whole upload as the browser does it: presign, "PUT" each file (into the
 * fake bucket), confirm. `put` can override what lands in the bucket per size;
 * `sizes` are the copies sent (an Economy map's by default; ORIGINAL_SIZES for a
 * paid owner's map); `takenAt` is the date read from the file (null: none). Returns
 * the confirm response, or the presign's if it failed.
 */
export async function uploadPhoto(
  agent,
  mapId,
  {
    tripId,
    latitude,
    longitude,
    countryCode,
    caption,
    put = {},
    sizes = ECONOMY_SIZES,
    countryHint,
    // When it was taken; null for a file with no date
    takenAt = '2026-06-01T12:00:00.000Z',
    // The day as the camera wrote it (utils/photoDay.js), for its country's first visit
    takenOn,
    // A First Class video: its length, and its file as the ORIGINAL (pass sizes: VIDEO_SIZES)
    kind,
    durationS,
    // An import's key for the photo (docs/API.md "Importing from Polarsteps")
    importedFrom,
    // The file's SHA-256, as the browser works it out (utils/contentHash.js; finding 33)
    contentHash,
  } = {}
) {
  const fileFor = (size) => (kind === 'VIDEO' && size === 'ORIGINAL' ? VIDEO_FILE : FILES[size]);
  const presign = await agent.post(`/api/maps/${mapId}/photos/presign`).send({
    tripId,
    countryCode: countryHint,
    kind,
    durationS,
    importedFrom,
    files: sizes.map((size) => ({ size, contentType: fileFor(size).contentType, bytes: fileFor(size).bytes })),
  });
  if (presign.status !== 200) return presign;
  const { photoId, uploads } = data(presign);

  for (const upload of uploads) {
    const override = put[upload.size];
    if (override === null) continue; // never uploaded
    fakeR2().set(upload.key, override ?? { bytes: fileFor(upload.size).bytes, contentType: fileFor(upload.size).contentType });
  }

  const res = await agent.post(`/api/maps/${mapId}/photos`).send({
    photoId,
    tripId,
    caption,
    latitude,
    longitude,
    countryCode,
    takenAt,
    takenOn,
    kind,
    durationS,
    importedFrom,
    contentHash,
    width: 4000,
    height: 3000,
    variants: uploads.map((u) => ({ size: u.size, key: u.key, width: fileFor(u.size).width, height: fileFor(u.size).height })),
  });
  res.uploadedKeys = uploads.map((u) => u.key);
  return res;
}

/**
 * A First Class video as the browser sends it (docs/API.md "Videos"): start the upload,
 * "send" the file to the fake Mux, save it with the ticket. `ready` has Mux finish
 * converting first. Returns the save's response (with `streamUid`, the Mux video's id, and
 * `uploadId`), or the start's if it failed.
 */
export async function uploadVideo(
  agent,
  mapId,
  { bytes = 90_000_000, durationS = 90, contentType = 'video/mp4', countryCode = 'IS', tripId, caption, takenAt, ready = false, skipUpload = false } = {}
) {
  const start = await agent.post(`/api/maps/${mapId}/videos/upload`).send({ bytes, durationS, contentType, countryCode, tripId });
  if (start.status !== 200) return start;
  const { ticket, uploadUrl } = data(start);
  const uploadId = uploadUrl.split('/').pop();
  const assetId = skipUpload ? null : globalThis.__fakeMuxUploaded(uploadId);
  if (ready) globalThis.__fakeMuxReady(assetId, { duration: durationS });
  const res = await agent.post(`/api/maps/${mapId}/videos`).send({ ticket, countryCode, caption, takenAt });
  res.streamUid = assetId;
  res.uploadId = uploadId;
  res.ticket = ticket;
  return res;
}

/** Is this key in the fake bucket? */
export const inBucket = (key) => fakeR2().has(key);

/**
 * A map in the bin past its days (utils/mapBin.js MAP_BIN_DAYS), and the daily clean-up's purge of
 * the bin run, as the cron runs it. -> the purge's `{ count }`
 */
export async function purgeBinnedMap(mapId) {
  const { MAP_BIN_DAYS } = await import('../../src/utils/mapBin.js');
  const { purgeExpiredMapBin } = await import('../../src/services/travel/mapBin.js');
  await prisma.travelMap.update({ where: { id: mapId }, data: { deletedAt: new Date(Date.now() - (MAP_BIN_DAYS + 1) * 24 * 60 * 60 * 1000) } });
  return purgeExpiredMapBin();
}

/**
 * Delete a map for good: DELETE puts it in the bin, then its days run out (purgeBinnedMap).
 * -> the DELETE's response
 */
export async function deleteMapForGood(agent, mapId) {
  const res = await agent.delete(`/api/maps/${mapId}`);
  if (res.status === 200) await purgeBinnedMap(mapId);
  return res;
}

/**
 * Delete every row the tests made, newest data first, then the users (their
 * maps, trips, members and invites cascade). Nothing else in the database is touched.
 */
export async function cleanUp() {
  // Also anyone this run signed up whose test failed before they were recorded
  const byRun = await prisma.user.findMany({ where: { email: { startsWith: `it-${RUN}-`.toLowerCase() } }, select: { id: true } });
  const ids = [...new Set([...createdUserIds, ...byRun.map((u) => u.id)])];
  if (!ids.length) return;
  const photoWhere = { OR: [{ uploaderId: { in: ids } }, { map: { ownerId: { in: ids } } }] };
  // Their files' rows too: a photo a deleted account left behind keeps its file, whose
  // MediaItem lost its owner (SET NULL)
  const photoMedia = await prisma.mediaItem.findMany({ where: { photoVariant: { photo: photoWhere } }, select: { id: true } });
  await prisma.photo.deleteMany({ where: photoWhere });
  await prisma.mediaItem.deleteMany({ where: { OR: [{ ownerId: { in: ids } }, { id: { in: photoMedia.map((m) => m.id) } }] } });
  await prisma.appEvent.deleteMany({ where: { OR: [{ actorId: { in: ids } }, { targetId: { in: ids } }] } });
  await prisma.user.deleteMany({ where: { id: { in: ids } } });
  createdUserIds.clear();
}
