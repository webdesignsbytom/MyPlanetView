// The picture of the map at the top of the share dialog (17 Dec 2026, the user's design): the
// world without Antarctica, the places been to in gold over the rest, and the map's pinned
// moments as red pins. Two paths in all (every place's pieces joined into one string each), so
// the picture costs two elements however many places there are. Its own module, so it's tested
// without drawing; imported only by the dialog's code (lazy), which the outlines' chunk rides with.
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { countryOf } from '@/utils/map/ukNations';
import { projectToMap } from '@/utils/map/projection';

// The world from Greenland's north to Cape Horn, in map units (projection.js)
export const PICTURE_BOX = { x: 0, y: 10, width: 2000, height: 840 };
export const PICTURE_VIEW_BOX = `${PICTURE_BOX.x} ${PICTURE_BOX.y} ${PICTURE_BOX.width} ${PICTURE_BOX.height}`;

/**
 * The places drawn in gold for `codes` (a map's places visited or lived in, a trip's countries):
 * each one's own shape, else its country's (a UK nation is the UK, a region with no shape its
 * country), never Antarctica, which the picture leaves out.
 */
export function litPlaces(codes) {
  const lit = new Set();
  for (const code of codes || []) {
    const drawn = COUNTRY_SHAPES[code] ? code : countryOf(code);
    if (drawn && drawn !== 'AQ' && COUNTRY_SHAPES[drawn]) lit.add(drawn);
  }
  return lit;
}

/** The land as two path strings, `lit` (the places in gold) and `rest`, and how many are lit. */
export function pictureLand(codes) {
  const lit = litPlaces(codes);
  const gold = [];
  const rest = [];
  for (const [code, pieces] of Object.entries(COUNTRY_SHAPES)) {
    if (code === 'AQ') continue;
    (lit.has(code) ? gold : rest).push(...pieces);
  }
  return { lit: gold.join(' '), rest: rest.join(' '), count: lit.size };
}

/**
 * The pins (`spots`, the map's momentSpots) where the picture shows them: each `{ id, x, y,
 * bucket }` in map units, inside the picture's box (Antarctica's and the far south's left out).
 */
export function picturePins(spots) {
  const pins = [];
  for (const spot of spots || []) {
    const at = projectToMap(spot.latitude, spot.longitude);
    if (!at || at.y < PICTURE_BOX.y || at.y > PICTURE_BOX.y + PICTURE_BOX.height) continue;
    pins.push({ id: spot.id, x: at.x, y: at.y, bucket: Boolean(spot.bucketItemId) });
  }
  return pins;
}

/** The codes a map's picture lights: its places visited or lived in, never a wish. */
export const beenToCodes = (visits) => (visits || []).filter((v) => v.status === 'VISITED' || v.status === 'LIVED').map((v) => v.countryCode);
