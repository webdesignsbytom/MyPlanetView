import React, { memo } from 'react';
// Utils
import { REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';

// The ids index.css's Christmas rules name (`url(#…)`): keep the two in step
export const CHRISTMAS_RED_PAPER_ID = 'mpv-xmas-red';
export const CHRISTMAS_GREEN_PAPER_ID = 'mpv-xmas-green';
export const SNOW_FILTER_ID = 'mpv-snow';

// The paper's stripes, in CSS pixels on screen (the same at every zoom, so close in on an island
// it's still wrapping paper, never two giant stripes): a tile of red with a wide kraft-gold
// stripe and a thin one beside it, slanting down to the right, as a candy-cane wrapping paper's
const TILE = 26;
const WIDE = { y: 3, height: 7 };
const THIN = { y: 13, height: 2.5 };
const SLANT = 45;

// The snow banked up along the coasts: how far in from the sea its soft blue shade reaches, on
// screen, and how deep it is at the shore
const BANK_PX = 7;
const BANK_OPACITY = 0.55;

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
 * The Christmas map's art (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish:
 * countries "all white and look like fluffy snow", the places been to "like this image", a
 * red wrapping paper with kraft-gold stripes): the red and the green (lived in) papers as
 * patterns, and the snow's filter, a soft blue shade banked along every coast inside the land
 * (the land's own outline blurred), so the land reads as snow lying deep. index.css puts the
 * papers on the places wrapped and the filter on the layer marked data-snow-layer, only while
 * the map is still: both cost a redraw on every frame of a pan. Lit snow (feDiffuseLighting,
 * every place a pillow) was tried first and dropped: one frame took 5.5 s in the tests' browser.
 *
 * In the world map's SVG and a country map's (never both on the page at once, so the ids are
 * shared), with its zoom: a pattern's stripes and the snow's slope are a few pixels on screen
 * at every zoom (the world map passes it in the names' steps, so it re-renders a few times a
 * doubling).
 */
function ChristmasDefs({ zoom }) {
  const scale = 1 / (zoom * REFERENCE_PX_PER_UNIT);
  return (
    <defs>
      <Paper id={CHRISTMAS_RED_PAPER_ID} colour='--xmas-red' scale={scale} />
      <Paper id={CHRISTMAS_GREEN_PAPER_ID} colour='--xmas-green' scale={scale} />
      <filter id={SNOW_FILTER_ID} x='-2%' y='-2%' width='104%' height='104%' colorInterpolationFilters='sRGB' data-snow-filter>
        {/* The land's outline, softened: under 1 near the sea */}
        <feGaussianBlur in='SourceAlpha' stdDeviation={BANK_PX * scale} result='soft' />
        {/* The shade where the softened land falls short, inside the land alone */}
        <feFlood floodOpacity={BANK_OPACITY} style={{ floodColor: 'var(--xmas-shade)' }} result='shade' />
        <feComposite in='shade' in2='soft' operator='out' result='bank' />
        <feComposite in='bank' in2='SourceAlpha' operator='in' result='inside' />
        <feMerge>
          <feMergeNode in='SourceGraphic' />
          <feMergeNode in='inside' />
        </feMerge>
      </filter>
    </defs>
  );
}

export default memo(ChristmasDefs);
