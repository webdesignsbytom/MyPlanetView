import React from 'react';
// Styles
import '@/styles/celebration.css';
// Components
import CelebrationRings from './CelebrationRings';
import LandmarkModelImage from './LandmarkModelImage';
import LandmarkPhotoPrint from './LandmarkPhotoPrint';
// Utils
import { CELEBRATION_TIMING } from '@/utils/map/celebrations';

// The pin: a teardrop with a hole, its point at the middle of the picture
const PIN_PATH = 'M20 50 C20 50 4 31 4 19 A16 16 0 1 1 36 19 C36 31 20 50 20 50 Z';

/**
 * A landmark stamped (25 Dec 2026, the user's pick from the celebration lab, its "Pinned", in place
 * of the plane landing: on a phone the landing's model ran under the pass, drawn at its full
 * 320 px in a 224 px picture, its height not held to it in an auto row). A gold map pin drops onto
 * the spot and bounces, gold rings go out from it (CelebrationRings), and the landmark springs up
 * out of the ground from its foot as the pin goes: its `model`, else the `landmark`'s photo
 * (`photoUrl`, the map's own, else Commons'). The model is held to the picture's box, its row a
 * set height. When each comes in: CELEBRATION_TIMING.landmark; how: styles/celebration.css.
 * Decorative: the screen names it.
 */
function LandmarkPinDrop({ model = null, landmark = null, photoUrl = null }) {
  return (
    <div className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center' data-celebration-landing='landmark'>
      {model ? (
        <div className='celebration-rise grid h-full min-h-0 w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center' data-celebration-rise=''>
          <LandmarkModelImage model={model} height={11} className='h-full! max-h-full max-w-full! object-contain' />
        </div>
      ) : landmark ? (
        <div className='celebration-rise relative grid h-full place-items-center' data-celebration-rise=''>
          {/* Smaller below lg (but a phone held upright), so the print and its credit fit the
              picture's box whole */}
          <LandmarkPhotoPrint slug={landmark.slug} photoUrl={photoUrl} pop={false} width='w-52 sideways:w-48 shortphone:w-44 nophone:w-48 lg:nophone:w-72' />
        </div>
      ) : null}
      <CelebrationRings at={CELEBRATION_TIMING.landmark.rings} />
      <svg
        viewBox='0 0 40 52'
        aria-hidden='true'
        className='celebration-pin pointer-events-none absolute left-1/2 top-1/2 w-12 -translate-x-1/2 -translate-y-full overflow-visible drop-shadow-lg lg:nophone:w-14'
        data-celebration-pin=''
      >
        <path d={PIN_PATH} className='fill-poster-gold-light stroke-atlas-deep' strokeWidth='3' strokeLinejoin='round' />
        <circle cx='20' cy='19' r='6' className='fill-atlas-deep' />
      </svg>
    </div>
  );
}

export default LandmarkPinDrop;
