// The small map in the bucket list's tick form (18 Dec 2026, the user's design): the chosen
// country close up among its neighbours, in burgundy with its name in gold capitals, the others
// in their own pastels dimmed, and the tick's pin once one is set. Pure, so it's tested without
// drawing; imported only by the tick form's code (lazy, with the bucket list's panel), which the
// outlines' chunk rides with.
import { COUNTRY_BY_CODE, countryName } from '@/utils/map/countries';
import { drawnPlaces, shapesOf } from '@/utils/map/drawnPlaces';
import { DETAIL_SHAPE_BOUNDS } from '@/utils/map/detailShapeBounds';
import { COUNTRY_COLOUR } from '@/utils/map/countryStyle';
import { UK_NATION_COLOUR } from '@/utils/map/ukNations';
import { projectToMap } from '@/utils/map/projection';
import { tripMapBox } from '@/utils/trips/tripMapBox';

// How far round the country's box a neighbour may be and still be drawn: the picture is wider
// than the box (the SVG shows the box whole, `meet`, and the land either side of it), so places
// up to this many box widths away on either side can show
const REACH = 2.5;

const overlaps = (a, b) => a[0] <= b[2] && a[2] >= b[0] && a[1] <= b[3] && a[3] >= b[1];

/**
 * The picture for `code` (a place as the map draws it: a UK nation on a map that splits the UK):
 * `{ viewBox, box, places, dot, label }`, or null with no place chosen or none known.
 *   - `places`: `[{ code, d, colour, chosen }]`, the shapes near it (`d` every piece of its
 *     outline in one path, `colour` its pastel's number, 1 to 7);
 *   - `dot`: `{ x, y, r }` for a place with no shape of its own (Monaco, a pole), else null;
 *   - `label`: `{ x, y, size, text }`, its name under its pin, in map units.
 */
export function tickMapView(code, { splitUk = false } = {}) {
  const place = code ? COUNTRY_BY_CODE[code] : null;
  if (!place) return null;
  const box = tripMapBox([{ countryCode: code }]);
  if (!box) return null;

  const reach = [box.x - box.w * REACH, box.y - box.h * REACH, box.x + box.w * (1 + REACH), box.y + box.h * (1 + REACH)];
  const places = [];
  for (const { code: other } of drawnPlaces({ splitUk }).shaped) {
    const chosen = other === code;
    const near = chosen || (DETAIL_SHAPE_BOUNDS[other] || []).some((stretch) => overlaps(stretch, reach));
    const pieces = near ? shapesOf(other) : null;
    if (!pieces?.length) continue;
    places.push({ code: other, d: pieces.join(' '), colour: COUNTRY_COLOUR[other] ?? UK_NATION_COLOUR[other] ?? 1, chosen });
  }
  // The chosen place last, so its gold edge is drawn over its neighbours'
  places.sort((a, b) => Number(a.chosen) - Number(b.chosen));

  const size = box.h * 0.075;
  const hasShape = places.some((p) => p.chosen);
  const dot = hasShape ? null : { x: place.pinX, y: place.pinY, r: box.h * 0.05 };
  return {
    viewBox: `${box.x} ${box.y} ${box.w} ${box.h}`,
    box,
    places,
    dot,
    label: { x: place.pinX, y: place.pinY + size * 2.2, size, text: countryName(code).toUpperCase() },
  };
}

/**
 * The tick's pin in the picture (`spot` `{ latitude, longitude }`): `{ x, y, height }` in map
 * units, its point on the spot, or null without one.
 */
export function tickMapPin(spot, view) {
  if (!spot || !view || !Number.isFinite(spot.latitude) || !Number.isFinite(spot.longitude)) return null;
  const at = projectToMap(spot.latitude, spot.longitude);
  if (!at) return null;
  return { x: at.x, y: at.y, height: view.box.h * 0.17 };
}
