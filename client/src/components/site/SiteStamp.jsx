import React, { useId } from 'react';
// Utils
import { star } from '@/utils/layout/roundStamp';

/**
 * The site's name in the bar as a rectangular rubber stamp (19 Dec 2026, the user's wish: "Make my
 * planet view, in the navbar look like a rectangular stamp. A fancy ish one. Like a rectangular
 * version of the one on the contact page"): the passport office's round stamp (RoundStamp) drawn
 * as a rectangle, in one ink, the text's colour: a thick frame and a thin one inside it, a star at
 * either end, and between them a band of ink with the name knocked out of it, so the bar shows
 * through its letters; a little tilted, as a stamp pressed by hand. Decoration: the link round it
 * carries the name. Sized by its height (styles/siteBar.css).
 */
function SiteStamp() {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  return (
    <svg viewBox='0 0 300 64' aria-hidden='true' focusable='false' className='site-stamp' data-site-stamp=''>
      <defs>
        {/* The name cut out of the band */}
        <mask id={`${id}-band`}>
          <rect width='300' height='64' fill='white' />
          <text x='150' y='38.4' fontSize='18' textAnchor='middle' textLength='196' lengthAdjust='spacing' fill='black' className='font-atlas font-bold'>
            MY PLANET VIEW
          </text>
        </mask>
      </defs>
      <g className='site-stamp-ink'>
        <rect x='2.5' y='2.5' width='295' height='59' rx='7' fill='none' stroke='currentColor' strokeWidth='3.5' />
        <rect x='9' y='9' width='282' height='46' rx='3' fill='none' stroke='currentColor' strokeWidth='1.25' />
        <path d={star(24, 32, 7.5)} fill='currentColor' />
        <path d={star(276, 32, 7.5)} fill='currentColor' />
        <rect x='39' y='16' width='222' height='32' rx='2' fill='currentColor' mask={`url(#${id}-band)`} />
      </g>
    </svg>
  );
}

export default SiteStamp;
