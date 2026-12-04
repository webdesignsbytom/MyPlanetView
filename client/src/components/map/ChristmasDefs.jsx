import React, { memo } from 'react';
// Utils
import { REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';

// The ids index.css's Christmas rules name (`url(#…)`): keep the two in step
export const CHRISTMAS_RED_PAPER_ID = 'mpv-xmas-red';
export const CHRISTMAS_GREEN_PAPER_ID = 'mpv-xmas-green';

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
 * and the green (lived in) as patterns, which index.css puts on the places wrapped, still or
 * moving (3 Dec 2026, the user's report of lag and glitches: the paper swapped for flat colour
 * while the map moved, so it flickered on every stop). The snow's banks along the coasts are a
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
      <Paper id={CHRISTMAS_RED_PAPER_ID} colour='--xmas-red' scale={scale} />
      <Paper id={CHRISTMAS_GREEN_PAPER_ID} colour='--xmas-green' scale={scale} />
    </defs>
  );
}

export default memo(ChristmasDefs);
