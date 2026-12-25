import { beforeEach, describe, expect, it, vi } from 'vitest';
import {
  MOCK_CONVERT_MS,
  MOCK_STREAM_ORIGIN,
  answerUpload,
  convertMockVideo,
  createMockStreamUpload,
  deleteMockStreamVideo,
  mockPlayback,
  mockStreamVideo,
} from '@/dev/mock/stream';
import { box, polyfillBlobReads, stubObjectUrls, videoBlob } from './mockApi';

polyfillBlobReads();

// A browser can't decode these made-up files: the thumbnails are the stand-in's
vi.mock('@/dev/mock/videoThumbnail', () => ({ makeMockThumbnails: vi.fn(async () => ({ thumb: 'blob:thumb', display: 'blob:display' })) }));

// A piece's Content-Range: its first and last byte, of the whole file's `total`
const RANGE = (from, size, total) => ({ 'content-range': `bytes ${from}-${from + size - 1}/${total}` });
const clean = () => videoBlob(box('ftyp', 'isom'), box('moov', box('mvhd', new Uint8Array(8))));
const withLocation = () => videoBlob(box('ftyp', 'isom'), box('moov', new Uint8Array([0xa9, 0x78, 0x79, 0x7a])));

let objectUrls;
beforeEach(() => {
  objectUrls = stubObjectUrls();
});

describe('an upload in pieces, as Mux’s', () => {
  it('makes an upload with its own address', () => {
    const { uid, uploadUrl } = createMockStreamUpload({ bytes: 10 });
    expect(uploadUrl).toBe(`${MOCK_STREAM_ORIGIN}/upload/${uid}`);
    expect(mockStreamVideo(uid)).toEqual({ arrived: false, size: 0 });
  });

  it('answers 404 for an upload it doesn’t have, and 405 for anything but a PUT', async () => {
    expect((await answerUpload('PUT', `${MOCK_STREAM_ORIGIN}/upload/nope`, {})).status).toBe(404);
    const { uploadUrl } = createMockStreamUpload({ bytes: 5 });
    expect((await answerUpload('POST', uploadUrl, {})).status).toBe(405);
  });

  it('refuses a piece without its range, of another size, past a gap or of another file', async () => {
    const { uploadUrl } = createMockStreamUpload({ bytes: 4 });
    expect((await answerUpload('PUT', uploadUrl, {}, new Blob(['ab']))).status).toBe(400);
    expect((await answerUpload('PUT', uploadUrl, RANGE(0, 2, 4), 'ab')).status).toBe(400);
    expect((await answerUpload('PUT', uploadUrl, RANGE(0, 3, 4), new Blob(['ab']))).status).toBe(400);
    expect((await answerUpload('PUT', uploadUrl, RANGE(2, 2, 4), new Blob(['ab']))).status).toBe(400);
    expect((await answerUpload('PUT', uploadUrl, RANGE(0, 2, 9), new Blob(['ab']))).status).toBe(400);
  });

  it('takes a clean video in pieces, saying how far it’s got, and has it once the last one is in', async () => {
    const file = clean();
    const { uid, uploadUrl } = createMockStreamUpload({ bytes: file.size });
    const first = await answerUpload('PUT', uploadUrl, RANGE(0, 10, file.size), file.slice(0, 10));
    expect(first).toEqual({ status: 308, headers: { Range: 'bytes=0-9' } });
    expect(mockStreamVideo(uid).arrived).toBe(false);
    // The same piece again (its answer lost) changes nothing
    expect(await answerUpload('PUT', uploadUrl, RANGE(0, 10, file.size), file.slice(0, 10))).toEqual(first);
    const last = await answerUpload('PUT', uploadUrl, RANGE(10, file.size - 10, file.size), file.slice(10));
    expect(last.status).toBe(200);
    expect(mockStreamVideo(uid)).toEqual({ arrived: true, size: file.size });
  });

  it('refuses (403) a video that still holds a location, and starts it again from nothing', async () => {
    vi.spyOn(console, 'warn').mockImplementation(() => {});
    const file = withLocation();
    const { uid, uploadUrl } = createMockStreamUpload({ bytes: file.size });
    expect((await answerUpload('PUT', uploadUrl, RANGE(0, file.size, file.size), file)).status).toBe(403);
    expect(mockStreamVideo(uid).arrived).toBe(false);
    expect((await answerUpload('PUT', uploadUrl, RANGE(0, 2, file.size), file.slice(0, 2))).headers).toEqual({ Range: 'bytes=0-1' });
  });

  it('forgets a deleted upload', () => {
    const { uid } = createMockStreamUpload({ bytes: 1 });
    deleteMockStreamVideo(uid);
    expect(mockStreamVideo(uid)).toBeNull();
  });
});

describe('converting', () => {
  async function arrived(file) {
    const { uid, uploadUrl } = createMockStreamUpload({ bytes: file.size });
    await answerUpload('PUT', uploadUrl, RANGE(0, file.size, file.size), file);
    return uid;
  }

  it('does nothing for a video that hasn’t arrived', () => {
    const { uid } = createMockStreamUpload({ bytes: 10 });
    convertMockVideo(uid, { seconds: 3 });
    expect(mockPlayback(uid)).toBeNull();
  });

  it('serves a plain MP4 as it is, with its thumbnails', async () => {
    const uid = await arrived(clean());
    convertMockVideo(uid, { seconds: 3 });
    expect(mockPlayback(uid)).toEqual({ videoUrl: null, thumb: null, display: null });
    // The file is read asynchronously: wait for it, not a fixed tick (a busy machine took longer)
    await vi.waitFor(() => expect(mockPlayback(uid)).toEqual({ videoUrl: 'blob:mock/1', thumb: 'blob:thumb', display: 'blob:display' }));
  });

  it('serves a fragmented MP4 as a one-segment HLS playlist', async () => {
    const file = videoBlob(box('ftyp', 'isom'), box('moov', box('mvhd', new Uint8Array(8))), box('moof', new Uint8Array(4)), box('mdat', new Uint8Array(8)));
    const uid = await arrived(file);
    convertMockVideo(uid, { seconds: 2.5 });
    await vi.waitFor(() => expect(mockPlayback(uid).videoUrl).toMatch(/^blob:mock\/3#video\.m3u8$/));
    const playlist = await objectUrls[2].text();
    expect(playlist.split('\n')).toEqual([
      '#EXTM3U',
      '#EXT-X-VERSION:7',
      '#EXT-X-PLAYLIST-TYPE:VOD',
      '#EXT-X-TARGETDURATION:3',
      '#EXT-X-MEDIA-SEQUENCE:0',
      '#EXT-X-MAP:URI="blob:mock/1"',
      '#EXTINF:2.500,',
      'blob:mock/2',
      '#EXT-X-ENDLIST',
    ]);
    // The map is the start (ftyp and moov), the segment the fragments
    expect(objectUrls[0].size + objectUrls[1].size).toBe(file.size);
  });
});
