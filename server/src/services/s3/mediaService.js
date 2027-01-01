import crypto from 'node:crypto';
import {
  BucketNamespace,
  MAX_UPLOAD_BYTES,
  ORPHAN_AGE_HOURS,
  ORPHAN_PHOTO_AGE_MINUTES,
  PHOTO_CACHE_CONTROL,
  PHOTO_EXTENSIONS,
  PHOTO_SAVE_WINDOW_MINUTES,
  PHOTO_UPLOAD_URL_TTL_SECONDS,
  PHOTO_URL_TTL_SECONDS,
  UNCONFIRMED_UPLOAD_LIMIT,
  UNCONFIRMED_UPLOAD_WINDOW_HOURS,
} from '../../utils/constants/mediaConstants.js';
import { prisma } from '../../prisma.js';
import {
  countUnconfirmedUploads,
  deleteUnusedMediaItems,
  findOrphanUploads,
  mediaKindFromContentType,
} from '../../domain/mediaGeneric.js';
import { publicMediaUrlFrom } from '../../utils/media/publicMediaUrl.js';
import {
  UPLOAD_IMAGE_TYPES,
  extensionForType,
  checkDeclaredUpload,
  checkStoredUpload,
  canAttachContactImage,
} from '../../utils/media/uploadRules.js';
import { DELETE_BATCH_MAX, chunk, deleteResult, distinctKeys, settleWithLimit } from '../../utils/media/batches.js';
import { HOUR_MS, MINUTE_MS } from '../../utils/time.js';
import { clamp } from '../../utils/numbers.js';

// The AWS SDK and the two bucket clients (s3public.js, s3private.js) load on first use,
// not at start-up: most requests (sign-in, maps, trips without photos) never touch a
// bucket, and the SDK is the slowest import on a cold start.
let storagePromise = null;
const storage = () =>
  (storagePromise ??= Promise.all([
    import('@aws-sdk/client-s3'),
    import('./s3public.js'),
    import('./s3private.js'),
  ])
    .then(([sdk, pub, priv]) => ({ sdk, pub, priv }))
    .catch((err) => {
      storagePromise = null; // try again next time
      throw err;
    }));

// For cacheControlFor only. What each resource accepts is its exact `allowedTypes`.
const IMAGE_TYPES = /^(image)\/(png|jpe?g|webp|gif)$/i;
const VIDEO_TYPES = /^(video)\/(mp4|webm|quicktime|ogg|x-matroska)$/i;

// Resource registry (camelCase keys). `allowedTypes` are exact MIME types, each with
// an extension in uploadRules.js (never SVG or HTML); `maxBytes` caps the declared
// size, which the upload URL signs, and the real size checked on confirm.
export const MEDIA_CFG = {
  avatar: {
    prefix: `${BucketNamespace}/avatars/`,
    visibility: 'public',
    requiresAuth: true,
    allowedTypes: UPLOAD_IMAGE_TYPES,
    maxBytes: MAX_UPLOAD_BYTES.IMAGE,
  },
  contact: {
    prefix: `${BucketNamespace}/contact/`,
    // The private bucket (1 Jan 2027, the user's decision): a sent picture is often a
    // screenshot with personal details, and a public one gave anyone without an account free
    // hosting on the site's domain. Admins open it through a signed link (GET /get-url).
    visibility: 'private',
    // The public contact form: visitors upload without an account. Small images only,
    // and a form attaches one only while it's fresh and unused (isUsableContactImage).
    requiresAuth: false,
    allowedTypes: UPLOAD_IMAGE_TYPES,
    maxBytes: MAX_UPLOAD_BYTES.IMAGE,
    // Admins and developers only (signDownloadUrl)
    restrictedView: true,
  },
  // Travel photos: private bucket, only through the photo routes (which check
  // map and trip roles). The generic /media-services routes refuse these keys.
  photo: {
    prefix: `${BucketNamespace}/photos/`,
    visibility: 'private',
    requiresAuth: true,
    allowedTypes: [],
    maxBytes: 0,
    generic: false,
  },
  // A map design's sea picture (docs/API.md "Map designs"): private bucket, only through
  // the design routes (owner and co-owners upload; whoever can open the map sees it)
  mapDesign: {
    prefix: `${BucketNamespace}/designs/`,
    visibility: 'private',
    requiresAuth: true,
    allowedTypes: [],
    maxBytes: 0,
    generic: false,
  },
  // A feedback report's screenshot (docs/API.md "Feedback"): private bucket, only through the
  // feedback routes (the sender uploads; admins see it)
  feedback: {
    prefix: `${BucketNamespace}/feedback/`,
    visibility: 'private',
    requiresAuth: true,
    allowedTypes: [],
    maxBytes: 0,
    generic: false,
  },
  // A postcard's own photo (docs/API.md "Postcards"): private bucket, only through the postcard
  // routes (the sender uploads; anyone with the card's link sees it, signed)
  postcard: {
    prefix: `${BucketNamespace}/postcards/`,
    visibility: 'private',
    requiresAuth: true,
    allowedTypes: [],
    maxBytes: 0,
    generic: false,
  },
  // A traveller's passport photo uploaded for it alone (docs/API.md "Passport"; 11 Dec 2026):
  // private bucket, only through the passport routes (the map's editors upload; whoever can
  // open the passport sees it, signed)
  portrait: {
    prefix: `${BucketNamespace}/portraits/`,
    visibility: 'private',
    requiresAuth: true,
    allowedTypes: [],
    maxBytes: 0,
    generic: false,
  },
  // A print shop order's print file (docs/API.md "The print shop"): private bucket, only
  // through the shop's routes (the buyer uploads; Printful fetches it by a signed link)
  shopPrint: {
    prefix: `${BucketNamespace}/shop/`,
    visibility: 'private',
    requiresAuth: true,
    allowedTypes: [],
    maxBytes: 0,
    generic: false,
  },
};

