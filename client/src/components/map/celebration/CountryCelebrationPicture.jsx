import React from 'react';
// Components
import CelebrationOutline from './CelebrationOutline';
import LandmarkModelImage from './LandmarkModelImage';

/**
 * A country's picture on the celebration screen: its outline as the map draws it
 * (CelebrationOutline), above its little 3D models (`models`, the tallest first: up to three)
 * standing in a row, each as tall as its `size` says, so the Eiffel Tower stands over the
 * Mont-Saint-Michel as on the map (24 Nov 2026, the user's wish: the outline above the models;
 * it was the travel poster behind them). A place with no shape keeps its poster, or the
 * placeholder card. Decorative: the screen names it.
 */
function CountryCelebrationPicture({ code, name, models }) {
  return (
    <div className='grid h-full w-full grid-cols-[minmax(0,1fr)] grid-rows-[minmax(0,1fr)_auto] place-items-center gap-1'>
      <CelebrationOutline code={code} name={name} />
      {models.length ? (
        <div className='grid grid-flow-col items-end justify-center gap-1 motion-safe:animate-model-pop'>
          {models.map((model) => (
            <LandmarkModelImage key={model.id} model={model} height={Math.round(4 * model.size * 10) / 10} />
          ))}
        </div>
      ) : null}
    </div>
  );
}

export default CountryCelebrationPicture;
