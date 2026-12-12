import { beforeEach, describe, expect, it, vi } from 'vitest';
import { CROSS_FADE_SECONDS, panAndZoom, photoMonth, slideshowPainter } from '@/utils/travelVideos/drawSlideshow';
import { slideshowPlan } from '@/utils/travelVideos/videoRules';
import { VIDEO_LAYOUT } from '@/utils/travelVideos/videoDrawing';
import { SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { pastelNumberFor } from '@/utils/map/visitStatus';
import { FakePath2D, fakeContext, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

let contexts;
beforeEach(() => {
  contexts = [];
  vi.stubGlobal('Path2D', FakePath2D);
  vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockImplementation(function () {
    const ctx = fakeContext(this);
    contexts.push(ctx);
    return ctx;
  });
});

const photo = (id, countryCode, takenAt, extra = {}) => ({ id, countryCode, takenAt, kind: 'PHOTO', displayUrl: `https://x/${id}.jpg`, ...extra });
const picture = (id) => ({ id, width: 1600, height: 1200 });

describe('photoMonth and panAndZoom', () => {
  it('says the month a photo was taken', () => {
    expect(photoMonth({ takenAt: '2023-06-14T10:00:00Z' })).toBe('June 2023');
    expect(photoMonth({ takenAt: null })).toBe('');
    expect(photoMonth({ takenAt: 'not a date' })).toBe('');
    expect(photoMonth(null)).toBe('');
  });

  it('zooms in and out by turns, always covering the frame', () => {
    expect(panAndZoom(0, 0).zoom).toBeLessThan(panAndZoom(0, 1).zoom);
    expect(panAndZoom(1, 0).zoom).toBeGreaterThan(panAndZoom(1, 1).zoom);
    for (const index of [0, 1, 2, 3, 4, 5]) {
      for (const p of [0, 0.5, 1]) {
        const move = panAndZoom(index, p);
        expect(move.zoom).toBeGreaterThanOrEqual(1);
        expect(Math.abs(move.panX)).toBeLessThanOrEqual(1);
        expect(Math.abs(move.panY)).toBeLessThanOrEqual(1);
      }
    }
  });
});

describe('slideshowPainter', () => {
  const photos = [photo('p1', 'GB', '2019-03-01T10:00:00Z'), photo('p2', 'FR', '2020-06-01T10:00:00Z'), photo('p3', 'FR', '2020-06-02T10:00:00Z')];
  const plan = slideshowPlan(photos);
  const map = { name: 'Charlie & Alex’s travels', splitUk: false };
  const pictures = new Map(photos.map((p) => [p.id, picture(p.id)]));
  const slide = (test) => plan.slides.find(test);
  const frameAt = (painter, t) => {
    const ctx = fakeContext();
    painter.draw(ctx, t);
    return ctx;
  };

  it('opens on a title card with the map and what’s to come, and ends on the totals', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const [intro, end] = contexts;
    expect(textsDrawn(intro)).toEqual(expect.arrayContaining(['MY TRAVELS IN PHOTOS', map.name, '3 photos from 2 countries', DISPLAY_BUSINESS_URL]));
    expect(textsDrawn(end)).toEqual(expect.arrayContaining(['3', 'photos', '2', 'countries', 'Map your own travels at']));
    expect(frameAt(painter, 0.5).calls.find((c) => c.name === 'drawImage').args[0]).toBe(intro.canvas);
    expect(frameAt(painter, plan.seconds - 0.1).calls.find((c) => c.name === 'drawImage').args[0]).toBe(end.canvas);
  });

  it('puts each country’s poster before its photos, or its pastel when it has none', async () => {
    const poster = { width: 1024, height: 1536 };
    const painter = await slideshowPainter({ map, plan, pictures, posters: new Map([['GB', poster]]) });
    const gb = slide((s) => s.kind === 'title' && s.countryCode === 'GB');
    frameAt(painter, gb.at + CROSS_FADE_SECONDS + 0.1);
    const gbCard = contexts.at(-1);
    expect(textsDrawn(gbCard)).toEqual(expect.arrayContaining(['NEXT STOP', 'United Kingdom']));
    expect(gbCard.calls.find((c) => c.name === 'drawImage').args[0]).toBe(poster);

    const fr = slide((s) => s.kind === 'title' && s.countryCode === 'FR');
    frameAt(painter, fr.at + CROSS_FADE_SECONDS + 0.1);
    const frCard = contexts.at(-1);
    expect(textsDrawn(frCard)).toContain('France');
    expect(frCard.calls.some((c) => c.name === 'fillRect' && c.fillStyle === C.visits[pastelNumberFor('FR') - 1])).toBe(true);
    // Made once: showing France again draws no new card
    const made = contexts.length;
    frameAt(painter, fr.at + 0.6);
    expect(contexts.length).toBe(made);
  });

  it('shows a photo across the frame with its country and month, and the site’s mark', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const second = slide((s) => s.kind === 'photo' && s.photo.id === 'p2');
    const ctx = frameAt(painter, second.at + CROSS_FADE_SECONDS + 0.1);
    expect(ctx.calls.find((c) => c.name === 'drawImage').args[0]).toBe(pictures.get('p2'));
    expect(textsDrawn(ctx)).toEqual(expect.arrayContaining(['France', 'June 2020', DISPLAY_BUSINESS_URL]));
    expect(wordsInBands(ctx, VIDEO_LAYOUT)).toEqual([]);
  });

  it('shows a photo whose picture didn’t load as black, still captioned', async () => {
    const painter = await slideshowPainter({ map, plan, pictures: new Map() });
    const first = slide((s) => s.kind === 'photo');
    const ctx = frameAt(painter, first.at + CROSS_FADE_SECONDS + 0.1);
    expect(ctx.calls.some((c) => c.name === 'drawImage')).toBe(false);
    expect(textsDrawn(ctx)).toContain('United Kingdom');
  });

  it('cross-fades from one slide into the next', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    const first = slide((s) => s.kind === 'photo');
    const ctx = frameAt(painter, first.at + CROSS_FADE_SECONDS / 2);
    const images = ctx.calls.filter((c) => c.name === 'drawImage');
    // The title card under, the photo fading in over it
    expect(images[0].args[0]).not.toBe(pictures.get('p1'));
    expect(images.at(-1).args[0]).toBe(pictures.get('p1'));
    expect(images.at(-1).alpha).toBeGreaterThan(0);
    expect(images.at(-1).alpha).toBeLessThan(1);
  });

  it('keeps every word clear of the apps’ bands', async () => {
    const painter = await slideshowPainter({ map, plan, pictures });
    for (const card of contexts) expect(wordsInBands(card, VIDEO_LAYOUT)).toEqual([]);
    for (const s of plan.slides) expect(wordsInBands(frameAt(painter, s.at + s.seconds / 2), VIDEO_LAYOUT)).toEqual([]);
  });
});
