// The trip planner's picture before it has a place (19 Dec 2026, the user's wish: "a picture of
// the world or something. no the globe. but lots of countries"): the world map, each country in
// the pastel the map gives it (so neighbours never match), on the sea, without Antarctica. Drawn
// as the share dialog's picture draws the land: every place of one colour in one path, so seven
// paths however many countries. The outlines ride with the map's own chunk, already loaded there.
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { pastelNumberFor } from '@/utils/map/visitStatus';

// From Greenland's north to Cape Horn, in map units (projection.js), as the share picture's
export const WORLD_VIEW_BOX = '0 10 2000 840';

let drawn = null;

/** The land as seven paths, one per pastel: `[{ pastel: 1…7, d }]`, worked out once. */
export function worldByPastel() {
  if (drawn) return drawn;
  const groups = Array.from({ length: 7 }, () => []);
  for (const [code, pieces] of Object.entries(COUNTRY_SHAPES)) {
    if (code === 'AQ') continue;
    groups[(pastelNumberFor(code) || 1) - 1].push(...pieces);
  }
  drawn = groups.map((pieces, i) => ({ pastel: i + 1, d: pieces.join(' ') }));
  return drawn;
}
