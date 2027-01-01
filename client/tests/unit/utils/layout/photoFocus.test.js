import { describe, it, expect } from 'vitest';
import { focusFrame, FOCUS_FILL } from '@/utils/layout/photoFocus';

// A 3:2 picture whose focus is the middle half across and two fifths down, a little right of centre
const FOCUS = { x: 0.3, y: 0.3, width: 0.5, height: 0.4 };

describe('focusFrame', () => {
  it('zooms in until the focus fills the box across, centred on it', () => {
    const frame = focusFrame({ width: 600, height: 400 }, 1.5, FOCUS);
    // The focus 80% of the box's width: 480px of a picture 960px wide
    expect(frame.width).toBeCloseTo((FOCUS_FILL * 600) / 0.5);
    expect(frame.height).toBeCloseTo(960 / 1.5);
    // The focus's middle (55% across, 50% down) on the box's
    expect(frame.left + 0.55 * frame.width).toBeCloseTo(300);
    expect(frame.top + 0.5 * frame.height).toBeCloseTo(200);
  });

  it('stops at the box’s height when that comes first, in a wide box', () => {
    const frame = focusFrame({ width: 500, height: 200 }, 1.5, FOCUS);
    // 160px of focus down, in a picture 400px tall
    expect(frame.height).toBeCloseTo(400);
    expect(0.4 * frame.height).toBeCloseTo(FOCUS_FILL * 200);
  });

  it('never draws the picture smaller than covering the box, as in a nearly square one', () => {
    const frame = focusFrame({ width: 400, height: 450 }, 1.5, FOCUS);
    expect(frame.width).toBeCloseTo(675);
    expect(frame.height).toBeCloseTo(450);
    expect(frame.top).toBe(0);
  });

  it('keeps the picture over the whole box when centring would pull an edge in', () => {
    const corner = { x: 0.85, y: 0.8, width: 0.15, height: 0.2 };
    const box = { width: 500, height: 300 };
    const frame = focusFrame(box, 1.5, corner);
    expect(frame.left).toBeCloseTo(box.width - frame.width);
    expect(frame.top).toBeCloseTo(box.height - frame.height);
    const topLeft = focusFrame(box, 1.5, { x: 0, y: 0, width: 0.15, height: 0.2 });
    expect([topLeft.left, topLeft.top]).toEqual([0, 0]);
  });

  it('gives nothing for a box with no size', () => {
    expect(focusFrame({ width: 0, height: 300 }, 1.5, FOCUS)).toBeNull();
    expect(focusFrame(null, 1.5, FOCUS)).toBeNull();
  });
});
