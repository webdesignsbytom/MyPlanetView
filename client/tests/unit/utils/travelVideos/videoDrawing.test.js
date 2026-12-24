import { describe, expect, it, vi } from 'vitest';
import { VIDEO_LAYOUT, drawPictureCover, easeOut, frameStore, panAndZoom, word } from '@/utils/travelVideos/videoDrawing';
import { fakeContext } from '../shareCard/fakeCanvas';

describe('the frame and easing', () => {
  it('is a story: 1080 × 1920 with clear bands at the top and foot', () => {
    expect(VIDEO_LAYOUT).toMatchObject({ width: 1080, height: 1920 });
    expect(VIDEO_LAYOUT.clearTop).toBeGreaterThan(0);
    expect(VIDEO_LAYOUT.clearBottom).toBeGreaterThan(0);
  });

  it('eases from 0 to 1, fast then settling', () => {
    expect(easeOut(0)).toBe(0);
    expect(easeOut(1)).toBe(1);
    expect(easeOut(0.5)).toBeGreaterThan(0.5);
  });

  it('words a count', () => {
    expect(word(1, 'country', 'countries')).toBe('country');
    expect(word(0, 'country', 'countries')).toBe('countries');
    expect(word(3, 'country', 'countries')).toBe('countries');
  });
});

describe('panAndZoom', () => {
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

describe('frameStore', () => {
  it('draws a frame the first time it’s wanted and keeps the latest few', () => {
    const make = vi.fn((key) => ({ key }));
    const frame = frameStore(make, 2);
    const a = frame('a');
    expect(frame('a')).toBe(a);
    frame('b');
    frame('a');
    frame('c');
    // 'b' was the least lately wanted: let go, drawn again when wanted
    expect(make).toHaveBeenCalledTimes(3);
    frame('a');
    expect(make).toHaveBeenCalledTimes(3);
    frame('b');
    expect(make).toHaveBeenCalledTimes(4);
  });
});

describe('drawPictureCover', () => {
  it('fills the box as cover does, zoomed and moved for the pan', () => {
    const picture = { width: 2000, height: 1000 };
    const box = { x: 0, y: 0, width: 1080, height: 1920 };
    const ctx = fakeContext();
    expect(drawPictureCover(ctx, picture, box)).toBe(true);
    const [, x, y, w, h] = ctx.calls.find((c) => c.name === 'drawImage').args;
    expect(h).toBe(1920);
    expect(w).toBe(3840);
    expect(x).toBe((1080 - 3840) / 2);
    expect(y).toBe(0);

    const moved = fakeContext();
    drawPictureCover(moved, picture, box, { zoom: 1.1, panX: 1, panY: -1 });
    const [, mx, my, mw, mh] = moved.calls.find((c) => c.name === 'drawImage').args;
    expect(mh).toBeCloseTo(1920 * 1.1);
    // Panned all the way: its left edge on the box's, and its foot on the box's
    expect(mw).toBeCloseTo(3840 * 1.1);
    expect(mx).toBeCloseTo(0);
    expect(my + mh).toBeCloseTo(1920);
  });

  it('draws nothing for a picture with no size', () => {
    const ctx = fakeContext();
    expect(drawPictureCover(ctx, { width: 0, height: 0 }, { x: 0, y: 0, width: 10, height: 10 })).toBe(false);
    expect(drawPictureCover(ctx, null, { x: 0, y: 0, width: 10, height: 10 })).toBe(false);
    expect(ctx.calls).toHaveLength(0);
  });
});
