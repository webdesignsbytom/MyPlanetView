import React, { useId } from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';

// Drawn on a 240 × 240 grid round its centre
const C = 120;
// The words round the ring: along the top on a circle they stand on, along the foot on one
// they hang from, so both read upright
const TOP_R = 82;
const FOOT_R = 94;
const rad = (deg) => (deg * Math.PI) / 180;
const round = (n) => Math.round(n * 10) / 10;

// A five-pointed star, `r` its points' reach, round (x, y)
const star = (x, y, r) =>
  `M${Array.from({ length: 10 }, (_, i) => {
    const reach = i % 2 ? r * 0.42 : r;
    const deg = -90 + i * 36;
    return `${round(x + reach * Math.cos(rad(deg)))} ${round(y + reach * Math.sin(rad(deg)))}`;
  }).join('L')}Z`;

/**
 * The passport office's own stamp, on the back page under "How stamps work" (16 Dec 2026, the
 * user's wish: "a special My Planet View stamp"): a round rubber stamp, the site's name round
 * the top and "Passport office" round the foot, a globe, "Official" knocked out of a band of
 * ink across the middle, and stars. Always the same tilt, unlike the places' stamps; its ink
 * the passport's blue, or `ink` (the contact page's gold, in the room under its "Get in
 * touch" card, 16 Dec 2026, the user's wish). Decoration: the page says the same in words.
 */
function PassportOfficeStamp({ className = '', ink = 'text-colour7' }) {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  return (
    <svg
      viewBox='0 0 240 240'
      aria-hidden='true'
      focusable='false'
      data-passport-office-stamp=''
      className={`block h-auto w-full overflow-visible ${ink} ${className}`}
      style={{ transform: 'rotate(-8deg)' }}
    >
      <defs>
        <path id={`${id}-top`} d={`M${C - TOP_R} ${C}A${TOP_R} ${TOP_R} 0 0 1 ${C + TOP_R} ${C}`} />
        <path id={`${id}-foot`} d={`M${C - FOOT_R} ${C}A${FOOT_R} ${FOOT_R} 0 0 0 ${C + FOOT_R} ${C}`} />
        {/* "Official" cut out of the band, so the paper shows through it */}
        <mask id={`${id}-band`}>
          <rect width='240' height='240' fill='white' />
          <text x={C} y='127' fontSize='18' textAnchor='middle' letterSpacing='0.18em' fill='black' className='font-main font-bold'>
            OFFICIAL
          </text>
        </mask>
      </defs>
      <g className='opacity-90'>
        <g fill='none' stroke='currentColor'>
          <circle cx={C} cy={C} r='112' strokeWidth='5' />
          <circle cx={C} cy={C} r='104' strokeWidth='1.5' />
          <circle cx={C} cy={C} r='72' strokeWidth='1.5' />
          {/* The globe above the band: its rim, the equator, two parallels and the meridians */}
          <g strokeWidth='1.6'>
            <circle cx={C} cy='78' r='19' strokeWidth='2.2' />
            <path d='M101 78H139M104 68H136M104 88H136M120 59V97' />
            <ellipse cx={C} cy='78' rx='7.5' ry='19' />
            <ellipse cx={C} cy='78' rx='14' ry='19' />
          </g>
        </g>
        <g fill='currentColor' className='font-main font-semibold' letterSpacing='0.14em'>
          <text fontSize='17'>
            <textPath href={`#${id}-top`} startOffset='50%' textAnchor='middle'>
              {CompanyName.toUpperCase()}
            </textPath>
          </text>
          <text fontSize='15'>
            <textPath href={`#${id}-foot`} startOffset='50%' textAnchor='middle'>
              PASSPORT OFFICE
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

export default PassportOfficeStamp;
