import React, { memo } from 'react';
// Media
import banksUrl from '@/assets/map/snow-banks.webp';
// Utils
import { MAP_BOTTOM, MAP_TOP, MAP_WIDTH } from '@/utils/map/projection';
import { snowBankOpacity } from '@/utils/map/snowBanks';

/**
 * The Christmas map's snow banked along the coasts (3 Dec 2026, the user's report of lag): a
 * soft blue shade just inside every coast, so the land reads as snow lying deep. One picture of
 * the whole map, made by images/src/tools/snow-banks.mjs, drawn over the land as SeaDepths draws
 * the sea's, so a frame costs one bitmap; it was an SVG blur filter, which drew the whole land
 * again offscreen when the map settled and when the pointer moved onto another country. Over the
 * countries and under their names, badges and pins; takes no presses. `zoom` in the names' steps:
 * faded out as the map zooms in, where the banks would widen (snowBankOpacity).
 */
function SnowBanks({ zoom }) {
  const opacity = snowBankOpacity(zoom);
  if (opacity <= 0) return null;
  return (
    <image
      href={banksUrl}
      x={0}
      y={MAP_TOP}
      width={MAP_WIDTH}
      height={MAP_BOTTOM - MAP_TOP}
      preserveAspectRatio='none'
      opacity={opacity}
      aria-hidden='true'
      className='pointer-events-none'
      data-snow-banks=''
    />
  );
}

export default memo(SnowBanks);
