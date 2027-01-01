// Life's One Shots: the server's rules (server/src/utils/oneShots.js), copied for the page's own
// counting. Change both together: tests/unit/utils/oneShots/oneShotRules.test.js
// runs the same cases through each.
import { BIG_FIVE, ONE_SHOTS, ONE_SHOT_BY_KEY } from './oneShotItems';
import { clamp } from '@/utils/functions/numbers';

export const ONE_SHOT_NOTES_MAX = 500;
export const ONE_SHOT_TRAVELLERS_MAX = 20;
// Photos of you with it, the first on its card (26 Nov 2026, the user's wish)
export const ONE_SHOT_PHOTOS_MAX = 5;
export const ONE_SHOT_SOURCES = Object.freeze(['MANUAL', 'FLIGHT']);
export const POLAR_CIRCLE_LATITUDE = 66.5634;

const toVector = ({ latitude, longitude }) => {
  const lat = (latitude * Math.PI) / 180;
  const lng = (longitude * Math.PI) / 180;
  return [Math.cos(lat) * Math.cos(lng), Math.cos(lat) * Math.sin(lng), Math.sin(lat)];
};
const toPoint = ([x, y, z]) => ({
  latitude: (Math.atan2(z, Math.hypot(x, y)) * 180) / Math.PI,
  longitude: (Math.atan2(y, x) * 180) / Math.PI,
});

/** Points along the great circle between two places, both ends included. */
export function greatCirclePoints(from, to, steps = 96) {
  const a = toVector(from);
  const b = toVector(to);
  const dot = clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1);
  const angle = Math.acos(dot);
  if (angle < 1e-6) return [toPoint(a), toPoint(b)];
  const sin = Math.sin(angle);
  return Array.from({ length: steps + 1 }, (_, i) => {
    const t = i / steps;
    const wa = Math.sin((1 - t) * angle) / sin;
    const wb = Math.sin(t * angle) / sin;
    return toPoint([wa * a[0] + wb * b[0], wa * a[1] + wb * b[1], wa * a[2] + wb * b[2]]);
  });
}

/** The lines on the globe a flight crossed (EQUATOR, DATE_LINE, ARCTIC_CIRCLE, ANTARCTIC_CIRCLE). -> a Set */
export function flightCrossings(from, to) {
  const crossed = new Set();
  const points = greatCirclePoints(from, to);
  for (let i = 0; i < points.length; i += 1) {
    const point = points[i];
    if (point.latitude >= POLAR_CIRCLE_LATITUDE) crossed.add('ARCTIC_CIRCLE');
    if (point.latitude <= -POLAR_CIRCLE_LATITUDE) crossed.add('ANTARCTIC_CIRCLE');
    if (!i) continue;
    const before = points[i - 1];
    if ((before.latitude < 0 && point.latitude > 0) || (before.latitude > 0 && point.latitude < 0)) crossed.add('EQUATOR');
    if (Math.abs(point.longitude - before.longitude) > 180) crossed.add('DATE_LINE');
  }
  return crossed;
}

