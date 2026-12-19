import React from 'react';
// Data
import { PLANE_ICON, SHIP_ICON, TRAIN_ICON } from '@/utils/data/svgIcons';

// Its wavy cancellation lines, running off to the right of the ring, or to its left
const WAVE_ROWS = [70, 88, 106, 124];
const WAVES = {
  right: WAVE_ROWS.map((y) => `M 186 ${y} q 7.5 -7 15 0 t 15 0 t 15 0 t 15 0 t 15 0 t 15 0 t 15 0`),
  left: WAVE_ROWS.map((y) => `M 14 ${y} q -7.5 -7 -15 0 t -15 0 t -15 0 t -15 0 t -15 0 t -15 0 t -15 0`),
};
// The drawing's box: the ring alone, or with its lines on one side
const VIEW_BOXES = { none: '0 0 200 200', right: '0 0 300 200', left: '-100 0 300 200' };

// An icon drawn upright in the ring's middle, `width` by `height`, round 100, 100
const upright = (icon, width, height) => (
  <svg x={100 - width / 2} y={100 - height / 2} width={width} height={height} viewBox={icon.viewBox} fill='currentColor'>
    {icon.paths.map((d) => (
      <path key={d} d={d} />
    ))}
  </svg>
);

// What's in the middle: a plane climbing, mountains under a sun, a ship on the waves or a train
// (the last two 20 Dec 2026, the user's wish)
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
  ship: upright(SHIP_ICON, 58, 46),
  train: upright(TRAIN_ICON, 40, 46),
};

/**
 * A postmark on a page's hero prints (the FAQ's "Travel guide", 17 Dec 2026, the user's design;
 * About's "Travel stories" and "My Planet View" the same day): a double ring with `top` over its
 * top and `bottom` under it, a star either side, a plane, mountains, a ship or a train in the
 * middle (`middle`: 'plane', 'mountains', 'ship', 'train'),
 * and with `waves` wavy lines running off to its right (`waves` true or 'right') or its left
 * ('left'). With no words (the slideshow's end card, 19 Dec 2026, the user's design) the rings
 * sit close and the middle is drawn half as big again. `middle` may be a drawing of its own,
 * made for the ring's middle (about 64 across, round 100, 100). Its ink is its class's colour
 * (styles/prints.css .postmark-red, .postmark-brown). `id` names its two word paths, unique on
 * the page. Decorative, inside a hero's hidden prints; anything else given (a data-* mark) goes
 * on the drawing.
 */
function Postmark({ id, top = '', bottom = '', middle = 'plane', waves = false, className = '', ...rest }) {
  const side = waves === 'left' ? 'left' : waves ? 'right' : 'none';
  const worded = Boolean(top || bottom);
  // A long word over the top is set smaller, so it stays on its arc
  const size = top.length > 7 ? 19 : 23;
  const drawing = typeof middle === 'string' ? MIDDLES[middle] || MIDDLES.plane : middle;
  return (
    <svg viewBox={VIEW_BOXES[side]} focusable='false' className={className} {...rest}>
      {worded ? (
        <defs>
          {/* The words' baselines: over the top, letters standing out; under the bottom, upright */}
          <path id={`${id}-top`} d='M 41 100 A 59 59 0 0 1 159 100' />
          <path id={`${id}-bottom`} d='M 28 100 A 72 72 0 0 0 172 100' />
        </defs>
      ) : null}
      <g fill='none' stroke='currentColor' strokeLinecap='round'>
        <circle cx='100' cy='100' r='84' strokeWidth='5' />
        <circle cx='100' cy='100' r={worded ? 50 : 72} strokeWidth='2.5' />
        {side === 'none'
          ? null
          : WAVES[side].map((d) => (
              <path key={d} d={d} strokeWidth='3.5' />
            ))}
      </g>
      {worded ? (
        <>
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
          {drawing}
        </>
      ) : (
        <g transform='translate(100 100) scale(1.5) translate(-100 -100)'>{drawing}</g>
      )}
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
