import React from 'react';
// Components
import WavyPostmark from '@/components/common/WavyPostmark';
// Data
import { PLANE_ICON } from '@/utils/data/svgIcons';

/**
 * The travel statistics' first figure (18 Dec 2026, the user's design): the share of the
 * world's countries been to, inked as a passport postmark (`WavyPostmark`): "Travel passport"
 * over its top and "World coverage" under it, a plane, and the share large in the middle with
 * "12 of 226 countries" under it. The drawing is decorative; the words in the middle are a
 * definition list (`World coverage`), read as the other figures are.
 */
function WorldCoverageStamp({ share, countries, countriesInWorld }) {
  return (
    // Room under it before the first row (18 Dec 2026, the user's wish: the icons nearly touched
    // its ring), outside the box the words are placed in
    <div className='pb-4' data-world-coverage=''>
      <div className='relative mx-auto w-full max-w-[20rem] nophone:max-w-[23rem]'>
        <WavyPostmark top='TRAVEL PASSPORT' bottom='WORLD COVERAGE'>
          {/* A plane over the share, at the top of the inner ring */}
          <svg x='86' y='44' width='28' height='25' viewBox={PLANE_ICON.viewBox} fill='currentColor'>
            {PLANE_ICON.paths.map((d) => (
              <path key={d} d={d} />
            ))}
          </svg>
        </WavyPostmark>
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