/** An error the generic media handlers answer with as it is (4xx). */
const httpError = (status, message) => Object.assign(new Error(message), { status });

export const PHOTO_PREFIX = MEDIA_CFG.photo.prefix;

const ALLOWED_PREFIXES = Object.values(MEDIA_CFG).map((c) => c.prefix);
const GENERIC_PREFIXES = Object.values(MEDIA_CFG)
  .filter((c) => c.generic !== false)
  .map((c) => c.prefix);
const GENERIC_RESOURCES = Object.keys(MEDIA_CFG).filter((name) => MEDIA_CFG[name].generic !== false);

export const TOO_MANY_UNCONFIRMED_UPLOADS = 'Too many unfinished uploads. Please try again later.';

// Validators
export function assertAllowedKey(key) {
  if (!ALLOWED_PREFIXES.some((p) => key.startsWith(p))) {
    const err = new Error('Key prefix not allowed');
    err.status = 400;
    throw err;
  }
}

// The generic routes (presign, view, confirm, delete) only handle generic resources
function assertGenericKey(key) {
  if (!GENERIC_PREFIXES.some((p) => String(key).startsWith(p))) {
    const err = new Error('Key prefix not allowed');
    err.status = 400;
    throw err;
  }
}

/** A type this resource accepts (exact MIME match). */
export const isAllowedUploadType = (resource, contentType) =>
  Boolean(MEDIA_CFG[resource]?.allowedTypes.includes(contentType));

// Helpers
function randomBase32(n = 16) {
  return crypto
    .randomBytes(n)
    .toString('base64url')
    .replace(/_/g, '')
    .replace(/-/g, '');
}

// The word each generic upload's file is named by
const KEY_WORDS = { avatar: 'avatar', contact: 'picture' };

/**
 * `<prefix><yyyy>/<mm>/<word>-<random>.<ext>`. Nothing of the person's goes in it (1 Jan 2027):
 * an avatar's address is public, so it names no account and no file (the name stays on the
 * MediaItem row). The extension comes from the type (uploadRules.js).
 */
export function buildObjectKey({ resource, contentType }) {
  const cfg = MEDIA_CFG[resource];
  if (!cfg) throw httpError(400, 'Unknown media resource.');

  const ext = extensionForType(contentType);
  if (!ext) throw httpError(400, 'That file type can’t be uploaded here.');
  const today = new Date();
  const yyyy = today.getUTCFullYear();
  const mm = String(today.getUTCMonth() + 1).padStart(2, '0');
  return `${cfg.prefix}${yyyy}/${mm}/${KEY_WORDS[resource] ?? 'file'}-${randomBase32(12)}.${ext}`;
}

export function cacheControlFor(contentType, variant = 'immutable') {
  if (
    variant === 'immutable' &&
    (IMAGE_TYPES.test(contentType) || VIDEO_TYPES.test(contentType))
  ) {
    return 'public, max-age=31536000, immutable';
  }
  if (variant === 'short') return 'public, max-age=60';
  return undefined;
}

const isPrivateKey = (key) =>
  Object.values(MEDIA_CFG)
    .filter((c) => c.visibility === 'private')
    .some((c) => key.startsWith(c.prefix));

const resourceCfgForKey = (key) =>
  Object.values(MEDIA_CFG).find((c) => key.startsWith(c.prefix));

/**
 * Refuse (429) a presign that would leave the user with more than `limit` unconfirmed
 * uploads of these resources over the last `windowMs` (a day unless given). `adding` is how
 * many this presign makes.
 */
