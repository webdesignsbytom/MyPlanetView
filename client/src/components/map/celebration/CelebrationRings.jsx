import React from 'react';
// Styles: the celebrations' animations
import '@/styles/celebration.css';

const RING = 'celebration-ring absolute left-1/2 top-1/2 size-16 -translate-1/2 rounded-full border-2';

/**
 * Two rings, gold then cream, going out from the middle of their box (`relative`) at `at`
 * seconds, as the picture arrives: where the plane lands, a One Shot's print lands, a bucket
 * list tick is drawn, a place completed fills to the top (24 Dec 2026; utils/map/celebrations.js
 * CELEBRATION_TIMING). Decorative; hidden with reduced motion (styles/celebration.css).
 */
function CelebrationRings({ at }) {
  return (
    <>
      <span aria-hidden='true' className={`${RING} border-poster-gold-light`} style={{ '--ring-delay': `${at}s` }} data-celebration-rings='' />
      <span aria-hidden='true' className={`${RING} border-poster-cream`} style={{ '--ring-delay': `${at + 0.25}s` }} />
    </>
  );
}

export default CelebrationRings;
