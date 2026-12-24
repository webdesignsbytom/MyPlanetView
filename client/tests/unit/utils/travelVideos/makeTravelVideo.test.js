import { beforeEach, describe, expect, it, vi } from 'vitest';

const api = vi.hoisted(() => ({ getPassport: vi.fn(), getPhotoPage: vi.fn() }));
vi.mock('@/api/travelApi', () => api);
const encode = vi.hoisted(() => ({ encodeVideo: vi.fn() }));
vi.mock('@/utils/travelVideos/encodeVideo', () => encode);
vi.mock('@/utils/postcards/uploadPostcardPicture', () => ({ photoAsBlob: vi.fn(async (url) => (url.includes('broken') ? Promise.reject(new Error('404')) : new Blob([url]))) }));
// The stamps' icons load as nothing (a star in their place); the rest of the drawing is real
vi.mock('@/utils/postcards/drawPostcard', async (actual) => ({ ...(await actual()), loadImage: vi.fn(async () => null) }));

import { NO_PAGES_MESSAGE, NO_PHOTOS_MESSAGE, NO_PLACES_MESSAGE, inOrderTaken, makeTravelVideo, samplePhotos, videoScene } from '@/utils/travelVideos/makeTravelVideo';
import { FakePath2D, fakeContext } from '../shareCard/fakeCanvas';

const photo = (id, countryCode, takenAt, extra = {}) => ({ id, countryCode, takenAt, kind: 'PHOTO', displayUrl: `https://x/${id}.jpg`, ...extra });
const visit = (countryCode, firstVisitedOn) => ({ countryCode, status: 'VISITED', firstVisitedOn, markedAt: null });
const map = {
  id: 'map-1',
  name: 'Charlie & Alex’s travels',
  splitUk: false,
  visits: [visit('GB', '1990-01-14'), visit('FR', '2014-06-01')],
  strings: [{ from: 'FR', to: 'GB' }],
  stats: { continents: 1 },
};

beforeEach(() => {
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    return fakeContext(this);
  });
  vi.stubGlobal('createImageBitmap', vi.fn(async () => ({ width: 1600, height: 1200 })));
  api.getPassport.mockReset();
  api.getPhotoPage.mockReset();
  encode.encodeVideo.mockReset();
  // Draws every frame, as the real one does, and hands back an MP4
  encode.encodeVideo.mockImplementation(async ({ frames, drawFrame, onProgress }) => {
    for (let i = 0; i < frames; i++) {
      await drawFrame(i);
      onProgress?.((i + 1) / frames);
    }
    return { blob: new Blob(['mp4'], { type: 'video/mp4' }), type: 'video/mp4', extension: 'mp4', webm: false };
  });
});

describe('samplePhotos', () => {
  it('takes two shuffled pages from the whole map, never a hidden photo, in the order taken', async () => {
    const getPage = vi
      .fn()
      .mockResolvedValueOnce({ photos: [photo('b', 'FR', '2020-01-01'), photo('h', 'FR', '2019-01-01', { hidden: true })], nextCursor: 'c1' })
      .mockResolvedValueOnce({ photos: [photo('a', 'GB', '2010-01-01'), photo('v', 'GB', '2011-01-01', { kind: 'VIDEO' }), photo('u', 'GB', null)], nextCursor: 'c2' });
    const photos = await samplePhotos('map-1', { getPage, seed: 7 });
    expect(photos.map((p) => p.id)).toEqual(['a', 'b', 'u']);
    expect(getPage).toHaveBeenCalledTimes(2);
    expect(getPage).toHaveBeenNthCalledWith(1, { mapId: 'map-1', order: 'shuffle', seed: 7, display: true, limit: 60, cursor: undefined });
    expect(getPage).toHaveBeenNthCalledWith(2, expect.objectContaining({ seed: 7, cursor: 'c1' }));
  });

  it('stops at the last page', async () => {
    const getPage = vi.fn().mockResolvedValue({ photos: [photo('a', 'GB', '2010-01-01')], nextCursor: null });
    await samplePhotos('map-1', { getPage, seed: 1 });
    expect(getPage).toHaveBeenCalledTimes(1);
  });

  it('puts undated photos last', () => {
    expect(inOrderTaken([photo('x', 'FR', null), photo('y', 'FR', '2001-01-01')]).map((p) => p.id)).toEqual(['y', 'x']);
  });
});