export async function assertUnconfirmedUploadsUnder({ userId, resources, limit, adding = 1, windowMs = UNCONFIRMED_UPLOAD_WINDOW_HOURS * HOUR_MS }) {
  if (!userId) return;
  const since = new Date(Date.now() - windowMs);
  const pending = await countUnconfirmedUploads({ ownerId: userId, resources, since });
  if (pending + adding > limit) throw httpError(429, TOO_MANY_UNCONFIRMED_UPLOADS);
}

// One MediaItem row per uploaded object
async function recordMediaItem({ key, resource, cfg, userId, contentType, filename }) {
  await prisma.mediaItem.upsert({
    where: { key },
    update: {
      resource,
      kind: mediaKindFromContentType(contentType),
      visibility: cfg.visibility === 'private' ? 'PRIVATE' : 'PUBLIC',
      contentType,
      ownerId: userId || undefined,
      originalFilename: filename || undefined,
    },
    create: {
      key,
      resource,
      kind: mediaKindFromContentType(contentType),
      visibility: cfg.visibility === 'private' ? 'PRIVATE' : 'PUBLIC',
      contentType,
      ownerId: userId || undefined,
      originalFilename: filename || undefined,
    },
  });
}

// ── Deleting stored files ─────────────────────────────────────────────────────

/** The client and bucket a key lives in. */
const bucketOf = ({ pub, priv }, key) =>
  isPrivateKey(key)
    ? { client: priv.default, bucket: priv.PRIVATE_BUCKET }
    : { client: pub.default, bucket: pub.PUBLIC_BUCKET };

// One key per request; also the fallback when a whole DeleteObjects request fails
const deleteOne = async (store, key) => {
  const { client, bucket } = bucketOf(store, key);
  await client.send(new store.sdk.DeleteObjectCommand({ Bucket: bucket, Key: key }));
};

let warnedBatchFallback = false;

/**
 * Up to 1,000 keys of one bucket in one DeleteObjects request. If the request itself
 * fails (not single keys), the keys are deleted one by one, eight at a time.
 * DeleteObjects needs a body checksum: SDK 3.729+ sends x-amz-checksum-crc32 even with
 * requestChecksumCalculation WHEN_REQUIRED (it's a required checksum), which R2 has
 * accepted since February 2025. -> `{ removed, failed }`
 */
async function deleteChunk(store, client, bucket, keys) {
  if (keys.length === 1) {
    try {
      await deleteOne(store, keys[0]);
      return { removed: keys, failed: [] };
    } catch (err) {
      console.error('[media] delete failed (left for clean-up):', keys[0], err?.message);
      return { removed: [], failed: keys };
    }
  }
  try {
    const reply = await client.send(
      new store.sdk.DeleteObjectsCommand({
        Bucket: bucket,
        Delete: { Objects: keys.map((Key) => ({ Key })), Quiet: true },
      })
    );
    const result = deleteResult(keys, reply);
    if (result.failed.length) {
      console.error(`[media] ${result.failed.length} file(s) not deleted (left for clean-up):`, reply.Errors?.[0]?.Code);
    }
    return result;
  } catch (err) {
    if (!warnedBatchFallback) {
      warnedBatchFallback = true;
      console.error('[media] DeleteObjects failed; deleting one file at a time instead:', err?.name, err?.message);
    }
    const settled = await settleWithLimit(keys, 8, (key) => deleteOne(store, key));
    return {
      removed: settled.filter((r) => r.ok).map((r) => r.item),
      failed: settled.filter((r) => !r.ok).map((r) => r.item),
    };
  }
}

/** Delete stored files (either bucket), in batches. Never throws: -> `{ removed, failed }` */
async function deleteFiles(keys) {
  const list = distinctKeys(keys);
  const removed = [];
  const failed = [];
  if (!list.length) return { removed, failed };
  let store;
  try {
    store = await storage();
  } catch (err) {
    console.error('[media] storage unavailable (files left for clean-up):', err?.message);
    return { removed, failed: list };
  }
  const groups = [list.filter(isPrivateKey), list.filter((k) => !isPrivateKey(k))];
  for (const group of groups) {
    if (!group.length) continue;
    const { client, bucket } = bucketOf(store, group[0]);
    for (const part of chunk(group, DELETE_BATCH_MAX)) {
      const result = await deleteChunk(store, client, bucket, part);
      removed.push(...result.removed);
      failed.push(...result.failed);
    }
  }
  return { removed, failed };
}

/**
 * Delete stored files, then the MediaItem rows of the ones that went (never a row a
 * photo or an avatar still uses). A file that couldn't be deleted keeps its row, so the
 * daily clean-up finds it and tries again. -> `{ deleted, failed }`
 */
