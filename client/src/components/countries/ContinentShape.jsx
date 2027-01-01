import React from 'react';
// Data
import { CONTINENT_SHAPES } from '@/utils/countries/continentShapes.generated';

/**
 * A continent's shape, drawn from the site's own map (26 Dec 2026, the user's pick for the travel
 * pages: nothing to download, scripts/generate-continent-shapes.mjs), in the text colour its
 * `className` gives, filling the box it's given and centred in it. Only a picture, so hidden from
 * screen readers: the continent's name is always beside it. Nothing for a continent it has no
 * shape for.
 */
function ContinentShape({ continent, className = '', ...rest }) {
  const shape = CONTINENT_SHAPES[continent];
  if (!shape) return null;
  return (
    <svg aria-hidden='true' focusable='false' viewBox={shape.viewBox} className={className} data-continent-shape={continent} {...rest}>
      {/* The edge in the fill's colour closes the hairlines between neighbours thinned apart */}
      <path d={shape.d} fill='currentColor' stroke='currentColor' strokeWidth={shape.edge} strokeLinejoin='round' />
    </svg>
  );
}

export default ContinentShape;
