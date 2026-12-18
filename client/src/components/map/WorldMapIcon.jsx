import React from 'react';
// Assets
import worldLand from '@/assets/map/world-land.webp';

/**
 * A small world map (19 Dec 2026, the user's design: one on each map's ticket in "Your maps"): the
 * land, from Greenland to Cape Horn, drawn from one small picture (assets/map/world-land.webp,
 * written by images/src/tools/world-mask.mjs; 240 × 119, so its aspect ratio below) as a mask in
 * the text's colour. `className` sets its width and colour. Decorative.
 */
function WorldMapIcon({ className = '' }) {
  return (
    <span
      aria-hidden='true'
      data-world-map-icon=''
      className={`block aspect-[240/119] bg-current mask-contain mask-center mask-no-repeat ${className}`}
      style={{ maskImage: `url("${worldLand}")` }}
    />
  );
}

export default WorldMapIcon;