async function deleteFilesAndRecords(keys) {
  const { removed, failed } = await deleteFiles(keys);
  let deleted = 0;
  for (const part of chunk(removed, DELETE_BATCH_MAX)) {
    try {
      deleted += (await deleteUnusedMediaItems(part)).count;
    } catch (err) {
      // The files are gone; the rows stay unused, and the clean-up removes them
      console.error('[media] deleting upload rows failed (left for clean-up):', err?.message);
    }
  }
  return { deleted, failed: failed.length };
}

// One file and its MediaItem row (no permission check). Throws if the file can't go.
async function deleteObjectAndRecord(key) {
  const store = await storage();
  await deleteOne(store, key);
  await prisma.mediaItem.delete({ where: { key } }).catch(() => {});
}

// Presign PUT for new object. The URL signs `contentType` and `bytes`, so the bucket
// takes only that type at exactly that size (signedUpload.js).
export async function mintUploadUrl({
  resource,
  userId,
  filename,
  contentType,
  bytes,
  cache = 'immutable',
}) {
  const cfg = MEDIA_CFG[resource];
  if (!cfg || cfg.generic === false) throw httpError(400, 'Unknown media resource.');

  if (cfg.requiresAuth && !userId) throw httpError(401, 'Sign in to upload this file.');

  const declared = checkDeclaredUpload({ contentType, bytes }, cfg);
  if (!declared.ok) throw httpError(declared.status, declared.message);

  // A signed-in user can't pile up uploads they never confirm (visitors' contact
  // uploads are rate limited per IP instead)
  await assertUnconfirmedUploadsUnder({ userId, resources: GENERIC_RESOURCES, limit: UNCONFIRMED_UPLOAD_LIMIT.generic });

  const key = buildObjectKey({ resource, contentType });
  await recordMediaItem({ key, resource, cfg, userId, contentType, filename });
  const { pub, priv } = await storage();

  if (cfg.visibility === 'private') {
    const url = await priv.signPrivatePutObject({
      bucket: priv.PRIVATE_BUCKET,
      key,
      contentType,
      contentLength: bytes,
      expiresIn: 600,
    });

    return { url, key, expiresIn: 600, contentType, bytes, visibility: cfg.visibility, maxBytes: cfg.maxBytes };
  }

  const cacheControl = cacheControlFor(contentType, cache);

  const { url, expiresIn } = await pub.s3PresignPut({
    bucket: pub.PUBLIC_BUCKET,
    key,
    contentType,
    contentLength: bytes,
    cacheControl,
    expiresIn: 600,
  });

  return {
    url,
    key,
    expiresIn,
    contentType,
    bytes,
    visibility: cfg.visibility,
    maxBytes: cfg.maxBytes,
    // Direct public URL (no signing needed)
    publicUrl: publicMediaUrlFrom(key),
  };
}

// Presign GET (short-lived view)
export async function signDownloadUrl({ key, ttl = 300, user }) {
  assertAllowedKey(key);
  assertGenericKey(key);

  const cfg = resourceCfgForKey(key);
  if (cfg?.restrictedView) {
    const role = String(user?.role || '').toUpperCase();
    if (role !== 'ADMIN' && role !== 'DEVELOPER') {
      const err = new Error('Not authorized to view this object.');
      err.status = 403;
      throw err;
    }
  }

  const expiresIn = clamp(ttl, 1, 7 * 24 * 60 * 60);
  const { pub, priv } = await storage();

  if (isPrivateKey(key)) {
    const url = await priv.signPrivateGetObject({
      bucket: priv.PRIVATE_BUCKET,
      key,
      expiresIn,
    });

    return { url, expiresIn };
  }

  const { url } = await pub.s3PresignGet({ bucket: pub.PUBLIC_BUCKET, key, expiresIn });

  return { url, expiresIn };
}

/** What the bucket holds for a key: `{ bytes, contentType }`, or null if it isn't there. */
async function headStoredObject(key) {
  const store = await storage();
  const { client, bucket } = bucketOf(store, key);
  try {
    const head = await client.send(new store.sdk.HeadObjectCommand({ Bucket: bucket, Key: key }));
    return { bytes: head.ContentLength ?? 0, contentType: head.ContentType || null };
  } catch (err) {
    if (err?.$metadata?.httpStatusCode === 404 || err?.name === 'NotFound') return null;
    throw err;
  }
}

