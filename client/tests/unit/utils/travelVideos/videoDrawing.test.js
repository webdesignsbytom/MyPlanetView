import { describe, expect, it } from 'vitest';
import {
  STAR_PRESS_SECONDS,
  VIDEO_LAYOUT,
  drawCornerMark,
  drawEndCard,
  drawPictureCover,
  drawPressedStar,
  drawStringPart,
  easeOut,
  easeOutBack,
  word,
} from '@/utils/travelVideos/videoDrawing';
import { TRAVEL_VIDEO_COLOURS as V, SHARE_CARD_ATLAS as A, SHARE_CARD_COLOURS as C } from '@/utils/constants/brandColours';
import { DISPLAY_BUSINESS_URL } from '@/utils/constants/constants';
import { fakeContext, linesDrawn, textsDrawn, wordsInBands } from '../shareCard/fakeCanvas';

describe('the frame and easing', () => {
  it('is a story: 1080 × 1920 with clear bands at the top and foot', () => {
    expect(VIDEO_LAYOUT).toMatchObject({ width: 1080, height: 1920 });
    expect(VIDEO_LAYOUT.clearTop).toBeGreaterThan(0);
    expect(VIDEO_LAYOUT.clearBottom).toBeGreaterThan(0);
  });

  it('eases from 0 to 1, the stamp’s overshooting on the way', () => {
    expect(easeOut(0)).toBe(0);
    expect(easeOut(1)).toBe(1);
    expect(easeOut(0.5)).toBeGreaterThan(0.5);
    expect(easeOutBack(0)).toBeCloseTo(0);
    expect(easeOutBack(1)).toBe(1);
    expect(Math.max(...[0.6, 0.7, 0.8, 0.9].map(easeOutBack))).toBeGreaterThan(1);
  });

  it('words a count', () => {
    expect(word(1, 'country', 'countries')).toBe('country');
    expect(word(0, 'country', 'countries')).toBe('countries');
    expect(word(3, 'country', 'countries')).toBe('countries');
  });
});

describe('drawPressedStar', () => {
  it('draws nothing before it starts', () => {
    const ctx = fakeContext();
    drawPressedStar(ctx, { x: 10, y: 10, r: 16, p: 0 });
    expect(ctx.calls).toHaveLength(0);
  });

  it('presses a gold star on, then spreads a ring once it has landed', () => {
    const coming = fakeContext();
    drawPressedStar(coming, { x: 100, y: 200, r: 16, p: 0.5 });
    expect(coming.calls.filter((c) => c.name === 'fill').map((c) => c.fillStyle)).toEqual([V.star, V.starShine]);
    expect(coming.calls.some((c) => c.name === 'arc')).toBe(false);

    const landed = fakeContext();
    drawPressedStar(landed, { x: 100, y: 200, r: 16, p: 1, after: 0.1 });
    const ring = landed.calls.find((c) => c.name === 'arc');
    expect(ring.args.slice(0, 2)).toEqual([100, 200]);
    expect(ring.args[2]).toBeGreaterThan(16);

    const settled = fakeContext();
    drawPressedStar(settled, { x: 100, y: 200, r: 16, p: 1, after: STAR_PRESS_SECONDS + 1 });
    expect(settled.calls.some((c) => c.name === 'arc')).toBe(false);
  });

  it('comes down big and lands at its size', () => {
    const pointsOf = (p) => {
      const ctx = fakeContext();
      drawPressedStar(ctx, { x: 0, y: 0, r: 10, p });
      return ctx.calls.find((c) => c.name === 'moveTo').args;
    };
    // The first point is the star's top, `size` above its middle
    expect(-pointsOf(0.1)[1]).toBeGreaterThan(15);
    expect(pointsOf(1)[1]).toBeCloseTo(-10);
  });
});

