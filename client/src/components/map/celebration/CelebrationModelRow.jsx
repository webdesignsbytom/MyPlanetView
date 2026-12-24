import React from 'react';
// Styles: the celebrations' animations
import '@/styles/celebration.css';
// Components
import LandmarkModelImage from './LandmarkModelImage';

// How tall the models stand: `--celebration-model` rem for each unit of a model's `size`. Bigger
// than before (24 Dec 2026, the user's wish: "making the models bigger where possible"): half as
// big again on a wide screen, a little bigger on a phone, drawn from their 320px pictures
const MODEL_SCALE = '[--celebration-model:4.6] sideways:[--celebration-model:4.2] shortphone:[--celebration-model:4.2] lg:nophone:[--celebration-model:6.6]';

/**
 * A country's little 3D models in a row under its outline (`models`, the tallest first: up to
 * three), each as tall as its `size` says, so the Eiffel Tower stands over the Mont-Saint-Michel
 * as on the map, popping up one after another: the first at `first` seconds, each next `step`
 * later (styles/celebration.css). A country marked visited (CountryLandingPicture) and a place
 * completed (CountryCompletePicture) show them. Decorative.
 */
function CelebrationModelRow({ models, first, step }) {
  if (!models.length) return null;
  return (
    <div className={`relative grid grid-flow-col items-end justify-center gap-1 ${MODEL_SCALE}`} data-celebration-models=''>
      {models.map((model, i) => (
        <span key={model.id} className='celebration-pop-late grid' style={{ '--pop-delay': `${Math.round((first + i * step) * 100) / 100}s` }}>
          <LandmarkModelImage model={model} height={`calc(var(--celebration-model) * ${model.size}rem)`} />
        </span>
      ))}
    </div>
  );
}

export default CelebrationModelRow;
