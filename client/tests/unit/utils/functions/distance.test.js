import { describe, expect, it } from 'vitest';

import * as server from '../../../../../server/src/utils/distance.js';
import { distanceKm, distanceMeters } from '@/utils/functions/distance';

const LONDON = { latitude: 51.5074, longitude: -0.1278 };
const PARIS = { latitude: 48.8566, longitude: 2.3522 };

describe('distance', () => {
  it('measures the great circle in metres and km', () => {
    const metres = distanceMeters(LONDON.latitude, LONDON.longitude, PARIS.latitude, PARIS.longitude);
    expect(metres).toBeGreaterThan(343_000);
    expect(metres).toBeLessThan(344_000);
    expect(distanceKm(LONDON, PARIS)).toBeCloseTo(metres / 1000, 9);
    expect(distanceKm(PARIS, LONDON)).toBeCloseTo(distanceKm(LONDON, PARIS), 9);
    expect(distanceMeters(1, 1, 1, 1)).toBe(0);
  });

  it('is on the Earth’s mean radius: half the world round is 20,015 km', () => {
    expect(distanceKm({ latitude: 0, longitude: 0 }, { latitude: 0, longitude: 180 })).toBeCloseTo(Math.PI * 6371.0088, 6);
    expect(distanceKm({ latitude: 90, longitude: 0 }, { latitude: -90, longitude: 0 })).toBeCloseTo(20015.1, 1);
  });

  it('gives the same answers as the server’s copy', () => {
    const pairs = [
      [LONDON, PARIS],
      [{ latitude: -33.87, longitude: 151.21 }, { latitude: 40.71, longitude: -74.01 }],
      [{ latitude: 64.15, longitude: -21.94 }, { latitude: 64.15, longitude: -21.94 }],
    ];
    for (const [a, b] of pairs) {
      expect(server.distanceKm(a, b)).toBe(distanceKm(a, b));
      expect(server.distanceMeters(a.latitude, a.longitude, b.latitude, b.longitude)).toBe(distanceMeters(a.latitude, a.longitude, b.latitude, b.longitude));
    }
  });
});
