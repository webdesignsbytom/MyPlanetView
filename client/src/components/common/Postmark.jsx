import React from 'react';
// Data
import { PLANE_ICON } from '@/utils/data/svgIcons';

// Its wavy cancellation lines, running off to the right of the ring
const WAVES = [70, 88, 106, 124].map((y) => `M 186 ${y} q 7.5 -7 15 0 t 15 0 t 15 0 t 15 0 t 15 0 t 15 0 t 15 0`);

// What's in the middle: a plane climbing, or mountains under a sun
const MIDDLES = {
  plane: (
    <g transform='rotate(-35 100 100)'>
      <svg x='72' y='75' width='56' height='50' viewBox={PLANE_ICON.viewBox} fill='currentColor'>
        {PLANE_ICON.paths.map((d) => (
          <path key={d} d={d} />
        ))}
      </svg>
    </g>
  ),
  mountains: (
    <g fill='currentColor'>
      <path d='M 66 124 L 89 86 L 98 99 L 111 76 L 136 124 Z' />
      <circle cx='80' cy='80' r='6' />
    </g>
  ),
};

/**
 * A postmark on a page's hero prints (the FAQ's "Travel guide", 17 Dec 2026, the user's design;
 * About's "Travel stories" and "My Planet View" the same day): a double ring with `top` over its
 * top and `bottom` under it, a star either side, a plane or mountains in the middle (`middle`),
 * and with `waves` wavy lines running off to its right. Its ink is its class's colour
 * (styles/prints.css .postmark-red, .postmark-brown). `id` names its two word paths, unique on
 * the page. Decorative, inside a hero's hidden prints; anything else given (a data-* mark) goes
 * on the drawing.
 */
function Postmark({ id, top, bottom, middle = 'plane', waves = false, className = '', ...rest }) {
  // A long word over the top is set smaller, so it stays on its arc
  const size = top.length > 7 ? 19 : 23;
  return (
    <svg viewBox={waves ? '0 0 300 200' : '0 0 200 200'} focusable='false' className={className} {...rest}>
      <defs>
        {/* The words' baselines: over the top, letters standing out; under the bottom, upright */}
        <path id={`${id}-top`} d='M 41 100 A 59 59 0 0 1 159 100' />
        <path id={`${id}-bottom`} d='M 28 100 A 72 72 0 0 0 172 100' />
      </defs>
      <g fill='none' stroke='currentColor' strokeLinecap='round'>
        <circle cx='100' cy='100' r='84' strokeWidth='5' />
        <circle cx='100' cy='100' r='50' strokeWidth='2.5' />
        {waves
          ? WAVES.map((d) => (
              <path key={d} d={d} strokeWidth='3.5' />
            ))
          : null}
      </g>
      <g fill='currentColor' className='font-atlas' fontSize={size} fontWeight='700' letterSpacing={size > 20 ? 5 : 3.5}>
        <text>
          <textPath href={`#${id}-top`} startOffset='50%' textAnchor='middle'>
            {top}
          </textPath>
        </text>
        <text>
          <textPath href={`#${id}-bottom`} startOffset='50%' textAnchor='middle'>
            {bottom}
          </textPath>
        </text>
      </g>
      {/* A star either side, between the words */}
      <g fill='currentColor'>
        <path d={star(33, 100, 7)} />
        <path d={star(167, 100, 7)} />
      </g>
      {MIDDLES[middle] || MIDDLES.plane}
    </svg>
  );
}

// A five-pointed star's outline, centred on (x, y), `r` from its middle to a point
function star(x, y, r) {
  const points = Array.from({ length: 10 }, (_, i) => {
    const angle = -Math.PI / 2 + (i * Math.PI) / 5;
    const radius = i % 2 ? r * 0.42 : r;
    return `${(x + radius * Math.cos(angle)).toFixed(2)} ${(y + radius * Math.sin(angle)).toFixed(2)}`;
  });
  return `M ${points.join(' L ')} Z`;
}

export default Postmark;
