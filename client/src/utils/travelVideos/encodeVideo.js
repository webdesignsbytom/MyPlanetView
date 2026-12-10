// Turning drawn frames into a video file (job 8). Where the browser has WebCodecs' VideoEncoder
// with H.264 (Chrome, Edge, Safari, Firefox's newer releases), each frame is encoded as fast as it
// can be drawn and written into an MP4 by Mediabunny (MPL-2.0, used unchanged; mp4Writer.js, its
// own chunk, loaded only here), which TikTok, Instagram and YouTube all take. Elsewhere the canvas is
// recorded in real time with MediaRecorder: an MP4 where the browser records one, else a WebM,
// which some apps refuse (`webm`, so the dialog can say so).

// A key frame every two seconds (Mediabunny's QUALITY_HIGH sets the bitrate for the size)
const KEY_FRAME_SECONDS = 2;
// MediaRecorder's types, best first
const RECORDER_TYPES = ['video/mp4;codecs=avc1', 'video/mp4', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'];

export const NO_VIDEO_MESSAGE = 'This browser can’t make videos. Try Chrome, Edge, Safari or Firefox.';
export const STOPPED_MESSAGE = 'Stopped.';

const stopped = () => Object.assign(new Error(STOPPED_MESSAGE), { name: 'AbortError' });

/** The type MediaRecorder would record a canvas in here, best first, or null. */
export function recorderType(isSupported = (type) => globalThis.MediaRecorder?.isTypeSupported?.(type)) {
  return RECORDER_TYPES.find((type) => isSupported(type)) ?? null;
}

/** Whether this browser can encode H.264 in the page (WebCodecs), at this size and rate. */
export async function canEncodeMp4({ width, height, fps }) {
  if (typeof globalThis.VideoEncoder === 'undefined') return false;
  try {
    const { canEncodeVideo } = await import('./mp4Writer');
    return await canEncodeVideo('avc', { width, height, frameRate: fps });
  } catch {
    return false;
  }
}

// Encoded with WebCodecs, frame by frame, into an MP4 kept in memory with its index first
async function encodeWithWebCodecs({ canvas, fps, frames, drawFrame, onProgress, signal }) {
  const { BufferTarget, CanvasSource, Mp4OutputFormat, Output, QUALITY_HIGH } = await import('./mp4Writer');
  const target = new BufferTarget();
  const output = new Output({ format: new Mp4OutputFormat({ fastStart: 'in-memory' }), target });
  const source = new CanvasSource(canvas, { codec: 'avc', quality: QUALITY_HIGH, keyFrameInterval: KEY_FRAME_SECONDS });
  output.addVideoTrack(source, { frameRate: fps });
  await output.start();
  try {
    for (let i = 0; i < frames; i++) {
      if (signal?.aborted) throw stopped();
      await drawFrame(i);
      await source.add(i / fps, 1 / fps);
      onProgress?.((i + 1) / frames);
    }
    await output.finalize();
  } catch (err) {
    await output.cancel().catch(() => {});
    throw err;
  }
  return { blob: new Blob([target.buffer], { type: 'video/mp4' }), type: 'video/mp4', extension: 'mp4', webm: false };
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// Recorded in real time: each frame drawn on its moment, the canvas's stream recorded
async function encodeWithRecorder({ canvas, fps, frames, drawFrame, onProgress, signal, type }) {
  const stream = canvas.captureStream(fps);
  const recorder = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 8_000_000 });
  const chunks = [];
  recorder.ondataavailable = (event) => {
    if (event.data?.size) chunks.push(event.data);
  };
  const done = new Promise((resolve, reject) => {
    recorder.onstop = resolve;
    recorder.onerror = (event) => reject(event.error ?? new Error('The video couldn’t be recorded.'));
  });
  await drawFrame(0);
  recorder.start(1000);
  const start = performance.now();
  try {
    for (let i = 0; i < frames; i++) {
      if (signal?.aborted) throw stopped();
      await drawFrame(i);
      onProgress?.((i + 1) / frames);
      const next = start + ((i + 1) * 1000) / fps;
      await wait(Math.max(0, next - performance.now()));
    }
  } finally {
    recorder.stop();
    stream.getTracks().forEach((track) => track.stop());
  }
  await done;
  if (signal?.aborted) throw stopped();
  const base = type.split(';')[0];
  return { blob: new Blob(chunks, { type: base }), type: base, extension: base === 'video/mp4' ? 'mp4' : 'webm', webm: base !== 'video/mp4' };
}

/**
 * Make a video of `frames` frames drawn on `canvas`, `drawFrame(i)` drawing the i-th (it may be
 * async), at `fps`. `onProgress(share)` follows it; `signal` stops it (an AbortError).
 * -> `{ blob, type, extension, webm }`
 */
export async function encodeVideo({ canvas, fps, frames, drawFrame, onProgress, signal }) {
  if (await canEncodeMp4({ width: canvas.width, height: canvas.height, fps })) {
    return encodeWithWebCodecs({ canvas, fps, frames, drawFrame, onProgress, signal });
  }
  const type = typeof canvas.captureStream === 'function' ? recorderType() : null;
  if (!type) throw new Error(NO_VIDEO_MESSAGE);
  return encodeWithRecorder({ canvas, fps, frames, drawFrame, onProgress, signal, type });
}
