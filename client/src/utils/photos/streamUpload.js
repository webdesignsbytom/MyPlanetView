// Sending a video's file to Mux (docs/API.md "Videos"). The server starts a direct upload
// for it and hands back `uploadUrl`, a resumable upload (Google Cloud Storage's) that needs
// no credentials; this sends the file there in pieces, each answered with how much has
// arrived, and sends a piece again after a dropped connection or a server error.
import { MB } from '../functions/sizes.js';

// Every piece but the last must be a multiple of 256 KiB (Mux's own uploader sends 30 MB)
export const STREAM_CHUNK_BYTES = 32 * MB;
// Waits before each try of a piece: the first at once, then after a failure (a network
// error, a timeout, too many requests, or a 5xx)
const RETRY_DELAYS_MS = [0, 3000, 10000, 30000, 60000];

export const STREAM_UPLOAD_FAILED = 'The video couldn’t be sent. Check your connection and try again.';

const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const worthRetrying = (status) => status === 0 || status === 408 || status === 429 || status >= 500;

/** PUT one piece. -> `{ status, received }`: status 0 for a network error; received from a 308's Range, or null */
function putPiece(uploadUrl, piece, start, total, onLoaded) {
  return new Promise((resolve) => {
    const xhr = new XMLHttpRequest();
    xhr.open('PUT', uploadUrl);
    xhr.setRequestHeader('Content-Range', `bytes ${start}-${start + piece.size - 1}/${total}`);
    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable) onLoaded(event.loaded);
    };
    xhr.onload = () => {
      // "bytes=0-<last byte kept>", when the storage lets the page read it
      const range = /^bytes=0-(\d+)$/.exec(xhr.getResponseHeader('Range') || '');
      resolve({ status: xhr.status, received: range ? Number(range[1]) + 1 : null });
    };
    xhr.onerror = () => resolve({ status: 0, received: null });
    xhr.ontimeout = () => resolve({ status: 0, received: null });
    xhr.send(piece);
  });
}

/**
 * Send `blob` to the upload at `uploadUrl`. onProgress(0..1, { sent, total }) in bytes.
 * Resolves once Mux has the whole file; rejects with a message people can read.
 */
export async function sendToStream(blob, uploadUrl, { onProgress, wait = pause } = {}) {
  const total = blob.size;
  const report = (sent) => onProgress?.(total ? Math.min(sent, total) / total : 0, { sent: Math.min(sent, total), total });
  let start = 0;
  while (start < total) {
    const piece = blob.slice(start, Math.min(start + STREAM_CHUNK_BYTES, total));
    const last = start + piece.size >= total;
    let answer = { status: 0, received: null };
    for (const delayMs of RETRY_DELAYS_MS) {
      if (delayMs) await wait(delayMs);
      answer = await putPiece(uploadUrl, piece, start, total, (loaded) => report(start + loaded));
      if (!worthRetrying(answer.status)) break;
    }
    if (last && (answer.status === 200 || answer.status === 201)) {
      report(total);
      return;
    }
    // 308: more to come, from where the storage says it got to (all of this piece unless it says less)
    if (answer.status !== 308) {
      console.warn('[video upload]', `a piece was answered ${answer.status || 'with a network error'}`);
      throw new Error(STREAM_UPLOAD_FAILED);
    }
    const received = answer.received;
    start = received !== null && received > start && received <= start + piece.size ? received : start + piece.size;
    report(start);
  }
  // The last piece was answered "more to come" without saying what's missing
  console.warn('[video upload]', 'the upload never said it was complete');
  throw new Error(STREAM_UPLOAD_FAILED);
}