// Confirm upload: HEAD the object and check its real type and size against what was
// presigned and the resource's rules. Only a confirmed upload (bytes set) can be used.
export async function confirmUpload({ key, user }) {
  assertAllowedKey(key);
  assertGenericKey(key);

  const item = await prisma.mediaItem.findUnique({ where: { key } });
  // Someone else's upload answers like a missing one. Anonymous (contact) uploads have
  // no owner: their random key is the only secret.
  if (!item || (item.ownerId && item.ownerId !== user?.id)) throw httpError(404, 'Unknown media key.');

  const cfg = MEDIA_CFG[item.resource];
  if (!cfg || cfg.generic === false || !key.startsWith(cfg.prefix)) throw httpError(400, 'Key prefix not allowed');

  const stored = await headStoredObject(key);
  const check = checkStoredUpload(stored, {
    contentType: item.contentType,
    allowedTypes: cfg.allowedTypes,
    maxBytes: cfg.maxBytes,
  });
  if (!check.ok) {
    // Delete what arrived. The MediaItem row stays unconfirmed (unusable) until the
    // daily clean-up, which also removes anything PUT again on the still-valid URL.
    if (!check.missing) await deleteOne(await storage(), key);
    throw httpError(400, check.message);
  }

  await prisma.mediaItem.update({ where: { key }, data: { bytes: stored.bytes } });
  return { key, bytes: stored.bytes };
}

// Hard delete
// `keepIfInUse` (the generic delete route): a 409 instead when the file is still used.
// Other callers delete a file once nothing points at it any more (an old avatar, a deleted
// form's image), or have just let it go (a deleted account's avatar).
export async function hardDeleteObject({ key, user, keepIfInUse = false }) {
  assertAllowedKey(key);
  assertGenericKey(key);

  const item = await prisma.mediaItem.findUnique({ where: { key } });

  const role = String(user?.role || '').toUpperCase();
  const isAdmin = role === 'ADMIN' || role === 'DEVELOPER';
  const isOwner = Boolean(item?.ownerId) && item.ownerId === user?.id;

  // Owner or admin/dev only
  if (!isOwner && !isAdmin) {
    const err = new Error('Not authorized to delete this object.');
    err.status = 403;
    throw err;
  }
  if (keepIfInUse && (await isMediaInUse(key))) throw httpError(409, 'This file is still in use, so it can’t be deleted.');

  await deleteObjectAndRecord(key);
}

// Whether a generic upload is still used: someone's avatar, or a contact form's image. The
// generic delete route refuses these (409): deleting the file left the avatar or the form
// pointing at nothing, as the avatar's row holds the MediaItem (onDelete: Restrict)
async function isMediaInUse(key) {
  const [avatar, form] = await Promise.all([
    prisma.avatarMediaItem.findFirst({ where: { media: { key } }, select: { userId: true } }),
    prisma.contactForm.findFirst({ where: { imageKey: key }, select: { id: true } }),
  ]);
  return Boolean(avatar || form);
}

// for controllers/utilities
export const keyHasPrefix = (key, resource) => {
  const cfg = MEDIA_CFG[resource];
  return typeof key === 'string' && cfg ? key.startsWith(cfg.prefix) : false;
};

// A contact form may attach this key: a confirmed contact image of an allowed type,
// uploaded within the last hour and not on another form (uploadRules.js)
export async function isUsableContactImage(key) {
  if (!keyHasPrefix(key, 'contact')) return false;
  const [item, usedBy] = await Promise.all([
    prisma.mediaItem.findUnique({
      where: { key },
      select: { resource: true, bytes: true, contentType: true, createdAt: true },
    }),
    prisma.contactForm.findFirst({ where: { imageKey: key }, select: { id: true } }),
  ]);
  return canAttachContactImage({
    item,
    alreadyUsed: Boolean(usedBy),
    allowedTypes: MEDIA_CFG.contact.allowedTypes,
  });
}

const ORPHAN_BATCH = 500;

/**
 * Delete uploads nothing uses: photo files after `photoOlderThanMinutes` (a photo
 * can't be saved after PHOTO_SAVE_WINDOW_MINUTES), everything else after
 * `olderThanHours`. Never a file a PhotoVariant or an avatar uses, nor a contact image
 * a form shows (left out by the query, so they can't hold up the batches).
 *
 * Works through them oldest first, `batchSize` at a time (one query, one DeleteObjects
 * per bucket and one row delete per batch), until none are left or `deadline` (a
 * Date.now() value) passes. -> `{ checked, deleted, failed, batches, complete }`
 */
