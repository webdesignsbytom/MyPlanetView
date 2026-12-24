// The map scrap on a scrapbook page (components/scrapbook/art/MapScrap.jsx): a place's outline and
// a pin where its landmark stands, boxed for an SVG. Pure.
// A small place's outline is its detailed one once fetched (17 Dec 2026, the user's report: Bali
// was a jagged polygon drawn big; MapScrap passes useCountryOutline's, padded by SCRAP_PAD).
// Utils
import { countryOutline } from '@/utils/map/countryOutline';
import { projectToMap } from '@/utils/map/projection';

// Room round the pin, in shares of the box's side: its head stands 0.25 above its point and its
// ring 0.11 round it, and the scrap's torn edge takes a little more.
export const PIN_ROOM = { above: 0.32, side: 0.17, below: 0.17 };

// Room round the outline, a share of its longer side
export const SCRAP_PAD = 0.08;

/**
 * The outline's paths, a box round them and the pin (`[x, y, width, height]`, made square so
 * the scrap's shape never stretches it), the pin's place on the map, and `size`, the box's
 * side. The pin's landmark may stand off the outline's main pieces (an island the outline
 * leaves out): the box grows to take it in. `outline` is the place's (countryOutline's, padded
 * by SCRAP_PAD), its usual one when not given.
 */
export function scrapDrawing(code, latitude, longitude, outline = countryOutline(code, { pad: SCRAP_PAD })) {
  if (!outline) return null;
  let [x, y, w, h] = outline.viewBox.split(' ').map(Number);
  const pin = Number.isFinite(latitude) && Number.isFinite(longitude) ? projectToMap(latitude, longitude) : null;
  if (pin) {
    // The pin is drawn in proportion to the box (MapScrap scales it by the box's side), so each
    // pass makes room round it for the box as it now is; the box stops growing within a few.
    for (let pass = 0; pass < 4; pass += 1) {
      const side = Math.max(w, h);
      const minX = Math.min(x, pin.x - side * PIN_ROOM.side);
      const minY = Math.min(y, pin.y - side * PIN_ROOM.above);
      const maxX = Math.max(x + w, pin.x + side * PIN_ROOM.side);
      const maxY = Math.max(y + h, pin.y + side * PIN_ROOM.below);
      [x, y, w, h] = [minX, minY, maxX - minX, maxY - minY];
    }
  }
  const side = Math.max(w, h);
  const box = [x - (side - w) / 2, y - (side - h) / 2, side, side].map((n) => Math.round(n * 100) / 100);
  return { paths: outline.paths, box, pin, size: side };
}
