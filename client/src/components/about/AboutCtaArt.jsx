import React from 'react';
// Data
import { PLANE_ICON } from '@/utils/data/svgIcons';

/**
 * Gold mountains along the bottom of About's closing banner (17 Dec 2026, the user's design): a
 * far range faint, a near one stronger, snow on the highest peak. In the text's colour;
 * decorative.
 */
export function CtaMountains({ className = '' }) {
  return (
    <svg viewBox='0 0 300 140' aria-hidden='true' focusable='false' preserveAspectRatio='xMinYMax meet' className={className}>
      <defs>
        {/* Each range lit from above, fading into the banner at its foot */}
        <linearGradient id='about-cta-far' x1='0' y1='0' x2='0' y2='1'>
          <stop offset='0' stopColor='currentColor' stopOpacity='0.55' />
          <stop offset='1' stopColor='currentColor' stopOpacity='0.08' />
        </linearGradient>
        <linearGradient id='about-cta-near' x1='0' y1='0' x2='0' y2='1'>
          <stop offset='0' stopColor='currentColor' stopOpacity='0.9' />
          <stop offset='1' stopColor='currentColor' stopOpacity='0.2' />
        </linearGradient>
      </defs>
      <path d='M 0 140 L 0 96 L 38 70 L 64 92 L 112 38 L 150 86 L 182 62 L 236 140 Z' fill='url(#about-cta-far)' />
      <path d='M 0 140 L 0 118 L 52 66 L 80 90 L 128 30 L 172 96 L 198 78 L 270 140 Z' fill='url(#about-cta-near)' />
      <path d='M 128 30 L 115 47 L 123 44 L 129 51 L 135 43 L 142 49 Z' className='fill-(--atlas-cream)' />
      <path d='M 52 66 L 44 75 L 51 73 L 56 78 L 60 71 Z' className='fill-(--atlas-cream)' opacity='0.85' />
      <path d='M 0 118 L 52 66 L 80 90 L 128 30 L 172 96 L 198 78 L 270 140' fill='none' stroke='currentColor' strokeWidth='1.2' strokeLinejoin='round' />
    </svg>
  );
}

/**
 * A plane climbing away at the end of a dashed flight path, on the right of About's closing
 * banner (17 Dec 2026, the user's design). In the text's colour; decorative.
 */
export function CtaFlightPath({ className = '' }) {
  return (
    <svg viewBox='0 0 220 130' aria-hidden='true' focusable='false' className={className}>
      <path
        d='M 8 118 C 50 120 66 70 104 78 S 160 70 182 34'
        fill='none'
        stroke='currentColor'
        strokeWidth='2'
        strokeDasharray='5 7'
        strokeLinecap='round'
      />
      <g transform='rotate(-50 196 22)'>
        <svg x='176' y='4' width='40' height='36' viewBox={PLANE_ICON.viewBox} fill='currentColor'>
          {PLANE_ICON.paths.map((d) => (
            <path key={d} d={d} />
          ))}
        </svg>
      </g>
    </svg>
  );
}