export async function deleteOrphanUploads({
  olderThanHours = ORPHAN_AGE_HOURS,
  photoOlderThanMinutes = ORPHAN_PHOTO_AGE_MINUTES,
  batchSize = ORPHAN_BATCH,
  deadline = Infinity,
} = {}) {
  if (!Number.isFinite(olderThanHours) || olderThanHours <= 0 || !Number.isFinite(photoOlderThanMinutes) || photoOlderThanMinutes <= 0) {
    throw new RangeError('deleteOrphanUploads: the ages must be positive numbers');
  }
  const now = Date.now();
  const cutoff = new Date(now - olderThanHours * HOUR_MS);
  const photoCutoff = new Date(now - photoOlderThanMinutes * MINUTE_MS);

  const totals = { checked: 0, deleted: 0, failed: 0, batches: 0, complete: false };
  let after = null;
  while (Date.now() < deadline) {
    const rows = await findOrphanUploads({ cutoff, photoCutoff, after, take: batchSize });
    if (rows.length) {
      const result = await deleteFilesAndRecords(rows.map((row) => row.key));
      totals.batches++;
      totals.checked += rows.length;
      totals.deleted += result.deleted;
      totals.failed += result.failed;
      // Rows that failed stay behind `after`, so the next batch moves on
      after = rows[rows.length - 1];
    }
    if (rows.length < batchSize) {
      totals.complete = true;
      break;
    }
  }
  return totals;
}

// ── Travel photos (private bucket; access is checked by the photo routes) ────

/** `<namespace>/photos/<mapId>/<photoId>/<size>-<random>.<ext>` */
export function buildPhotoKey({ mapId, photoId, size, contentType }) {
  const ext = PHOTO_EXTENSIONS[contentType] || 'bin';
  return `${PHOTO_PREFIX}${mapId}/${photoId}/${String(size).toLowerCase()}-${randomBase32(8)}.${ext}`;
}

/** The folder every file of one photo sits in (used to check confirmed keys). */
export const photoKeyFolder = ({ mapId, photoId }) => `${PHOTO_PREFIX}${mapId}/${photoId}/`;

// ── A map design's sea picture (docs/API.md "Map designs") ──────────────────

export const MAP_DESIGN_PREFIX = MEDIA_CFG.mapDesign.prefix;

/** `<namespace>/designs/<mapId>/<random>.<ext>`: a new name for every picture (browsers cache them). */
export const buildDesignPictureKey = ({ mapId, contentType }) =>
  `${MAP_DESIGN_PREFIX}${mapId}/sea-${randomBase32(12)}.${PHOTO_EXTENSIONS[contentType] || 'bin'}`;

/** The folder a map's design pictures sit in (used to check a saved key). */
export const designPictureFolder = (mapId) => `${MAP_DESIGN_PREFIX}${mapId}/`;

/**
 * Presign a design picture's upload, after refusing (429) one that would leave the user
 * more than `limit` unsaved ones. -> `{ url, expiresIn }`
 */
export async function presignDesignPicture({ key, contentType, bytes, userId, limit }) {
  await assertUnconfirmedUploadsUnder({ userId, resources: ['mapDesign'], limit });
  return presignPrivateUpload({ key, resource: 'mapDesign', contentType, bytes, userId });
}

// ── A feedback report's screenshot (docs/API.md "Feedback") ─────────────────

export const FEEDBACK_PREFIX = MEDIA_CFG.feedback.prefix;

/** `<namespace>/feedback/<userId>/shot-<random>.<ext>`: a new name for every screenshot. */
export const buildFeedbackScreenshotKey = ({ userId, contentType }) =>
  `${FEEDBACK_PREFIX}${userId}/shot-${randomBase32(12)}.${PHOTO_EXTENSIONS[contentType] || 'bin'}`;

/** The folder a person's screenshots sit in (used to check a sent key). */
export const feedbackScreenshotFolder = (userId) => `${FEEDBACK_PREFIX}${userId}/`;

/**
 * Presign a screenshot's upload, after refusing (429) one that would leave the user more than
 * `limit` unsent ones. -> `{ url, expiresIn }`
 */
export async function presignFeedbackScreenshot({ key, contentType, bytes, userId, limit }) {
  await assertUnconfirmedUploadsUnder({ userId, resources: ['feedback'], limit });
  return presignPrivateUpload({ key, resource: 'feedback', contentType, bytes, userId });
}

// ── A postcard's own photo (docs/API.md "Postcards") ─────────────────────────

export const POSTCARD_PREFIX = MEDIA_CFG.postcard.prefix;

/** `<namespace>/postcards/<userId>/card-<random>.<ext>`: a new name for every picture. */
export const buildPostcardPictureKey = ({ userId, contentType }) =>
  `${POSTCARD_PREFIX}${userId}/card-${randomBase32(12)}.${PHOTO_EXTENSIONS[contentType] || 'bin'}`;

/** The folder a person's postcard pictures sit in (used to check a sent key). */
export const postcardPictureFolder = (userId) => `${POSTCARD_PREFIX}${userId}/`;

