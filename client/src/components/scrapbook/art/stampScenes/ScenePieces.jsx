import React from 'react';
import { H, W } from './sceneShapes';

// The pieces several postage stamp scenes share (art/StampScene.jsx), in the scene's tones
// (styles/scrapbook.css .scrap-postage-scene: s-0 darkest to s-hi palest, s-gold).

/** The sky over the whole scene: from tone `top` down to `bottom`. `id` its gradient's, unique. */
export function Sky({ id, top = '3', bottom = '5' }) {
  return (
    <>
      <defs>
        <linearGradient id={id} x1='0' y1='0' x2='0' y2='1'>
          <stop offset='0' className={`s-stop-${top}`} />
          <stop offset='1' className={`s-stop-${bottom}`} />
        </linearGradient>
      </defs>
      <rect width={W} height={H} fill={`url(#${id})`} />
    </>
  );
}

/** A cloud with its foot at (x, y), `s` its size. */
export function Cloud({ x, y, s = 1, tone = 's-hi' }) {
  return (
    <g className={tone}>
      <circle cx={x} cy={y} r={2.2 * s} />
      <circle cx={x + 3.2 * s} cy={y - 1.3 * s} r={3 * s} />
      <circle cx={x + 6.2 * s} cy={y} r={2.2 * s} />
      <rect x={x - 1.5 * s} y={y} width={9.2 * s} height={2.2 * s} rx={1.1 * s} />
    </g>
  );
}

/** A camel walking right, its feet on (x, y). */
export function Camel({ x, y, s = 1 }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <g className='s-0'>
        <ellipse cx='0' cy='-3.2' rx='2.6' ry='1.3' />
        <ellipse cx='-0.4' cy='-4.3' rx='1.4' ry='1.1' />
        <path d='M1.8 -3.8 L3.2 -6.2 L4.6 -6.2 L4.6 -5.4 L3.7 -5.4 L2.6 -3 Z' />
      </g>
      <path className='s-line-0' strokeWidth='0.45' d='M-1.8 -2.2 V0 M-1 -2.2 V0 M1.1 -2.2 V0 M1.9 -2.2 V0 M-2.6 -3.4 L-3.2 -2' />
    </g>
  );
}

/** A five-petalled blossom at (x, y), `s` its size. */
export function Blossom({ x, y, s = 1, tone = 's-hi' }) {
  return (
    <g>
      <g className={tone}>
        {[0, 72, 144, 216, 288].map((angle) => (
          <circle key={angle} cx={x + 1.2 * s * Math.cos(((angle - 90) * Math.PI) / 180)} cy={y + 1.2 * s * Math.sin(((angle - 90) * Math.PI) / 180)} r={0.95 * s} />
        ))}
      </g>
      <circle cx={x} cy={y} r={0.6 * s} className='s-gold' />
    </g>
  );
}

/** A sunflower's head at (x, y), `r` its petals' reach. */
export function Sunflower({ x, y, r }) {
  return (
    <g>
      <g className='s-gold-dark'>
        {Array.from({ length: 12 }, (_, i) => (
          <ellipse key={i} cx={x} cy={y - r * 0.82} rx={r * 0.24} ry={r * 0.5} transform={`rotate(${i * 30 + 15} ${x} ${y})`} />
        ))}
      </g>
      <g className='s-gold'>
        {Array.from({ length: 12 }, (_, i) => (
          <ellipse key={i} cx={x} cy={y - r * 0.85} rx={r * 0.26} ry={r * 0.52} transform={`rotate(${i * 30} ${x} ${y})`} />
        ))}
      </g>
      <circle cx={x} cy={y} r={r * 0.5} className='s-0' />
      <circle cx={x} cy={y} r={r * 0.3} className='s-1' />
    </g>
  );
}
