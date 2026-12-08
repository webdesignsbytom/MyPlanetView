import React, { memo } from 'react';
// Utils
import { REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';

// The patterns' ids, which the rules below name (`url(#…)`)
export const CHRISTMAS_RED_PAPER_ID = 'mpv-xmas-red';
export const CHRISTMAS_GREEN_PAPER_ID = 'mpv-xmas-green';

// The rules that put the papers on the places wrapped (the map page's data-christmas says
// which). Never on the place under the pointer, which takes the gold hover, nor on a pole's
// compass rose (no data-status); a country map's states carry data-status too. The same while
// the map moves (3 Dec 2026, the user's report of lag and glitches: the paper went flat while
// it moved and its stripes popped back as it stopped, with a slow frame each time).
// Here, beside the patterns, and never in the site's stylesheet, with no var() in a `fill`
// (8 Dec 2026, the user's report: on a phone's Samsung Internet every place wrapped was its
// flat fallback red, no stripe at all; desktop and phone Chrome drew the stripes). In a style
// sheet of the page a `url(#…)` is the page's own in every browser, where one from the
// stylesheet's file, or one in a declaration with a var(), can be looked for in that file by
// an older engine; and the fallback colour is the place's `color`, so the `fill` is plain.
export const CHRISTMAS_PAPER_RULES = `
[data-christmas='visited'] svg [data-status='VISITED']:not(:hover),
[data-christmas='unvisited'] svg [data-status]:not([data-status='VISITED'], [data-status='LIVED']):not(:hover) {
  color: var(--xmas-red);
  fill: url(#${CHRISTMAS_RED_PAPER_ID}) currentColor;
}
[data-christmas='visited'] svg [data-status='LIVED']:not(:hover) {
  color: var(--xmas-green);
  fill: url(#${CHRISTMAS_GREEN_PAPER_ID}) currentColor;
}`;

// The paper's stripes, in CSS pixels on screen (the same at every zoom, so close in on an island
// it's still wrapping paper, never two giant stripes): a tile of red with a wide kraft-gold
// stripe and a thin one beside it, slanting down to the right, as a candy-cane wrapping paper's
const TILE = 26;
const WIDE = { y: 3, height: 7 };
const THIN = { y: 13, height: 2.5 };
const SLANT = 45;

function Paper({ id, colour, scale }) {
  return (
    <pattern id={id} patternUnits='userSpaceOnUse' width={TILE} height={TILE} patternTransform={`rotate(${SLANT}) scale(${scale})`}>
      <rect width={TILE} height={TILE} style={{ fill: `var(${colour})` }} />
      <rect y={WIDE.y} width={TILE} height={WIDE.height} style={{ fill: 'var(--xmas-stripe)' }} />
      <rect y={THIN.y} width={TILE} height={THIN.height} style={{ fill: 'var(--xmas-stripe)' }} />
    </pattern>
  );
}

/**
 * The Christmas map's papers (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish:
 * the places been to "like this image", a red wrapping paper with kraft-gold stripes): the red
 * and the green (lived in) as patterns, put on the places wrapped by the rules drawn with them
 * (CHRISTMAS_PAPER_RULES), still or moving (3 Dec 2026, the user's report of lag and glitches:
 * the paper swapped for flat colour while the map moved, so it flickered on every stop). The
 * snow's banks along the coasts are a
 * picture (christmas/SnowBanks.jsx): as an SVG blur filter on the land they drew the whole map
 * again whenever it settled or the pointer moved onto another country.
 *
 * In the world map's SVG and a country map's (never both on the page at once, so the ids are
 * shared), with its zoom: a pattern's stripes are a few pixels on screen at every zoom (the
 * world map passes it in the names' steps, so it re-renders a few times a doubling).
 */
function ChristmasDefs({ zoom }) {
  const scale = 1 / (zoom * REFERENCE_PX_PER_UNIT);
  return (
    <defs>
      <style>{CHRISTMAS_PAPER_RULES}</style>
      <Paper id={CHRISTMAS_RED_PAPER_ID} colour='--xmas-red' scale={scale} />
      <Paper id={CHRISTMAS_GREEN_PAPER_ID} colour='--xmas-green' scale={scale} />
    </defs>
  );
}

export default memo(ChristmasDefs);