describe('drawStringPart', () => {
  const a = { x: 0, y: 0 };
  const b = { x: 200, y: 0 };

  it('draws the whole string to its far end, hanging below the line', () => {
    const ctx = fakeContext();
    drawStringPart(ctx, { a, b, p: 1, colour: '#123456' });
    const curve = ctx.calls.find((c) => c.name === 'quadraticCurveTo');
    expect(curve.args.slice(2)).toEqual([200, 0]);
    // Sagging 12% of its length below the middle
    expect(curve.args[1]).toBeCloseTo(24);
    expect(ctx.calls.find((c) => c.name === 'stroke').strokeStyle).toBe('#123456');
  });

  it('stops part of the way along, on the curve', () => {
    const ctx = fakeContext();
    drawStringPart(ctx, { a, b, p: 0.5 });
    const curve = ctx.calls.find((c) => c.name === 'quadraticCurveTo');
    // Half way along a quadratic: a quarter of each end and half the control point
    expect(curve.args[2]).toBeCloseTo(100);
    expect(curve.args[3]).toBeCloseTo(12);
    expect(ctx.calls.find((c) => c.name === 'stroke').strokeStyle).toBe(V.string);
  });

  it('sags no more than its most, and draws nothing before it starts', () => {
    const ctx = fakeContext();
    drawStringPart(ctx, { a, b: { x: 2000, y: 0 }, p: 1, maxSag: 60 });
    expect(ctx.calls.find((c) => c.name === 'quadraticCurveTo').args[1]).toBeCloseTo(60);
    const none = fakeContext();
    drawStringPart(none, { a, b, p: 0 });
    expect(none.calls).toHaveLength(0);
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

describe('drawCornerMark and drawEndCard', () => {
  it('puts the site’s address in the top corner, below the apps’ band, light over a photo', () => {
    const ctx = fakeContext();
    drawCornerMark(ctx, { onPhoto: true });
    const [line] = linesDrawn(ctx);
    expect(line.text).toBe(DISPLAY_BUSINESS_URL);
    expect(line.y).toBe(VIDEO_LAYOUT.clearTop + 60);
    expect(ctx.calls.find((c) => c.name === 'fillText').fillStyle).toBe(V.light);
    expect(wordsInBands(ctx, VIDEO_LAYOUT)).toEqual([]);
    const plain = fakeContext();
    drawCornerMark(plain);
    expect(plain.calls.find((c) => c.name === 'fillText').fillStyle).toBe(A.goldInk);
  });

  it('ends on the totals and where to make your own, clear of the bands', () => {
    const ctx = fakeContext();
    drawEndCard(ctx, {
      kicker: 'My passport',
      title: 'Sam’s travels',
      numbers: [{ value: 1234, label: 'countries' }, { value: 5, label: 'landmarks stamped' }, { value: 9, label: 'never shown' }],
      line: '2 World Heritage Sites',
    });
    const texts = textsDrawn(ctx);
    expect(texts).toEqual(expect.arrayContaining(['MY PASSPORT', 'Sam’s travels', '1,234', 'COUNTRIES', '5', 'LANDMARKS STAMPED', '2 World Heritage Sites', 'Map your own travels at', DISPLAY_BUSINESS_URL]));
    expect(texts).not.toContain('NEVER SHOWN');
    expect(wordsInBands(ctx, VIDEO_LAYOUT)).toEqual([]);
  });

  // 19 Dec 2026, the user's wish ("update them all"): the share card's new look, never the old
  // poster frame, strip or lettering; the numbers in the middle of the room, the address at the foot
  it('is the share card’s look: cream paper, Gelasio, the address in gold at the foot', () => {
    const ctx = fakeContext();
    drawEndCard(ctx, { kicker: 'My travels in photos', title: 'Sam’s travels', numbers: [{ value: 12, label: 'photos' }, { value: 3, label: 'countries' }] });
    // First its paper (after saving the state it fades in with)
    expect(ctx.calls.find((c) => c.name === 'fillRect')).toMatchObject({ fillStyle: A.paper, args: [0, 0, 1080, 1920] });
    const fills = ctx.calls.filter((c) => c.name === 'fillRect').map((c) => c.fillStyle);
    expect(fills).not.toContain(C.frame);
    expect(fills).not.toContain(C.strip);
    const lines = ctx.calls.filter((c) => c.name === 'fillText');
    expect(lines.every((c) => c.font.endsWith('Gelasio'))).toBe(true);
    const site = lines.at(-1);
    expect([site.args[0], site.fillStyle, site.at[1]]).toEqual([DISPLAY_BUSINESS_URL, A.goldInk, VIDEO_LAYOUT.siteLineY]);
    // The two numbers' block evenly placed between the title's rule and the invitation
    const first = lines.find((c) => c.args[0] === '12');
    const last = lines.find((c) => c.args[0] === 'COUNTRIES');
    const above = first.at[1] - 160 - VIDEO_LAYOUT.contentTop;
    const below = VIDEO_LAYOUT.siteLineY - 140 - last.at[1];
    expect(Math.abs(above - below)).toBeLessThan(60);
  });
});
