import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';

// Mediabunny stood in for: what the encoder asks of it
const bunny = vi.hoisted(() => ({ canEncode: true, added: [], finalized: 0, cancelled: 0, sources: [] }));
vi.mock('mediabunny', () => ({
  canEncodeVideo: vi.fn(async () => bunny.canEncode),
  QUALITY_HIGH: 'high',
  BufferTarget: class {
    buffer = new Uint8Array([0, 0, 0, 24, 102, 116, 121, 112]).buffer;
  },
  Mp4OutputFormat: class {
    constructor(options) {
      this.options = options;
    }
  },
  CanvasSource: class {
    constructor(canvas, options) {
      this.canvas = canvas;
      this.options = options;
      bunny.sources.push(this);
    }
    async add(timestamp, duration) {
      bunny.added.push([timestamp, duration]);
    }
  },
  Output: class {
    addVideoTrack(source, options) {
      this.track = { source, options };
    }
    async start() {}
    async finalize() {
      bunny.finalized += 1;
    }
    async cancel() {
      bunny.cancelled += 1;
    }
  },
}));

import { NO_VIDEO_MESSAGE, STOPPED_MESSAGE, canEncodeMp4, encodeVideo, recorderType } from '@/utils/travelVideos/encodeVideo';

beforeEach(() => {
  Object.assign(bunny, { canEncode: true, added: [], finalized: 0, cancelled: 0, sources: [] });
});
afterEach(() => {
  vi.unstubAllGlobals();
});

const canvasOf = (extra = {}) => Object.assign({ width: 1080, height: 1920 }, extra);

describe('recorderType', () => {
  it('takes an MP4 where the browser records one, else a WebM, else none', () => {
    expect(recorderType(() => true)).toBe('video/mp4;codecs=avc1');
    expect(recorderType((type) => type.startsWith('video/webm'))).toBe('video/webm;codecs=vp9');
    expect(recorderType((type) => type === 'video/webm')).toBe('video/webm');
    expect(recorderType(() => false)).toBeNull();
    expect(recorderType()).toBeNull();
  });
});

describe('canEncodeMp4', () => {
  it('needs WebCodecs, then asks whether H.264 can be made at that size', async () => {
    expect(await canEncodeMp4({ width: 1080, height: 1920, fps: 30 })).toBe(false);
    vi.stubGlobal('VideoEncoder', class {});
    expect(await canEncodeMp4({ width: 1080, height: 1920, fps: 30 })).toBe(true);
    const { canEncodeVideo } = await import('mediabunny');
    expect(canEncodeVideo).toHaveBeenLastCalledWith('avc', { width: 1080, height: 1920, frameRate: 30 });
    bunny.canEncode = false;
    expect(await canEncodeMp4({ width: 1080, height: 1920, fps: 30 })).toBe(false);
  });
});

describe('encodeVideo with WebCodecs', () => {
  beforeEach(() => vi.stubGlobal('VideoEncoder', class {}));

  it('draws and adds every frame at its moment, then writes the MP4', async () => {
    const drawn = [];
    const progress = [];
    const canvas = canvasOf();
    const made = await encodeVideo({ canvas, fps: 30, frames: 3, drawFrame: (i) => drawn.push(i), onProgress: (share) => progress.push(share) });
    expect(drawn).toEqual([0, 1, 2]);
    expect(bunny.added.map(([t]) => t)).toEqual([0, 1 / 30, 2 / 30]);
    expect(bunny.added.every(([, d]) => d === 1 / 30)).toBe(true);
    expect(progress).toEqual([1 / 3, 2 / 3, 1]);
    expect(bunny.finalized).toBe(1);
    expect(bunny.sources[0].canvas).toBe(canvas);
    expect(bunny.sources[0].options).toMatchObject({ codec: 'avc', keyFrameInterval: 2 });
    expect(made).toMatchObject({ type: 'video/mp4', extension: 'mp4', webm: false });
    expect(made.blob.type).toBe('video/mp4');
  });

  it('stops when asked, throwing it away', async () => {
    const controller = new AbortController();
    const err = await encodeVideo({
      canvas: canvasOf(),
      fps: 30,
      frames: 10,
      drawFrame: (i) => (i === 1 ? controller.abort() : null),
      signal: controller.signal,
    }).catch((e) => e);
    expect(err.name).toBe('AbortError');
    expect(err.message).toBe(STOPPED_MESSAGE);
    expect(bunny.cancelled).toBe(1);
    expect(bunny.finalized).toBe(0);
  });

  it('throws away a video whose drawing failed', async () => {
    await expect(encodeVideo({ canvas: canvasOf(), fps: 30, frames: 3, drawFrame: () => Promise.reject(new Error('no')) })).rejects.toThrow('no');
    expect(bunny.cancelled).toBe(1);
  });
});

describe('encodeVideo without WebCodecs', () => {
  it('says the browser can’t when it can’t record a canvas either', async () => {
    await expect(encodeVideo({ canvas: canvasOf(), fps: 30, frames: 3, drawFrame: () => {} })).rejects.toThrow(NO_VIDEO_MESSAGE);
    vi.stubGlobal('MediaRecorder', { isTypeSupported: () => true });
    await expect(encodeVideo({ canvas: canvasOf(), fps: 30, frames: 3, drawFrame: () => {} })).rejects.toThrow(NO_VIDEO_MESSAGE);
  });

  it('records the canvas in real time, a WebM where the browser makes no MP4', async () => {
    const tracks = [{ stop: vi.fn() }];
    const recorders = [];
    class FakeRecorder {
      static isTypeSupported = (type) => type.startsWith('video/webm');
      constructor(stream, options) {
        this.stream = stream;
        this.options = options;
        recorders.push(this);
      }
      start() {}
      stop() {
        this.ondataavailable({ data: new Blob(['webm'], { type: 'video/webm' }) });
        this.onstop();
      }
    }
    vi.stubGlobal('MediaRecorder', FakeRecorder);
    const canvas = canvasOf({ captureStream: vi.fn(() => ({ getTracks: () => tracks })) });
    const drawn = [];
    const made = await encodeVideo({ canvas, fps: 60, frames: 3, drawFrame: (i) => drawn.push(i) });
    expect(canvas.captureStream).toHaveBeenCalledWith(60);
    expect(recorders[0].options.mimeType).toBe('video/webm;codecs=vp9');
    // The first frame is drawn before recording starts, then each on its moment
    expect(drawn).toEqual([0, 0, 1, 2]);
    expect(made).toMatchObject({ type: 'video/webm', extension: 'webm', webm: true });
    expect(tracks[0].stop).toHaveBeenCalled();
  });
});
