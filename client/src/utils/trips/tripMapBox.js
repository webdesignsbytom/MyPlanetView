// Where the trip page's map opens (15 Dec 2026, the user's wish: "load with the countries you went
// to zoomed in on. fitting all of them in the container"): round the land of every country the
// trip stops in, in world map units (utils/map/projection.js).
import { placeBox } from '@/utils/shareCard/cardMapView';

// Room round the countries, a share of their span on each side
const PAD = 0.15;
// Never closer than this, in map units, so a small country shows its neighbours round it
// (Jordan about a third of the map's width)
export const TRIP_MAP_MIN_SPAN = [60, 40];

/**
 * The box `{ x, y, w, h }` round the land of the countries these stops are in (each its biggest
 * stretch, as a share card's close-up: placeBox), with room round it, or null with no stop on the
 * map. However far apart they are: the map's viewport keeps the view on the map.
 */
export function tripMapBox(stops = []) {
  let bounds = null;
  for (const stop of stops) {
    const box = stop?.countryCode ? placeBox(stop.countryCode) : null;
    if (!box) continue;
    bounds = bounds
      ? [Math.min(bounds[0], box[0]), Math.min(bounds[1], box[1]), Math.max(bounds[2], box[2]), Math.max(bounds[3], box[3])]
      : [...box];
  }
  if (!bounds) return null;
  const [x0, y0, x1, y1] = bounds;
  const w = Math.max(TRIP_MAP_MIN_SPAN[0], (x1 - x0) * (1 + 2 * PAD));
  const h = Math.max(TRIP_MAP_MIN_SPAN[1], (y1 - y0) * (1 + 2 * PAD));
  return { x: (x0 + x1) / 2 - w / 2, y: (y0 + y1) / 2 - h / 2, w, h };
}
