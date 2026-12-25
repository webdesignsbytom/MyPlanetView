// Mock mode only. A stand-in for Mux (docs/API.md "Videos"), kept in the browser for the
// session, like the mock bucket's files:
// - the resumable upload a video is sent to, as Mux's (Google Cloud Storage's) answers it:
//   each PUT of a piece names its bytes in Content-Range, and is answered 308 with the
//   Range arrived so far until the last one's 200 (mockXhr.js routes the requests here);
// - a few seconds of "converting" once it's saved (views.js videoStateOf), then
// - its playback link and thumbnails. A browser's own recording (a fragmented MP4, as the
//   e2e tests make) is served as an HLS playlist, as Mux serves every video, so hls.js
//   really plays it; any other file is served as it is.
// Stricter than Mux, like the mock bucket: a file still holding a location is refused.
import { videoStillHasLocation } from './uploads';
import { makeMockThumbnails } from './videoThumbnail';

export const MOCK_STREAM_ORIGIN = 'https://mock-stream.myplanetview.local';
// How long the mock takes to "convert" a saved video
export const MOCK_CONVERT_MS = 4000;

// uid -> { bytes, parts, received, blob }
const uploads = new Map();
// uid -> { videoUrl, thumb, display } once saved
const playback = new Map();

const uidOf = (url) => new URL(url).pathname.split('/').pop();

/** A new upload of `bytes`, as the server's createDirectUpload. -> `{ uid, uploadUrl }` */
export function createMockStreamUpload({ bytes }) {
  const uid = crypto.randomUUID().replaceAll('-', '');
  uploads.set(uid, { bytes, parts: [], received: 0, blob: null });
  return { uid, uploadUrl: `${MOCK_STREAM_ORIGIN}/upload/${uid}` };
}

/**
 * The upload's answer to a PUT of a piece (`headers` with lower-case names): bytes already
 * here are skipped, as the real one does with a piece sent again. -> `{ status, headers }`
 */
export async function answerUpload(method, url, headers, body) {
  const upload = uploads.get(uidOf(url));
  if (!upload) return { status: 404, headers: {} };
  if (method !== 'PUT') return { status: 405, headers: {} };
  const range = /^bytes (\d+)-(\d+)\/(\d+)$/.exec(headers['content-range'] ?? '');
  if (!range || !(body instanceof Blob)) return { status: 400, headers: {} };
  const [from, to, total] = range.slice(1).map(Number);
  // The wrong file, a piece that isn't the size it says, or one past a gap
  if (total !== upload.bytes || to >= total || to - from + 1 !== body.size || from > upload.received) return { status: 400, headers: {} };
  const fresh = body.slice(Math.max(0, upload.received - from));
  if (fresh.size) upload.parts.push(fresh);
  upload.received += fresh.size;
  if (upload.received < upload.bytes) return { status: 308, headers: { Range: `bytes=0-${upload.received - 1}` } };
  if (!upload.blob) {
    const blob = new Blob(upload.parts);
    upload.parts = [];
    if (await videoStillHasLocation(blob)) {
      console.warn('[mock stream] 403: this video still holds a location (or has no movie box to check)');
      upload.received = 0;
      return { status: 403, headers: {} };
    }
    upload.blob = blob;
  }
  return { status: 200, headers: {} };
}

/** As Mux's GET of an upload: null (no such upload), else `{ arrived, size }`. */
export function mockStreamVideo(uid) {
  const upload = uploads.get(uid);
  return upload ? { arrived: Boolean(upload.blob), size: upload.blob?.size ?? 0 } : null;
}

/** Forget an upload (a refused save, as the server deletes the Mux video). */
export function deleteMockStreamVideo(uid) {
  uploads.delete(uid);
  playback.delete(uid);
}

// The top-level boxes of an MP4, until the first movie fragment: -> its offset, or -1
async function firstFragmentAt(blob) {
  let at = 0;
  while (at + 8 <= blob.size) {
    const head = new DataView(await blob.slice(at, at + 16).arrayBuffer());
    let size = head.getUint32(0);
    if (size === 1) size = Number(head.getBigUint64(8));
    else if (size === 0) size = blob.size - at;
    const type = String.fromCharCode(head.getUint8(4), head.getUint8(5), head.getUint8(6), head.getUint8(7));
    if (type === 'moof') return at;
    if (size < 8) return -1;
    at += size;
  }
  return -1;
}

// A fragmented MP4 as a one-segment HLS playlist: its start (ftyp and moov) is the
// playlist's map, the fragments its segment. `#video.m3u8` marks the link as HLS, as
// Mux's `….m3u8` is (the part after # never reaches the request).
async function playbackUrl(blob, seconds) {
  const at = await firstFragmentAt(blob);
  if (at <= 0) return URL.createObjectURL(blob);
  const init = URL.createObjectURL(blob.slice(0, at, 'video/mp4'));
  const media = URL.createObjectURL(blob.slice(at, blob.size, 'video/mp4'));
  const playlist = [
    '#EXTM3U',
    '#EXT-X-VERSION:7',
    '#EXT-X-PLAYLIST-TYPE:VOD',
    `#EXT-X-TARGETDURATION:${Math.max(1, Math.ceil(seconds))}`,
    '#EXT-X-MEDIA-SEQUENCE:0',
    `#EXT-X-MAP:URI="${init}"`,
    `#EXTINF:${Number(seconds).toFixed(3)},`,
    media,
    '#EXT-X-ENDLIST',
  ].join('\n');
  return `${URL.createObjectURL(new Blob([playlist], { type: 'application/vnd.apple.mpegurl' }))}#video.m3u8`;
}

/**
 * Start "converting" a saved upload: its playback link and thumbnails, made in the
 * background (the save doesn't wait).
 */
export function convertMockVideo(uid, { seconds }) {
  const upload = uploads.get(uid);
  if (!upload?.blob) return;
  const entry = { videoUrl: null, thumb: null, display: null };
  playback.set(uid, entry);
  playbackUrl(upload.blob, seconds).then((url) => {
    entry.videoUrl = url;
  });
  makeMockThumbnails(upload.blob).then((thumbs) => {
    if (!thumbs) return;
    entry.thumb = thumbs.thumb;
    entry.display = thumbs.display;
  });
}

/** A converted video's links, for this session: `{ videoUrl, thumb, display }` or null. */
export const mockPlayback = (uid) => playback.get(uid) || null;
