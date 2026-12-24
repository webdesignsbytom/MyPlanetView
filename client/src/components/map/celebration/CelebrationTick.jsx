import React from 'react';
// Styles: the celebrations' animations
import '@/styles/celebration.css';

const TICK = 'M 22 54 L 42 74 L 80 28';

/**
 * A bucket list tick's opening (24 Dec 2026, the user's wish: the same style as the landing, its
 * own move): a big gold tick drawn across the middle of the picture as the thing is ticked off,
 * then growing as it goes while the rings go out (styles/celebration.css). Gold with a navy edge,
 * so it shows on the dimmed page and on a country alike. Laid over the picture (its box
 * `relative`); decorative, and hidden with reduced motion.
 */
function CelebrationTick() {
  return (
    <svg
      aria-hidden='true'
      viewBox='0 0 100 100'
      className='celebration-tick pointer-events-none absolute left-1/2 top-1/2 size-40 -translate-1/2 overflow-visible lg:nophone:size-52'
      data-celebration-tick=''
    >
      <path d={TICK} pathLength='1' fill='none' strokeWidth='15' strokeLinecap='round' strokeLinejoin='round' className='celebration-tick-draw stroke-atlas-deep' />
      <path d={TICK} pathLength='1' fill='none' strokeWidth='9' strokeLinecap='round' strokeLinejoin='round' className='celebration-tick-draw stroke-poster-gold-light' />
    </svg>
  );
}

export default CelebrationTick;
