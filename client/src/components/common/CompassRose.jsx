import React from 'react';

const at = (radius, angle) => `${(radius * Math.sin(angle)).toFixed(2)},${(-radius * Math.cos(angle)).toFixed(2)}`;

// One point of the rose as two halves, from the middle to `length`: one filled, one drawn
function pointHalves(length, shoulder, angle) {
  const tip = at(length, angle);
  return [`0,0 ${tip} ${at(shoulder, angle + Math.PI / 4)}`, `0,0 ${tip} ${at(shoulder, angle - Math.PI / 4)}`];
}

const CARDINAL = [0, 1, 2, 3].map((i) => pointHalves(44, 9, (i * Math.PI) / 2));
const DIAGONAL = [0, 1, 2, 3].map((i) => pointHalves(29, 6.5, Math.PI / 4 + (i * Math.PI) / 2));

/**
 * A compass rose in line art, in the text's colour (17 Dec 2026, the FAQ's design: its contact
 * card and closing banner): two rings, eight points, each half filled and half drawn. Decorative;
 * size it with its class.
 */
function CompassRose({ className = '' }) {
  return (
    <svg viewBox='-50 -50 100 100' aria-hidden='true' focusable='false' className={className}>
      <g fill='none' stroke='currentColor'>
        <circle r='47' strokeWidth='1.5' />
        <circle r='35' strokeWidth='0.75' strokeDasharray='2 2.5' />
        <circle r='4' strokeWidth='1.2' />
      </g>
      <g stroke='currentColor' strokeWidth='1' strokeLinejoin='round'>
        {[...DIAGONAL, ...CARDINAL].map(([filled, drawn]) => (
          <g key={filled}>
            <polygon points={filled} fill='currentColor' />
            <polygon points={drawn} fill='none' />
          </g>
        ))}
      </g>
    </svg>
  );
}

export default CompassRose;
