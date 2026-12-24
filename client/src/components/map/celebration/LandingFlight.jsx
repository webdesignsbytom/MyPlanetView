import React, { useId } from 'react';
// Styles: the landing's animations
import '@/styles/celebration.css';
// Components
import { PLANE_ARROW_PATH } from '@/components/common/PlaneArrow';

// The flight: an arc of a circle 300 across round (-150, 259.8), from off the box's left to its
// middle, (0, 0). The plane's group turns about the arc's middle from -20° to 30° (celebration-fly),
// so the plane follows the arc nose first, as the trail is drawn behind it (celebration-trail-draw)
const ARC = 'M -252.6 -22.1 A 300 300 0 0 1 0 0';
const RING = 'celebration-ring absolute left-1/2 top-1/2 size-16 -translate-1/2 rounded-full border-2';

/**
 * The celebration's landing (24 Dec 2026, the user's pick from the celebration lab): the site's
 * plane (PlaneArrow's) flying in along a dashed gold flight path and landing in the middle of
 * its box at 1.6 s, shrinking onto the map, two gold rings going out from where it lands.
 * Laid over the picture (its box `relative`); decorative. With reduced motion only the flight
 * path shows (styles/celebration.css).
 */
function LandingFlight() {
  const maskId = useId();
  return (
    <>
      <span aria-hidden='true' className={`${RING} border-poster-gold-light`} />
      <span aria-hidden='true' className={`${RING} border-poster-cream`} style={{ '--ring-delay': '1.8s' }} />
      <svg
        aria-hidden='true'
        viewBox='-150 -60 300 120'
        className='pointer-events-none absolute inset-0 h-full w-full overflow-visible'
        data-celebration-flight=''
      >
        <defs>
          <mask id={maskId} maskUnits='userSpaceOnUse' x='-400' y='-300' width='800' height='600'>
            <path d={ARC} pathLength='1' fill='none' strokeWidth='8' className='celebration-trail-draw stroke-photo-white' />
          </mask>
        </defs>
        <path d={ARC} fill='none' mask={`url(#${maskId})`} strokeWidth='1.6' strokeDasharray='5 5' strokeLinecap='round' className='stroke-poster-gold-light' />
        <g transform='translate(-150 259.8)'>
          <g className='celebration-fly'>
            <g transform='translate(0 -300)'>
              <g className='celebration-plane' data-celebration-plane=''>
                {/* Gold with a navy edge, so it shows on the dimmed map and on a country alike */}
                <path d={PLANE_ARROW_PATH} transform='scale(1.7) translate(-11.65 -12)' strokeWidth='0.7' strokeLinejoin='round' className='fill-poster-gold-light stroke-atlas-deep' />
              </g>
            </g>
          </g>
        </g>
      </svg>
    </>
  );
}

export default LandingFlight;
