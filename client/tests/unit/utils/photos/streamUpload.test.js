import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { STREAM_CHUNK_BYTES, STREAM_UPLOAD_FAILED, sendToStream } from '@/utils/photos/streamUpload';

// The browser's XHR, standing in: each PUT is kept, and answered from `answers` in turn
// (a status, optionally with a Range header; 0 is a dropped connection)
let requests;
let answers;
class FakeXhr {
  constructor() {
    this.headers = {};
    this.upload = {};
    requests.push(this);
  }
  open(method, url) {
    Object.assign(this, { method, url });
  }
  setRequestHeader(name, value) {
    this.headers[name] = value;
  }
  getResponseHeader(name) {
    return name === 'Range' ? (this.range ?? null) : null;
  }
  send(body) {
    this.body = body;
    const { status, range } = answers.shift() ?? { status: 500 };
    queueMicrotask(() => {
      if (status === 0) return this.onerror?.();
      this.upload.onprogress?.({ lengthComputable: true, loaded: body.size });
      Object.assign(this, { status, range });
      this.onload?.();
    });
  }
}

const URL_ = 'https://storage.googleapis.com/uploads/abc';
const fileOf = (bytes) => ({ size: bytes, slice: (from, to) => ({ size: to - from, from, to }) });
const ranges = () => requests.map((r) => r.headers['Content-Range']);
const noWait = vi.fn(async () => {});

beforeEach(() => {
  requests = [];
  answers = [];
  noWait.mockClear();
  vi.stubGlobal('XMLHttpRequest', FakeXhr);
  vi.spyOn(console, 'warn').mockImplementation(() => {});
});
afterEach(() => vi.unstubAllGlobals());

describe('sendToStream', () => {
  it('sends pieces of a multiple of 256 KiB, each naming its bytes, until the last one’s 200', async () => {
    expect(STREAM_CHUNK_BYTES % (256 * 1024)).toBe(0);
    const total = STREAM_CHUNK_BYTES * 2 + 5;
    answers = [{ status: 308 }, { status: 308 }, { status: 201 }];
    const onProgress = vi.fn();
    await sendToStream(fileOf(total), URL_, { onProgress, wait: noWait });
    expect(requests.map((r) => [r.method, r.url])).toEqual(Array(3).fill(['PUT', URL_]));
    expect(ranges()).toEqual([
      `bytes 0-${STREAM_CHUNK_BYTES - 1}/${total}`,
      `bytes ${STREAM_CHUNK_BYTES}-${STREAM_CHUNK_BYTES * 2 - 1}/${total}`,
      `bytes ${STREAM_CHUNK_BYTES * 2}-${total - 1}/${total}`,
    ]);
    expect(onProgress).toHaveBeenLastCalledWith(1, { sent: total, total });
    expect(noWait).not.toHaveBeenCalled();
  });

  it('carries on from where the upload says it got to', async () => {
    const total = STREAM_CHUNK_BYTES + 10;
    answers = [{ status: 308, range: `bytes=0-${STREAM_CHUNK_BYTES - 1001}` }, { status: 200 }];
    await sendToStream(fileOf(total), URL_, { wait: noWait });
    expect(ranges()[1]).toBe(`bytes ${STREAM_CHUNK_BYTES - 1000}-${total - 1}/${total}`);
  });

  it('sends a piece again after a dropped connection or a server error, waiting longer each time', async () => {
    answers = [{ status: 0 }, { status: 503 }, { status: 200 }];
    await sendToStream(fileOf(10), URL_, { wait: noWait });
    expect(ranges()).toEqual(Array(3).fill('bytes 0-9/10'));
    expect(noWait.mock.calls).toEqual([[3000], [10000]]);
  });

  it('gives up with a sentence people can read after five tries, or on a refusal', async () => {
    answers = Array(5).fill({ status: 0 });
    await expect(sendToStream(fileOf(10), URL_, { wait: noWait })).rejects.toThrow(STREAM_UPLOAD_FAILED);
    expect(requests).toHaveLength(5);
    requests = [];
    answers = [{ status: 403 }];
    await expect(sendToStream(fileOf(10), URL_, { wait: noWait })).rejects.toThrow(STREAM_UPLOAD_FAILED);
    expect(requests).toHaveLength(1);
  });

  it('fails when the last piece is never said to be complete', async () => {
    answers = [{ status: 308 }];
    await expect(sendToStream(fileOf(10), URL_, { wait: noWait })).rejects.toThrow(STREAM_UPLOAD_FAILED);
  });
});
