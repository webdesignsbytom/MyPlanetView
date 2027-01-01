// Videos in Mux (docs/API.md "Videos"): playback links for a video row, keeping a row's
// state in step with Mux, deleting (one, or a map's or an account's), and the daily clean-up of
// Mux videos no row points at.
import { streamConfig, streamEnabled } from './streamConfig.js';
import { deleteAsset, getAsset, listAssets } from './streamApi.js';
import { signStreamToken, streamUrls, videoStateFrom, videoTooLong } from '../../utils/streamTokens.js';
import { findStreamUidsIn, updateVideoByStreamUid } from '../../domain/photos.js';
import { findCronCursor, saveCronCursor } from '../../domain/cronCursors.js';
import { settleWithLimit } from '../../utils/media/batches.js';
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
 * Delete many videos in Mux once their rows have gone (a map deleted for good, an account, its
 * uploads), eight at a time. Never throws: a failure is left for the daily clean-up.
 * -> how many were deleted
 */
export async function deleteStreamVideosQuietly(assetIds) {
  const ids = [...new Set((assetIds || []).filter((id) => typeof id === 'string' && id))];
  if (!ids.length || !streamEnabled()) return 0;
  const settled = await settleWithLimit(ids, 8, deleteStreamVideoQuietly);
  return settled.filter((r) => r.ok && r.value).length;
}

// The daily clean-up's place in Mux's list (domain/cronCursors.js)
export const ORPHAN_SCAN_JOB = 'stream-orphans';

/**
 * The daily clean-up: Mux videos older than an upload link's life that no row points at (an
 * upload never saved, or a video whose delete failed) are deleted, up to 100 a page, within
 * `budgetMs`. Each run carries on where the last one stopped (1 Jan 2027: starting from the top
 * every day, it never reached past the first few thousand videos), and starts again from the top
 * once it reaches the end of the list; a place Mux no longer takes starts it from the top too.
 * -> `{ checked, deleted, count, complete }` (`count` the deleted, for the run's summary;
 * `complete` when it reached the end of the list), or null when Mux isn't set up
 */
export async function deleteOrphanStreamVideos({ now = new Date(), budgetMs = 20000 } = {}) {
  if (!streamEnabled()) return null;
  const started = Date.now();
  const outOfTime = () => Date.now() - started >= budgetMs;
  // Mux gives `created_at` in seconds, as a string
  const cutoffS = (now.getTime() - VIDEO_UPLOAD_HOURS * HOUR_MS) / 1000;
  const savedPlace = await findCronCursor(ORPHAN_SCAN_JOB);
  let cursor = savedPlace;
  let checked = 0;
  let deleted = 0;
  let complete = false;
  try {
    while (!outOfTime()) {
      let page;
      try {
        page = await listAssets({ cursor });
      } catch (err) {
        // A kept place Mux won't take any more: from the top instead (once)
        if (cursor === null || cursor !== savedPlace) throw err;
        cursor = null;
        continue;
      }
      const old = page.assets.filter((v) => v?.id && Number(v.created_at) < cutoffS);
      const known = old.length ? await findStreamUidsIn(old.map((v) => v.id)) : new Set();
      let finished = true;
      for (const video of old.filter((v) => !known.has(v.id))) {
        // Out of time part-way: this page is read again next time
        if (outOfTime()) {
          finished = false;
          break;
        }
        if (await deleteStreamVideoQuietly(video.id)) deleted += 1;
      }
      checked += old.length;
      if (!finished) break;
      cursor = page.nextCursor;
      if (!cursor) {
        complete = true;
        break;
      }
    }
  } finally {
    // Where the next run starts (the top again once the end was reached)
    await saveCronCursor(ORPHAN_SCAN_JOB, complete ? null : cursor).catch((err) =>
      console.error('[stream] clean-up place not saved:', err.message)
    );
  }
  return { checked, deleted, count: deleted, complete };
}
