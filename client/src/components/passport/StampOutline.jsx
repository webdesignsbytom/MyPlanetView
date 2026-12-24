import React, { createElement, useId } from 'react';
// Utils
import { STAMP_GEOMETRY } from '@/utils/passport/stampShapes';
import { stampLook } from '@/utils/passport/passportBook';
import { wornSeed } from '@/utils/passport/wornInk';
// The worn print
import { WornPart } from '@/components/common/WornInk';

// Its size on the page (h-5 w-5), in pixels, for its worn print's scale
const SIZE = 20;

/**
 * The dotted outline of a stamp still to collect: the shape the landmark's stamp will have,
 * small, dotted and un-inked. Decorative (the landmark's name is beside it). Printed worn as the
 * passport's stamps are (components/common/WornInk.jsx; `worn` false prints it clean).
 */
function StampOutline({ landmarkId, worn = true }) {
  const id = useId();
  const { shape, tilt } = stampLook(landmarkId);
  const { width, height, outer } = STAMP_GEOMETRY[shape];
  const { tag, ...attrs } = outer;
  return (
    <svg
      viewBox={`-6 -6 ${width + 12} ${height + 12}`}
      aria-hidden='true'
      focusable='false'
      className='block h-5 w-5 overflow-visible text-colour9'
      style={{ transform: `rotate(${tilt}deg)` }}
    >
      <WornPart id={`${id}-worn`} seed={wornSeed(landmarkId)} scale={SIZE / (Math.max(width, height) + 12)} worn={worn}>
        {createElement(tag, { ...attrs, fill: 'none', stroke: 'currentColor', strokeWidth: 14, strokeDasharray: '2 22', strokeLinecap: 'round', strokeLinejoin: 'round' })}
      </WornPart>
    </svg>
  );
}

export default StampOutline;
