// A share card's close-up cropped round its places (cardMapView.js `crop`) drawn with the small
// places' detailed outlines (17 Dec 2026, the user's report: a small place drawn big from the
// whole map's outlines is a jagged polygon, as Bali was in the celebration). The whole map's
// outlines are simplified to 0.35 map units; a close-up no wider than CROP_DETAIL_SPAN draws a
// map unit about 3 pixels or more across (the card's map is 940 wide), so they show. Only the
// small places (countryOutline.js `wantsDetail`, under 60 map units across, most of their files
// under 10 KB) whose land is in the crop: a big country keeps its usual outline (the user: "big
// countries dont need a complex outline"), and a card of the whole world, or a wider crop,
// fetches nothing.
import { DETAIL_SHAPE_BOUNDS } from '@/utils/map/detailShapeBounds';
import { countryOutline } from '@/utils/map/countryOutline';
import { loadDetailedOutline } from '@/utils/map/detailedOutlines';
import { isUkNation } from '@/utils/map/ukNations';

// The widest close-up, in map units, drawn with the small places' detailed outlines
export const CROP_DETAIL_SPAN = 320;

/**
 * The small places with land in `view` (`[x, y, width, height]` in map units) to draw from their
 * detailed outlines, as this map draws them (the UK's four nations on a split map, else the
 * UK): none for a view wider than CROP_DETAIL_SPAN.
 */
export function cropDetailCodes(view, { splitUk = false } = {}) {
  if (!view || view[2] > CROP_DETAIL_SPAN) return [];
  const [left, top] = view;
  const right = left + view[2];
  const bottom = top + view[3];
  return Object.keys(DETAIL_SHAPE_BOUNDS).filter(
    (code) =>
      (splitUk ? code !== 'GB' : !isUkNation(code)) &&
      DETAIL_SHAPE_BOUNDS[code].some(([minX, minY, maxX, maxY]) => maxX >= left && minX <= right && maxY >= top && minY <= bottom) &&
      Boolean(countryOutline(code)?.wantsDetail),
  );
}

/**
 * The detailed outlines of cropDetailCodes' places, fetched (once a visit; detailedOutlines.js):
 * `{ code: paths }`, a place that couldn't be fetched (offline) left out, to keep its usual
 * outline. Never fails.
 */
export async function loadCropDetail(view, options) {
  const codes = cropDetailCodes(view, options);
  const loaded = await Promise.all(codes.map(async (code) => [code, await loadDetailedOutline(code)]));
  return Object.fromEntries(loaded.filter(([, paths]) => paths));
}
