import React, { useMemo } from 'react';
// Styles: the landing's animations
import '@/styles/celebration.css';
// Components
import CelebrationOutline from './CelebrationOutline';
import LandingFlight from './LandingFlight';
import LandmarkModelImage from './LandmarkModelImage';
// Utils
import { countryOutline } from '@/utils/map/countryOutline';

// One cell, its layers on top of each other
const LAYER = 'col-start-1 row-start-1 grid h-full w-full min-h-0';
// The models' height for each unit of their size: a little bigger than the 4 they were on a
// phone, half as big again on a wide screen, where the picture is taller (24 Dec 2026, the
// user's wish: "making the models bigger where possible")
const MODEL_SCALE = '[--celebration-model:4.6] sideways:[--celebration-model:4.2] shortphone:[--celebration-model:4.2] lg:nophone:[--celebration-model:6.6]';
// Each model pops up this long after the one before it, the first once the plane has landed
const FIRST_MODEL_S = 2;
const MODEL_STEP_S = 0.15;

/**
 * A country's picture on the celebration screen when it's marked visited (24 Dec 2026, the
 * user's pick from the celebration lab, its 7): the plane lands on its outline, which waits in
 * the map's plain land colour (CelebrationOutline `pale`), and its own colour spreads out from
 * where it lands; then its little 3D models (`models`, the tallest first: up to three) pop up in
 * a row under it one after another, as tall as the screen allows. A place with no shape keeps
 * its poster, or the placeholder card, popping up as the plane lands. Decorative: the screen
 * names it.
 */
function CountryLandingPicture({ code, name, models }) {
  // Antarctica is drawn from above the pole; a place with no shape has no outline to wait in
  const shaped = useMemo(() => code === 'AQ' || Boolean(countryOutline(code)), [code]);
  return (
    <div
      className='relative grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] gap-1 lg:nophone:max-w-[27rem]'
      data-celebration-landing='country'
    >
      <div className='relative grid min-h-0 grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)] place-items-center'>
        {shaped ? (
          <div className={LAYER}>
            <CelebrationOutline code={code} name={name} pale still />
          </div>
        ) : null}
        <div className={`${LAYER} ${shaped ? 'celebration-flood' : 'celebration-pop-late'}`}>
          <CelebrationOutline code={code} name={name} still />
        </div>
        <LandingFlight />
      </div>
      {models.length ? (
        <div className={`relative grid grid-flow-col items-end justify-center gap-1 ${MODEL_SCALE}`} data-celebration-models=''>
          {models.map((model, i) => (
            <span key={model.id} className='celebration-pop-late grid' style={{ '--pop-delay': `${FIRST_MODEL_S + i * MODEL_STEP_S}s` }}>
              <LandmarkModelImage model={model} height={`calc(var(--celebration-model) * ${model.size}rem)`} />
            </span>
          ))}
        </div>
      ) : null}
    </div>
  );
}

export default CountryLandingPicture;
