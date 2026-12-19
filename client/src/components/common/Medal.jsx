import React from 'react';
// Utils
import { medalAspect, medalUrl } from '@/utils/achievements/medalArt';

/**
 * A medal as a picture (19 Dec 2026, the user's report: "these medals are terrible"): the one
 * drawing of a medal (utils/achievements/medalArt.js) in `tier`'s metal, on its ribbon with
 * `ribbon`, else the disc alone. Decorative: whatever shows it says which medal it is.
 * `className` sizes it (a height, or both sides for the disc).
 */
function Medal({ tier, ribbon = false, className = '' }) {
  const height = 120;
  return (
    <img
      src={medalUrl(tier, { ribbon })}
      alt=''
      aria-hidden='true'
      draggable={false}
      width={Math.round(height * medalAspect({ ribbon }))}
      height={height}
      className={className}
      data-medal-art={tier}
    />
  );
}

export default Medal;
