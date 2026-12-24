import React, { useMemo } from 'react';
// Styles: the celebrations' animations
import '@/styles/celebration.css';
// Components
import CelebrationModelRow from './CelebrationModelRow';
import CelebrationOutline from './CelebrationOutline';
import CelebrationRings from './CelebrationRings';
// Utils
import { countryOutline } from '@/utils/map/countryOutline';
import { CELEBRATION_TIMING } from '@/utils/map/celebrations';

// One cell, its layers on top of each other
const LAYER = 'col-start-1 row-start-1 grid h-full w-full min-h-0';
const FIRST_MODEL_S = 0.25;
const MODEL_STEP_S = 0.2;

/**
 * A place completed's picture on the celebration screen (24 Dec 2026, the user's wish: the same
 * style as a country's landing, its own move): its outline in its colour, its little 3D models
 * (`models`, the tallest first: up to three) popping up under it one after another, as big as a
 * country's, while the country fills with gold from its foot to the top, every landmark done,
 * then fades back to its colour as the rings go out from its middle (styles/celebration.css).
 * A place with no shape keeps its poster, or the placeholder card, popping up. Decorative: the
 * screen names it.
 */
function CountryCompletePicture({ code, name, models }) {
  // Antarctica is drawn from above the pole; a place with no shape has no outline to fill
  const shaped = useMemo(() => code === 'AQ' || Boolean(countryOutline(code)), [code]);
  return (
    <div
      className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] gap-1 lg:nophone:max-w-[27rem]'
      data-celebration-complete=''
    >
      <div className='relative grid min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center'>
        <div className={LAYER}>
          <CelebrationOutline code={code} name={name} still={shaped} />
        </div>
        {shaped ? (
          <div className={`${LAYER} celebration-gold-rise`}>
            <CelebrationOutline code={code} name={name} gold still />
          </div>
        ) : null}
        <CelebrationRings at={CELEBRATION_TIMING.complete.rings} />
      </div>
      <CelebrationModelRow models={models} first={FIRST_MODEL_S} step={MODEL_STEP_S} />
    </div>
  );
}

export default CountryCompletePicture;
