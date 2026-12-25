// Videos in Mux (docs/API.md "Videos"): playback links for a video row, keeping a row's
// state in step with Mux, deleting, and the daily clean-up of Mux videos no row points at.
import { streamConfig, streamEnabled } from './streamConfig.js';
import { deleteAsset, getAsset, listAssets } from './streamApi.js';
import { signStreamToken, streamUrls, videoStateFrom, videoTooLong } from '../../utils/streamTokens.js';
import { findStreamUidsIn, updateVideoByStreamUid } from '../../domain/photos.js';
import { PHOTO_URL_TTL_SECONDS } from '../../utils/constants/mediaConstants.js';
import { HOUR_MS } from '../../utils/time.js';
import { clamp } from '../../utils/numbers.js';

// An upload link lasts this long; a Mux video with no row is only an orphan after it
export const VIDEO_UPLOAD_HOURS = 6;

// A token is the same for the same video, kind, size and hour, and signing is the slow
// part of a list of videos: tokens are kept for reuse (all dropped when there are too many)
const TOKEN_CACHE_MAX = 5000;
const tokens = new Map();

/**
 * A ready video's playback links, signed like the photo links: from the start of the hour
 * for PHOTO_URL_TTL_SECONDS (so a link stays the same for an hour and caches). Null when
 * Mux isn't set up or the row isn't a video.
 */
export function videoPlayback(photo, now = new Date()) {
  const playbackId = photo?.streamPlaybackId;
  if (!playbackId || !streamEnabled()) return null;
  const { signingKeyId, signingKeyPem } = streamConfig();
  const hourStart = new Date(now);
  hourStart.setUTCMinutes(0, 0, 0);
  const expiresAt = new Date(hourStart.getTime() + PHOTO_URL_TTL_SECONDS * 1000);
  const sign = (audience, claims = {}) => {
    const key = `${signingKeyId}|${playbackId}|${audience}|${JSON.stringify(claims)}|${expiresAt.getTime()}`;
    let token = tokens.get(key);
    if (!token) {
      if (tokens.size >= TOKEN_CACHE_MAX) tokens.clear();
      token = signStreamToken({ playbackId, keyId: signingKeyId, pemBase64: signingKeyPem, expiresAt, audience, claims });
      tokens.set(key, token);
    }
    return token;
  };
  return streamUrls({ playbackId, sign });
}

const durationFrom = (video) => (Number(video?.duration) > 0 ? clamp(Math.ceil(Number(video.duration)), 1, 600) : null);

/** What a Mux video's details change on its row (Mux says nothing of its size: the upload's stays). */
const rowUpdateFrom = (video) => ({
  videoState: videoStateFrom(video),
  ...(durationFrom(video) ? { durationS: durationFrom(video) } : {}),
});

/** A Mux video's details: its row follows, and one too long is deleted in Mux. -> the count updated */
async function applyVideo(video) {
  const result = await updateVideoByStreamUid(video.id, rowUpdateFrom(video));
  if (videoTooLong(video)) await deleteStreamVideoQuietly(video.id);
  return result;
}

// The notices that carry a video (the others carry an upload, a track or a rendition)
const VIDEO_NOTICES = new Set(['video.asset.created', 'video.asset.ready', 'video.asset.errored', 'video.asset.updated']);

/** A Mux notice (the webhook's body): its video's row follows. -> the count updated */
export const applyStreamNotice = (notice) =>
  VIDEO_NOTICES.has(notice?.type) && notice.data?.id ? applyVideo(notice.data) : { count: 0 };

/**
 * Ask Mux about a video still processing (when an editor opens it), in case its notice
 * hasn't come (or no webhook is set up). -> the row's new state, or its old one
 */
export async function refreshVideoState(photo) {
  if (!photo?.streamUid || photo.videoState !== 'PROCESSING' || !streamEnabled()) return photo?.videoState;
  try {
    const video = await getAsset(photo.streamUid);
    if (!video) return photo.videoState;
    await applyVideo(video);
    return videoStateFrom(video);
  } catch (err) {
    console.error('[stream] refresh failed:', err.message);
    return photo.videoState;
  }
}

/** Delete a video in Mux after its row has gone; a failure is left for the daily clean-up. */
export async function deleteStreamVideoQuietly(assetId) {
  if (!assetId || !streamEnabled()) return false;
  try {
    return await deleteAsset(assetId);
  } catch (err) {
    console.error('[stream] delete failed, left for the clean-up:', err.message);
    return false;
  }
}

/**
 * The daily clean-up: Mux videos older than an upload link's life that no row points at
 * (an upload never saved, or a video whose row was deleted with its map or account) are
 * deleted. Every page, up to 100 at a time, in whatever order Mux lists them (each video's
 * age is checked), within `budgetMs`.
 * -> `{ checked, deleted }`, or null when Mux isn't set up
 */
export async function deleteOrphanStreamVideos({ now = new Date(), budgetMs = 20000 } = {}) {
  if (!streamEnabled()) return null;
  const started = Date.now();
  const outOfTime = () => Date.now() - started >= budgetMs;
  // Mux gives `created_at` in seconds, as a string
  const cutoffS = (now.getTime() - VIDEO_UPLOAD_HOURS * HOUR_MS) / 1000;
  let cursor = null;
  let checked = 0;
  let deleted = 0;
  do {
    const page = await listAssets({ cursor });
    const old = page.assets.filter((v) => v?.id && Number(v.created_at) < cutoffS);
    checked += old.length;
    const known = old.length ? await findStreamUidsIn(old.map((v) => v.id)) : new Set();
    for (const video of old.filter((v) => !known.has(v.id))) {
      if (outOfTime()) return { checked, deleted };
      if (await deleteStreamVideoQuietly(video.id)) deleted += 1;
    }
    cursor = page.nextCursor;
  } while (cursor && !outOfTime());
  return { checked, deleted };
}
