import React from 'react';
// Components
import StylePreviewImage from './StylePreviewImage';
// Utils
import { MAP_TYPES } from '@/utils/map/mapTypes';

const DESCRIPTIONS = {
  regular: 'Names and lines as you set them',
  detailed: 'Names and lines everywhere',
};

// my_planet's map types: Regular, or Detailed (every label and pin at every zoom). Each card is
// `relative` to keep its hidden radio inside it (see MapStylePicker).
function MapTypePicker({ value, onChange }) {
  return (
    <fieldset className='grid gap-2'>
      <legend className='pb-3 font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>Map type</legend>
      <div className='grid grid-cols-2 gap-2'>
        {MAP_TYPES.map((type) => (
          <label
            key={type.id}
            className={`relative grid cursor-pointer gap-1 overflow-hidden border-2 has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-colour6 ${
              value === type.id ? 'paper-aged border-poster-red text-poster-ink shadow-paper' : 'border-dashed border-poster-brown/60 bg-paper-cream'
            }`}
          >
            <input
              type='radio'
              name='map-type'
              value={type.id}
              checked={value === type.id}
              onChange={() => onChange(type.id)}
              className='sr-only'
            />
            <StylePreviewImage name={type.preview} />

            <span className='grid gap-0.5 px-2 pb-1.5'>
              <span className='font-travel text-base uppercase tracking-wide'>{type.label}</span>
              <span className='text-2xs opacity-80'>{DESCRIPTIONS[type.id]}</span>
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export default MapTypePicker;
