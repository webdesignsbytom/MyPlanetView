import { describe, expect, it } from 'vitest';

import { clamp } from '../src/utils/numbers.js';
import { distanceKm, distanceMeters, EARTH_RADIUS_M } from '../src/utils/distance.js';

describe('clamp', () => {
  it('keeps a number between two others, the upper one winning if they cross', () => {
    expect(clamp(5, 1, 600)).toBe(5);
    expect(clamp(0, 1, 600)).toBe(1);
    expect(clamp(900, 1, 600)).toBe(600);
    expect(clamp(5, 10, 3)).toBe(3);
  });
});

describe('distance', () => {
  it('is the great circle on the Earth’s mean radius', () => {
    expect(EARTH_RADIUS_M).toBe(6371008.8);
    expect(distanceKm({ latitude: 0, longitude: 0 }, { latitude: 0, longitude: 180 })).toBeCloseTo(Math.PI * 6371.0088, 6);
    expect(distanceMeters(51.5074, -0.1278, 48.8566, 2.3522)).toBeGreaterThan(343_000);
    expect(distanceMeters(51.5074, -0.1278, 48.8566, 2.3522)).toBeLessThan(344_000);
    expect(distanceMeters(10, 20, 10, 20)).toBe(0);
  });
});