describe('videoScene', () => {
  it('says what to do when there’s nothing to make each from', async () => {
    await expect(videoScene('reveal', { map: { ...map, visits: [] } })).rejects.toThrow(NO_PLACES_MESSAGE);
    api.getPhotoPage.mockResolvedValue({ photos: [photo('h', 'FR', '2020-01-01', { hidden: true })], nextCursor: null });
    await expect(videoScene('slideshow', { map })).rejects.toThrow(NO_PHOTOS_MESSAGE);
    api.getPassport.mockResolvedValue({ passport: { map: { name: 'x' }, totals: {}, pages: [] } });
    await expect(videoScene('passport', { map })).rejects.toThrow(NO_PAGES_MESSAGE);
  });

  it('reads the passport as a viewer sees it', async () => {
    api.getPassport.mockResolvedValue({
      passport: { map: { name: 'x', plan: { id: 'FREE' } }, totals: { countries: 1 }, pages: [{ countryCode: 'FR', status: 'VISITED', enteredOn: '2014-06-01', stamps: [] }] },
    });
    const stages = [];
    const scene = await videoScene('passport', { map, seconds: 4, onStage: (stage) => stages.push(stage) });
    expect(api.getPassport).toHaveBeenCalledWith({ mapId: 'map-1' }, { asViewer: true });
    expect(scene.seconds).toBe(4);
    expect(stages).toEqual(['passport']);
  });

  it('plays the photos that load, choosing again without one that won’t', async () => {
    api.getPhotoPage.mockResolvedValue({ photos: [photo('a', 'GB', '2010-01-01'), photo('broken', 'FR', '2011-01-01', { displayUrl: 'https://x/broken.jpg' }), photo('c', 'IT', '2012-01-01')], nextCursor: null });
    const scene = await videoScene('slideshow', { map });
    // Two of the three: intro 2, GB 1.5, a 2.5, IT 1.5, c 2.5, end 3 (with France's, 17)
    expect(scene.seconds).toBe(13);
    const ctx = fakeContext();
    scene.painter.draw(ctx, 9.9);
  });

  it('says so when no photo will load', async () => {
    api.getPhotoPage.mockResolvedValue({ photos: [photo('broken', 'FR', '2011-01-01', { displayUrl: 'https://x/broken.jpg' })], nextCursor: null });
    await expect(videoScene('slideshow', { map })).rejects.toThrow('Your photos couldn’t be loaded');
  });

  it('times the reveal by the map’s places', async () => {
    expect((await videoScene('reveal', { map })).seconds).toBe(10);
    expect((await videoScene('reveal', { map, seconds: 3 })).seconds).toBe(3);
  });
});

describe('makeTravelVideo', () => {
  it('draws every frame of the reveal and names its file', async () => {
    const progress = [];
    const video = await makeTravelVideo('reveal', { map, seconds: 3, onProgress: (p) => progress.push(p) });
    const [{ canvas, fps, frames }] = encode.encodeVideo.mock.calls[0];
    expect([canvas.width, canvas.height, fps, frames]).toEqual([1080, 1920, 30, 90]);
    expect(video).toMatchObject({ fileName: 'my-planet-view-map-reveal.mp4', type: 'video/mp4', seconds: 3, webm: false });
    expect(progress.at(-1)).toEqual({ stage: 'drawing', share: 1 });
  });

  it('names a WebM for what it is', async () => {
    encode.encodeVideo.mockResolvedValue({ blob: new Blob(['w'], { type: 'video/webm' }), type: 'video/webm', extension: 'webm', webm: true });
    const video = await makeTravelVideo('reveal', { map, seconds: 2 });
    expect(video).toMatchObject({ fileName: 'my-planet-view-map-reveal.webm', webm: true });
  });

  it('passes the signal on, so the dialog can stop it', async () => {
    const controller = new AbortController();
    await makeTravelVideo('reveal', { map, seconds: 1, signal: controller.signal });
    expect(encode.encodeVideo.mock.calls[0][0].signal).toBe(controller.signal);
  });
});
