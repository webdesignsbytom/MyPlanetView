import React, { useId } from 'react';
// Utils
import { STAMP_CENTRE as C, star } from '@/utils/layout/roundStamp';

// The words round the ring: along the top on a circle they stand on, along the foot on one
// they hang from, so both read upright
const TOP_R = 82;
const FOOT_R = 94;

/**
 * A round rubber stamp in one ink (the passport office's, 16 Dec 2026, and Vs mode's, 19 Dec
 * 2026, the user's wish: "a vs mode stamp like our company stamp on the contact page"): two rings
 * outside and one in, `top` round the top and `foot` round the foot (both in capitals), a star
 * either side between them, `emblem` (SVG drawn in currentColor, above the band, on the 240 grid
 * between y 50 and 100) over a band of ink with `band` knocked out of it, so the paper shows
 * through, and three stars under it, the middle one bigger. Always tilted the same, by `tilt`
 * degrees; its ink `ink` (a text colour class). Decoration: hidden from screen readers. Other
 * props (data-*) go on the <svg>.
 */
function RoundStamp({ top, foot, band, emblem = null, tilt = -8, ink = 'text-colour7', className = '', ...rest }) {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  return (
    <svg
      viewBox='0 0 240 240'
      aria-hidden='true'
      focusable='false'
      className={`block h-auto w-full overflow-visible ${ink} ${className}`}
      style={{ transform: `rotate(${tilt}deg)` }}
      {...rest}
    >
      <defs>
        <path id={`${id}-top`} d={`M${C - TOP_R} ${C}A${TOP_R} ${TOP_R} 0 0 1 ${C + TOP_R} ${C}`} />
        <path id={`${id}-foot`} d={`M${C - FOOT_R} ${C}A${FOOT_R} ${FOOT_R} 0 0 0 ${C + FOOT_R} ${C}`} />
        {/* The band's word cut out of it, so the paper shows through it */}
        <mask id={`${id}-band`}>
          <rect width='240' height='240' fill='white' />
          <text x={C} y='127' fontSize='18' textAnchor='middle' letterSpacing='0.18em' fill='black' className='font-main font-bold'>
            {band}
          </text>
        </mask>
      </defs>
      <g className='opacity-90'>
        <g fill='none' stroke='currentColor'>
          <circle cx={C} cy={C} r='112' strokeWidth='5' />
          <circle cx={C} cy={C} r='104' strokeWidth='1.5' />
          <circle cx={C} cy={C} r='72' strokeWidth='1.5' />
        </g>
        {emblem}
        <g fill='currentColor' className='font-main font-semibold' letterSpacing='0.14em'>
          <text fontSize='17'>
            <textPath href={`#${id}-top`} startOffset='50%' textAnchor='middle'>
              {top}
            </textPath>
          </text>
          <text fontSize='15'>
            <textPath href={`#${id}-foot`} startOffset='50%' textAnchor='middle'>
              {foot}
            </textPath>
          </text>
        </g>
        <g fill='currentColor'>
          {/* A star either side, between the words round the ring */}
          <path d={star(C - 88, C, 6)} />
          <path d={star(C + 88, C, 6)} />
          <rect x='44' y='104' width='152' height='32' rx='3' mask={`url(#${id}-band)`} />
          {/* Three stars under the band, the middle one bigger */}
          <path d={star(98, 160, 7)} />
          <path d={star(C, 158, 10)} />
          <path d={star(142, 160, 7)} />
        </g>
      </g>
    </svg>
  );
}

export default RoundStamp;