/**
 * Presign a postcard picture's upload, after refusing (429) one that would leave the user more
 * than `limit` unsent ones. -> `{ url, expiresIn }`
 */
export async function presignPostcardPicture({ key, contentType, bytes, userId, limit }) {
  await assertUnconfirmedUploadsUnder({ userId, resources: ['postcard'], limit });
  return presignPrivateUpload({ key, resource: 'postcard', contentType, bytes, userId });
}

// ── A traveller's uploaded passport photo (docs/API.md "Passport") ──────────

export const PORTRAIT_PREFIX = MEDIA_CFG.portrait.prefix;

/** `<namespace>/portraits/<mapId>/face-<random>.<ext>`: a new name for every picture (browsers cache them). */
export const buildPortraitPictureKey = ({ mapId, contentType }) =>
  `${PORTRAIT_PREFIX}${mapId}/face-${randomBase32(12)}.${PHOTO_EXTENSIONS[contentType] || 'bin'}`;

/** The folder a map's uploaded passport photos sit in (used to check a saved key). */
export const portraitPictureFolder = (mapId) => `${PORTRAIT_PREFIX}${mapId}/`;

/**
 * Presign an uploaded passport photo, after refusing (429) one that would leave the user more
 * than `limit` unsaved ones. -> `{ url, expiresIn }`
 */
export async function presignPortraitPicture({ key, contentType, bytes, userId, limit }) {
  await assertUnconfirmedUploadsUnder({ userId, resources: ['portrait'], limit });
  return presignPrivateUpload({ key, resource: 'portrait', contentType, bytes, userId });
}

// ── A print shop order's print file (docs/API.md "The print shop") ──────────

export const SHOP_PRINT_PREFIX = MEDIA_CFG.shopPrint.prefix;

/** `<namespace>/shop/<userId>/print-<random>.<ext>`: a new name for every print file. */
export const buildShopPrintKey = ({ userId, contentType }) =>
  `${SHOP_PRINT_PREFIX}${userId}/print-${randomBase32(12)}.${PHOTO_EXTENSIONS[contentType] || 'bin'}`;

/** The folder a person's print files sit in (used to check a sent key). */
export const shopPrintFolder = (userId) => `${SHOP_PRINT_PREFIX}${userId}/`;

/**
 * Presign a print file's upload, after refusing (429) one that would leave the buyer more than
 * `limit` not ordered. -> `{ url, expiresIn }`
 */
export async function presignShopPrintFile({ key, contentType, bytes, userId, limit }) {
  await assertUnconfirmedUploadsUnder({ userId, resources: ['shopPrint'], limit });
  return presignPrivateUpload({ key, resource: 'shopPrint', contentType, bytes, userId });
}

/** The print file's link for Printful: signed now, valid for a week (S3's longest). */
export const signShopPrintUrl = (key) => signPhotoExportUrl(key, { days: 7 });

/**
 * Refuse (429) a photo presign that would leave the user more than the cap of unconfirmed photo
 * files. Only those presigned within PHOTO_SAVE_WINDOW_MINUTES count (1 Jan 2027): an older one
 * can never be saved, so it only waits for the daily clean-up, and a day of failed sends on bad
 * Wi-Fi blocked every upload until then.
 */
export const assertPhotoUploadsUnderCap = (userId, adding) =>
  assertUnconfirmedUploadsUnder({
    userId,
    resources: ['photo'],
    limit: UNCONFIRMED_UPLOAD_LIMIT.photo,
    adding,
    windowMs: PHOTO_SAVE_WINDOW_MINUTES * MINUTE_MS,
  });

/**
 * Record the file (bytes stay null until confirmed) and presign its upload. The URL
 * signs `contentType` and `bytes` (the caller checks them against PHOTO_MAX_BYTES).
 */
export const presignPhotoUpload = ({ key, contentType, bytes, userId }) =>
  presignPrivateUpload({ key, resource: 'photo', contentType, bytes, userId });

// A private resource's upload: the file recorded (bytes null until saved), then presigned
async function presignPrivateUpload({ key, resource, contentType, bytes, userId }) {
  await recordMediaItem({ key, resource, cfg: MEDIA_CFG[resource], userId, contentType });
  const { priv } = await storage();
  const url = await priv.signPrivatePutObject({
    bucket: priv.PRIVATE_BUCKET,
    key,
    contentType,
    contentLength: bytes,
    expiresIn: PHOTO_UPLOAD_URL_TTL_SECONDS,
  });
  return { url, expiresIn: PHOTO_UPLOAD_URL_TTL_SECONDS };
}

/**
 * Put a file straight into the private bucket from the server, with no presigned URL.
 * Only the seed uses it (prisma/seed/photos.js, the demo photos, at the keys an upload
 * gets); people's photos always go from the browser through presignPhotoUpload. Throws
 * if the bucket refuses it.
 */
