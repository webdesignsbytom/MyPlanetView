// @vitest-environment node
import { describe, expect, it } from 'vitest';
import {
  LEVELS_PER_STEP,
  SEA_CYCLE_S,
  biggestChange,
  changesPerCycle,
  ease,
  jumpTimes,
  levelsOf,
  seaKeyframes,
  seaSteps,
  staircase,
} from '@/utils/map/seaSteps';

// 13 Dec 2026, the user's wish: the sea changes a few times a second instead of on every frame
// (docs/launch/_SiteChecks/Scroll-freeze-on-map-panels.md)
const WORLD_MAP = { sea: '#1d9dda', mid: '#0056b3', deep: '#042d58' };

// A staircase's stops: [value, from, to] with the positions as fractions
const stopsOf = (fn) =>
  fn
    .slice('linear('.length, -1)
    .split(', ')
    .map((stop) => {
      const [value, from, to] = stop.split(' ');
      return [Number(value), parseFloat(from) / 100, parseFloat(to) / 100];
    });

describe('the sea’s ease', () => {
  it('is CSS’s `ease`: 0 to 1, rising all the way, 0.8024 half way', () => {
    expect(ease(0)).toBe(0);
    expect(ease(1)).toBe(1);
    expect(ease(0.5)).toBeCloseTo(0.8024, 4);
    for (let i = 1; i <= 100; i += 1) expect(ease(i / 100)).toBeGreaterThan(ease((i - 1) / 100));
  });

  it('jumps where the smooth curve passes half way between two steps', () => {
    const times = jumpTimes(10);
    expect(times).toHaveLength(10);
    times.forEach((t, k) => expect(ease(t)).toBeCloseTo((k + 0.5) / 10, 6));
    for (let k = 1; k < times.length; k += 1) expect(times[k]).toBeGreaterThan(times[k - 1]);
  });
});

describe('a staircase', () => {
  it('holds each value from one jump to the next, 0 first and 1 last', () => {
    const stops = stopsOf(staircase(4));
    expect(stops).toHaveLength(5);
    expect(stops[0].slice(0, 2)).toEqual([0, 0]);
    expect(stops.at(-1)[0]).toBe(1);
    expect(stops.at(-1)[2]).toBe(1);
    stops.forEach(([value, from, to], k) => {
      expect(value).toBeCloseTo(k / 4, 4);
      expect(to).toBeGreaterThan(from);
      // Each step starts where the last ended: a jump, never a slope
      if (k > 0) expect(from).toBe(stops[k - 1][2]);
    });
  });

  it('is the smooth curve rounded to its steps, at any moment', () => {
    const stops = stopsOf(staircase(36));
    for (let i = 0; i <= 200; i += 1) {
      const x = i / 200;
      const held = stops.find(([, from, to]) => x >= from && x < to) ?? stops.at(-1);
      expect(Math.abs(held[0] - ease(x))).toBeLessThanOrEqual(1 / 36 / 2 + 0.002);
    }
  });

  it('needs a whole number of steps', () => {
    expect(() => staircase(0)).toThrow();
    expect(() => staircase(2.5)).toThrow();
  });
});

describe('the steps for the sea colours', () => {
  it('reads a colour’s levels and the biggest change between two', () => {
    expect(levelsOf('#1d9dda')).toEqual([29, 157, 218]);
    expect(biggestChange(WORLD_MAP.sea, WORLD_MAP.mid)).toBe(71);
    expect(biggestChange(WORLD_MAP.deep, WORLD_MAP.sea)).toBe(130);
    expect(() => levelsOf('blue')).toThrow();
  });

  it('moves the World map’s sea two levels a step: about 5 changes a second', () => {
    const steps = seaSteps([WORLD_MAP]);
    expect(steps).toEqual({ rise: 36, deepen: 46, clear: 65 });
    expect(biggestChange(WORLD_MAP.sea, WORLD_MAP.mid) / steps.rise).toBeLessThanOrEqual(LEVELS_PER_STEP);
    expect(biggestChange(WORLD_MAP.mid, WORLD_MAP.deep) / steps.deepen).toBeLessThanOrEqual(LEVELS_PER_STEP);
    expect(biggestChange(WORLD_MAP.deep, WORLD_MAP.sea) / steps.clear).toBeLessThanOrEqual(LEVELS_PER_STEP);
    const perSecond = changesPerCycle(steps) / SEA_CYCLE_S;
    expect(perSecond).toBeGreaterThan(3);
    expect(perSecond).toBeLessThan(8);
  });

  it('takes the most steps any sea needs, and at least one', () => {
    const still = { sea: '#c9a86a', mid: '#c9a86a', deep: '#c9a86a' };
    expect(seaSteps([still])).toEqual({ rise: 1, deepen: 1, clear: 1 });
    expect(seaSteps([still, WORLD_MAP])).toEqual(seaSteps([WORLD_MAP]));
  });
});

describe('the keyframes', () => {
  const css = seaKeyframes({ rise: 3, deepen: 4, clear: 5 });

  it('fade sea-mid in, then sea-deep, then sea-deep out, each part a staircase', () => {
    expect(css).toContain('@keyframes ocean-mid {');
    expect(css).toContain('@keyframes ocean-deep {');
    expect(css.match(/linear\(/g)).toHaveLength(3);
    expect(css).toContain(staircase(3));
    expect(css).toContain(staircase(4));
    expect(css).toContain(staircase(5));
  });

  it('drop sea-mid at once at 75%, under the opaque sea-deep', () => {
    const mid = css.slice(css.indexOf('@keyframes ocean-mid'), css.indexOf('@keyframes ocean-deep'));
    expect(mid).toMatch(/75% \{\s*opacity: 1;\s*animation-timing-function: step-start;/);
  });
});
