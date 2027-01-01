// A shaped postage stamp's paper (utils/scrapbook/stampOutlines.js; 25 Dec 2026, the user: "do all
// of them", then "do more of the different shape ones"): its outline, the perforations along its
// edges, and its print cut to the shape inside them.
import { describe, expect, it } from 'vitest';
import { insetPolygon, stampOutline } from '@/utils/scrapbook/stampOutlines';

const CUT = ['triangle', 'triangle-down', 'diamond', 'hexagon', 'octagon', 'round', 'oval'];

// The distance from (x, y) to the segment a–b
const toSegment = ([x, y], [ax, ay], [bx, by]) => {
  const dx = bx - ax;
  const dy = by - ay;
  const t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)));
  return Math.hypot(x - (ax + dx * t), y - (ay + dy * t));
};
const corners = (path) => [...path.matchAll(/(-?[\d.]+) (-?[\d.]+)/g)].map((match) => [Number(match[1]), Number(match[2])]);

describe('insetPolygon', () => {
  it('moves every edge of a square in', () => {
    expect(insetPolygon([[0, 0], [100, 0], [100, 100], [0, 100]], 10)).toEqual([[10, 10], [90, 10], [90, 90], [10, 90]]);
  });

  it('works whichever way round the corners go', () => {
    expect(insetPolygon([[0, 0], [0, 100], [100, 100], [100, 0]], 10)).toEqual([[10, 10], [10, 90], [90, 90], [90, 10]]);
  });
});

describe('stampOutline', () => {
  it('is null for the rectangular stamps, perforated in CSS', () => {
    for (const shape of ['upright', 'wide', 'tall', 'square', 'block', 'nothing']) expect(stampOutline(shape), shape).toBeNull();
  });

  it('puts every hole on the edge of a straight-sided shape, one at each corner, evenly apart', () => {
    for (const shape of CUT.filter((one) => one !== 'round' && one !== 'oval')) {
      const outline = stampOutline(shape);
      const points = corners(outline.path);
      for (const hole of outline.holes) {
        const nearest = Math.min(...points.map((point, i) => toSegment(hole, point, points[(i + 1) % points.length])));
        expect(nearest, `${shape} ${hole}`).toBeLessThan(0.02);
      }
      for (const point of points) expect(outline.holes, shape).toContainEqual(point);
      expect(outline.holes.length, shape).toBeGreaterThan(points.length * 3);
    }
  });

  it('rings a round or oval stamp with holes on its edge', () => {
    for (const shape of ['round', 'oval']) {
      const outline = stampOutline(shape);
      const { cx, cy } = outline.frame.ellipse;
      const rx = 50;
      const ry = outline.height / 2;
      for (const [x, y] of outline.holes) expect(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2, shape).toBeCloseTo(1, 1);
      expect(outline.holes.length, shape).toBeGreaterThan(25);
    }
    expect(stampOutline('round').print).toBe('ellipse(42.5% 42.5% at 50% 50%)');
    expect(stampOutline('oval').print).toBe('ellipse(42.5% 44% at 50% 50%)');
  });

  it('cuts the print inside the holes and draws the frame line inside the print', () => {
    for (const shape of CUT.filter((one) => one !== 'round' && one !== 'oval')) {
      const outline = stampOutline(shape);
      expect(outline.print, shape).toMatch(/^polygon\(/);
      const print = [...outline.print.matchAll(/([\d.]+)% ([\d.]+)%/g)].map((match) => [Number(match[1]), (Number(match[2]) * outline.height) / 100]);
      expect(print, shape).toHaveLength(outline.frame.points.length);
      // Each frame corner sits inside the print's, nearer the middle
      const middle = print.reduce(([x, y], [px, py]) => [x + px / print.length, y + py / print.length], [0, 0]);
      outline.frame.points.forEach((point, i) => {
        expect(Math.hypot(point[0] - middle[0], point[1] - middle[1]), shape).toBeLessThan(Math.hypot(print[i][0] - middle[0], print[i][1] - middle[1]));
      });
    }
  });

  it('gives a canvas the outline and the print’s shape as corners or an ellipse (a postcard’s stamp)', () => {
    const diamond = stampOutline('diamond');
    expect(diamond.edge.points).toEqual([[50, 0], [100, 50], [50, 100], [0, 50]]);
    expect(diamond.printArea.points).toEqual(insetPolygon(diamond.edge.points, 7.5));
    expect(diamond.print).toBe(`polygon(${diamond.printArea.points.map(([x, y]) => `${x}% ${y}%`).join(', ')})`);
    const oval = stampOutline('oval');
    expect(oval.edge.ellipse).toEqual({ cx: 50, cy: 62.5, rx: 50, ry: 62.5 });
    expect(oval.printArea.ellipse).toEqual({ cx: 50, cy: 62.5, rx: 42.5, ry: 55 });
  });

  it('gives the hexagon and the octagon the scenes’ own shape, so none of the picture is cut', () => {
    expect(stampOutline('hexagon').height / 100).toBeCloseTo(60 / 52, 2);
    expect(stampOutline('octagon').height / 100).toBeCloseTo(60 / 52, 1);
  });
});
