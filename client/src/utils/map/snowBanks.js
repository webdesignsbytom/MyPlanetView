// The Christmas map's snow banks along the coasts (components/map/christmas/SnowBanks.jsx): drawn
// into their picture a few pixels wide with the whole world in view, so they widen as the map
// zooms in. Shown whole up to FULL_UNTIL, then fading out over FADE_DOUBLINGS doublings.
import { clamp } from '../functions/numbers.js';

const FULL_UNTIL = 2;
const FADE_DOUBLINGS = 2;

/** How strongly the banks show at a zoom (screen scale): 1 up to zoom 2, 0 from zoom 8. */
export function snowBankOpacity(zoom) {
  const past = Math.log2(Math.max(zoom, 1e-3) / FULL_UNTIL) / FADE_DOUBLINGS;
  return Math.round(clamp(1 - past, 0, 1) * 100) / 100;
}
