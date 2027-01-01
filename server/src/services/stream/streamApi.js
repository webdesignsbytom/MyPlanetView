// Mux's video API (docs/API.md "Videos"): starting a direct upload, reading uploads and
// videos (Mux calls a video an asset), listing and deleting videos, the seed's upload of a
// file and the one-off signing key. The integration tests replace this module with an
// in-memory Mux (tests/integration/setup.js).
import { streamConfig } from './streamConfig.js';
import { cleanMuxReason, muxReasonFrom } from '../../utils/muxAlerts.js';

const API = 'https://api.mux.com';

// Mux's own status is `muxStatus`, never `status`: the controllers' handler() and the server's
// last error handler pass a 4xx `status` on to the browser with its message, and so Mux's refusal
// reached the upload box as "Mux POST /video/v1/uploads failed (400)" (2 Jan 2027, the browser test
// run's finding 50). Its message, naming Mux and its API path, is for the server's log only.
// `muxReason` is Mux's own reason, its error's type and words (utils/muxAlerts.js muxReasonFrom),
// kept for the log and the admins' warning: it was thrown away, so no one could tell Mux's account
// was full (2 Jan 2027, the browser test run's finding 49). No answer at all has no `muxStatus`.
class StreamApiError extends Error {
  constructor(message, muxStatus, muxReason = null) {
    super(message);
    this.name = 'StreamApiError';
    this.muxStatus = muxStatus;
    this.muxReason = muxReason;
  }
}

async function call(path, { method = 'GET', body } = {}) {
  const { tokenId, tokenSecret } = streamConfig();
  try {
    return await fetch(`${API}${path}`, {
      method,
      headers: {
        Authorization: `Basic ${Buffer.from(`${tokenId}:${tokenSecret}`).toString('base64')}`,
        ...(body ? { 'Content-Type': 'application/json' } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (err) {
    // Mux never answered (its network or ours): Mux's failure too, so the admins are warned (finding 49)
    const why = err?.cause?.code ? `${err.message} (${err.cause.code})` : err?.message;
    throw new StreamApiError(`Mux ${method} ${path.split('?')[0]} got no answer`, null, cleanMuxReason(why));
  }
}

/** Mux's whole answer, or null for a 404. */
async function json(path, options) {
  const res = await call(path, options);
  if (res.status === 404) return null;
  const answer = await res.json().catch(() => null);
  if (!res.ok) {
    throw new StreamApiError(`Mux ${options?.method ?? 'GET'} ${path.split('?')[0]} failed (${res.status})`, res.status, muxReasonFrom(answer));
  }
  return answer;
}

const dataOf = async (path, options) => (await json(path, options))?.data ?? null;

/**
 * A direct upload the browser sends the file to (in pieces, resumably), with no
 * credentials, from `corsOrigin` only, for `timeoutS`. The video it makes needs signed
 * links to play, is kept at 1080p at most, and carries `passthrough` (the photo id it will
 * have). -> `{ uploadId, uploadUrl }`
 */
export async function createDirectUpload({ passthrough, corsOrigin, timeoutS }) {
  const upload = await dataOf('/video/v1/uploads', {
    method: 'POST',
    body: {
      cors_origin: corsOrigin,
      timeout: timeoutS,
      new_asset_settings: {
        playback_policies: ['signed'],
        video_quality: 'basic',
        max_resolution_tier: '1080p',
        passthrough,
      },
    },
  });
  if (!upload?.id || !upload.url) throw new StreamApiError('Mux direct upload failed (no upload in the answer)', 502, 'its answer had no upload in it');
  const host = uploadHostOf(upload.url);
  if (!host || !UPLOAD_HOSTS.some((allowed) => allowed.test(host))) {
    const why = `it gave an upload host the site's CSP doesn't allow: ${host ?? 'none'}`;
    throw new StreamApiError(`Mux gave an upload host the site's CSP doesn't allow: ${host ?? 'none'}`, 502, why);
  }
  return { uploadId: upload.id, uploadUrl: upload.url };
}

// Where the browser may send a video: the hosts in the CSP's connect-src
// (client/public/.htaccess). Mux's upload links are Google Cloud Storage ones; a host outside
// these would be blocked in the browser with nothing to say why, so it's refused here instead,
// and the logged error names it. Add it to the CSP and here.
const UPLOAD_HOSTS = [/^storage\.googleapis\.com$/, /(^|\.)mux\.com$/];
const uploadHostOf = (url) => {
  try {
    const parsed = new URL(url);
    return parsed.protocol === 'https:' ? parsed.hostname : null;
  } catch {
    return null;
  }
};

/**
 * A direct upload: `{ id, status, asset_id }`, status `waiting`, `asset_created`,
 * `errored`, `cancelled` or `timed_out`; null when Mux has no such upload.
 */
export const getUpload = (uploadId) => dataOf(`/video/v1/uploads/${encodeURIComponent(uploadId)}`);

/**
 * A video: `{ id, status, duration, playback_ids, tracks, passthrough, created_at }`,
 * status `preparing`, `ready` or `errored`; null when Mux has no such video.
 */
export const getAsset = (assetId) => dataOf(`/video/v1/assets/${encodeURIComponent(assetId)}`);

/** Delete a video; one already gone counts as deleted. -> true */
export async function deleteAsset(assetId) {
  const res = await call(`/video/v1/assets/${encodeURIComponent(assetId)}`, { method: 'DELETE' });
  if (res.ok || res.status === 404) return true;
  throw new StreamApiError(`Mux DELETE failed (${res.status})`, res.status);
}

/**
 * A page of up to 100 videos (Mux's most a page; its default is 25), the next page by the
 * cursor Mux gives. -> `{ assets, nextCursor }` (null on the last page)
 */
export async function listAssets({ cursor } = {}) {
  const query = new URLSearchParams({ limit: '100', ...(cursor ? { cursor } : {}) });
  const page = await json(`/video/v1/assets?${query}`);
  return { assets: page?.data ?? [], nextCursor: page?.next_cursor || null };
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

/**
 * The seed's upload of a whole file from the server: a direct upload, the file PUT to it
 * in one go, then a wait (up to `waitMs`) for Mux to make the video. -> the video
 */
export async function uploadFile({ buffer, passthrough, contentType = 'video/mp4', waitMs = 60000, pollMs = 2000 }) {
  const { uploadId, uploadUrl } = await createDirectUpload({ passthrough, corsOrigin: '*', timeoutS: 3600 });
  const put = await fetch(uploadUrl, { method: 'PUT', headers: { 'Content-Type': contentType }, body: buffer });
  if (!put.ok) throw new StreamApiError(`Mux upload PUT failed (${put.status})`, put.status);
  const until = Date.now() + waitMs;
  while (Date.now() < until) {
    const upload = await getUpload(uploadId);
    if (upload?.asset_id) return getAsset(upload.asset_id);
    if (upload && upload.status !== 'waiting') throw new StreamApiError(`Mux upload ${upload.status}`, 502);
    await wait(pollMs);
  }
  throw new StreamApiError('Mux didn’t make the video in time', 504);
}

// Setup, run once by the user (createSigningKey.js)

/** A signing key for private playback links. -> `{ id, pem }` (pem is base64, as stored in the env) */
export async function createSigningKey() {
  const key = await dataOf('/system/v1/signing-keys', { method: 'POST' });
  if (!key?.id || !key.private_key) throw new StreamApiError('Mux gave no signing key', 502);
  return { id: key.id, pem: key.private_key };
}
