import React from 'react';
// Data
import { PLANE_ICON } from '@/utils/data/svgIcons';

// The ring's middle in the drawing's units (its box is -70 to 270 across, 0 to 200 down, so the
// ring is in the middle and its cancellation waves have room either side)
const MIDDLE = 100;
// The outer ring's outside edge (its radius, 94, and half its line, 1.5), and the gap a wave leaves
const RING_EDGE = 95.5;
const WAVE_GAP = 2;
// Four wavy cancellation lines on the ring's right, each starting at the ring's edge where it
// meets it and running off (18 Dec 2026, the user's wish); drawn again mirrored on the left
const WAVES = [78, 92, 106, 120].map((y) => {
  const start = MIDDLE + Math.sqrt(RING_EDGE ** 2 - (y - MIDDLE) ** 2) + WAVE_GAP;
  return `M ${start.toFixed(2)} ${y} q 5.5 -5 11 0 t 11 0 t 11 0 t 11 0 t 11 0 t 11 0`;
});

/**
 * The travel statistics' first figure (18 Dec 2026, the user's design): the share of the
 * world's countries been to, inked as a passport postmark. A double ring with "Travel passport"
 * over its top and "World coverage" under it, a dot either side, a plane, and four wavy lines
 * running off either side from its edge; the share large in the middle and "12 of 226 countries" under it. The drawing is
 * decorative; the words in the middle are a definition list (`World coverage`), read as the other
 * figures are.
 */
function WorldCoverageStamp({ share, countries, countriesInWorld }) {
  return (
    // Room under it before the first row (18 Dec 2026, the user's wish: the icons nearly touched
    // its ring), outside the box the words are placed in
    <div className='pb-4' data-world-coverage=''>
      <div className='relative mx-auto w-full max-w-[20rem] nophone:max-w-[23rem]'>
        <svg viewBox='-70 0 340 200' aria-hidden='true' focusable='false' className='block w-full text-atlas-gold'>
          <defs>
            {/* The words' baselines: over the top, letters standing out; under the bottom, upright */}
            <path id='world-coverage-top' d={`M 30 ${MIDDLE} A 70 70 0 0 1 170 ${MIDDLE}`} />
            <path id='world-coverage-bottom' d={`M 18 ${MIDDLE} A 82 82 0 0 0 182 ${MIDDLE}`} />
          </defs>
          <g fill='none' stroke='currentColor'>
            <circle cx={MIDDLE} cy={MIDDLE} r='94' strokeWidth='3' />
            <circle cx={MIDDLE} cy={MIDDLE} r='89' strokeWidth='1' />
            <circle cx={MIDDLE} cy={MIDDLE} r='64' strokeWidth='1.5' />
            <circle cx={MIDDLE} cy={MIDDLE} r='60' strokeWidth='0.75' strokeDasharray='2 2.5' />
            {/* The waves on the right, then the same on the left, turned over the ring's middle */}
            {[null, `translate(${2 * MIDDLE} 0) scale(-1 1)`].map((flip) => (
              <g key={flip || 'right'} transform={flip || undefined} strokeWidth='1.75' strokeLinecap='round' opacity='0.7' data-stamp-waves=''>
                {WAVES.map((d) => (
                  <path key={d} d={d} />
                ))}
              </g>
            ))}
          </g>
          <g fill='currentColor' className='font-atlas' fontSize='13' fontWeight='700' letterSpacing='2.2'>
            <text>
              <textPath href='#world-coverage-top' startOffset='50%' textAnchor='middle'>
                TRAVEL PASSPORT
              </textPath>
            </text>
            <text>
              <textPath href='#world-coverage-bottom' startOffset='50%' textAnchor='middle'>
                WORLD COVERAGE
              </textPath>
            </text>
            {/* A dot either side, between the words */}
            <circle cx={MIDDLE - 76.5} cy={MIDDLE} r='2.6' />
            <circle cx={MIDDLE + 76.5} cy={MIDDLE} r='2.6' />
          </g>
          {/* A plane over the share, at the top of the inner ring */}
          <svg x='86' y='44' width='28' height='25' viewBox={PLANE_ICON.viewBox} fill='currentColor'>
            {PLANE_ICON.paths.map((d) => (
              <path key={d} d={d} />
            ))}
          </svg>
        </svg>
        {/* The words, over the inner ring below the plane: 36% of the box across (the inner
            ring's 128 units of 340), from 34% down to 80% */}
        <dl className='absolute left-1/2 top-[34%] grid h-[46%] w-[36%] -translate-x-1/2 place-content-center text-center'>
          <div className='grid justify-items-center gap-1'>
            <dt className='sr-only'>World coverage</dt>
            <dd className='text-[length:clamp(1.5rem,7.6vw,1.875rem)] font-bold leading-none text-colour6 nophone:text-4xl'>{share}</dd>
            <dd className='text-[length:clamp(0.6875rem,3.4vw,0.875rem)] font-semibold leading-tight text-colour4'>
              {countries} of {countriesInWorld} <span className='block'>countries</span>
            </dd>
          </div>
        </dl>
      </div>
    </div>
  );
}

export default WorldCoverageStamp;