export async function putPrivateObject({ key, body, contentType }) {
  if (!isPrivateKey(key)) throw httpError(400, 'Key prefix not allowed');
  const { sdk, priv } = await storage();
  await priv.default.send(
    new sdk.PutObjectCommand({
      Bucket: priv.PRIVATE_BUCKET,
      Key: key,
      Body: body,
      ContentType: contentType,
      ContentLength: body.length,
    }),
  );
}

/**
 * Copy a photo file to a new key in the private bucket, for a travel copy (docs/API.md
 * "Travel copies"): the new file is recorded first as a MediaItem of `userId`'s (so a copy
 * that's never saved as a photo is removed by the daily cron, as an unsaved upload is),
 * then R2 copies it itself, nothing passing through the server. -> the MediaItem's id.
 * Throws if the bucket refuses it.
 */
export async function copyPrivatePhotoFile({ fromKey, toKey, contentType, userId }) {
  if (!isPrivateKey(fromKey) || !isPrivateKey(toKey)) throw httpError(400, 'Key prefix not allowed');
  await recordMediaItem({ key: toKey, resource: 'photo', cfg: MEDIA_CFG.photo, userId, contentType });
  const { sdk, priv } = await storage();
  await priv.default.send(
    new sdk.CopyObjectCommand({
      Bucket: priv.PRIVATE_BUCKET,
      Key: toKey,
      // The source as "bucket/key", the key URL-encoded (its slashes kept)
      CopySource: `${priv.PRIVATE_BUCKET}/${encodeURIComponent(fromKey).replace(/%2F/g, '/')}`,
    }),
  );
  const item = await prisma.mediaItem.findUnique({ where: { key: toKey }, select: { id: true } });
  return item.id;
}

/** What R2 actually holds for a photo key: `{ bytes, contentType }`, or null if it isn't there. */
export const headPrivateObject = (key) => {
  if (!isPrivateKey(key)) throw httpError(400, 'Key prefix not allowed');
  return headStoredObject(key);
};

/**
 * A signed GET for a photo file. Signed at the start of the current hour and
 * valid for two, so the URL stays the same for at least an hour, and its answer
 * tells the browser to keep the file for two (PHOTO_CACHE_CONTROL).
 */
export async function signPhotoUrl(key, { downloadAs } = {}) {
  const hourStart = new Date();
  hourStart.setUTCMinutes(0, 0, 0);
  const { priv } = await storage();
  return priv.signPrivateGetObject({
    bucket: priv.PRIVATE_BUCKET,
    key,
    expiresIn: PHOTO_URL_TTL_SECONDS,
    signingDate: hourStart,
    cacheControl: PHOTO_CACHE_CONTROL,
    // Only letters, digits, dots and dashes reach the header (callers build the name)
    downloadAs: downloadAs ? String(downloadAs).replace(/[^A-Za-z0-9._-]/g, '') || undefined : undefined,
  });
}

/**
 * A signed GET for a photo file in a data export ("Download my data"): signed now and
 * valid for `days` (S3's longest is 7), so the export's links last a while. Saves as
 * `downloadAs`.
 */
export async function signPhotoExportUrl(key, { downloadAs, days }) {
  const { priv } = await storage();
  return priv.signPrivateGetObject({
    bucket: priv.PRIVATE_BUCKET,
    key,
    expiresIn: Math.min(days, 7) * 24 * 60 * 60,
    downloadAs: downloadAs ? String(downloadAs).replace(/[^A-Za-z0-9._-]/g, '') || undefined : undefined,
  });
}

/** Delete one stored file and its MediaItem row (no permission check). */
export const deleteStoredObject = (key) => deleteObjectAndRecord(key);

/**
 * Delete many stored files and their MediaItem rows: one DeleteObjects request per
 * 1,000 files of a bucket, then the rows. Call it after the rows that point at the files
 * (PhotoVariant) are gone: a failure then leaves only unused files and rows, which the
 * daily clean-up removes. Never throws. -> how many were deleted
 */
export async function deleteStoredObjects(keys) {
  const { deleted } = await deleteFilesAndRecords(keys);
  return deleted;
}

/**
 * Delete stored files only, leaving their rows to the caller. Only the seed uses it: it
 * deletes the files of every MediaItem before wiping the tables (prisma/seed/utils.js),
 * as deleting a map or an account deletes its files. Never throws.
 * -> `{ removed, failed }` (counts)
 */
export async function deleteStoredFilesOnly(keys) {
  const { removed, failed } = await deleteFiles(keys);
  return { removed: removed.length, failed: failed.length };
}
