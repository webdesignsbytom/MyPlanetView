import React from 'react';
// Components
import StylePreviewImage from './StylePreviewImage';
import { PICTURE_CARD, PICTURE_CARD_OFF, PICTURE_CARD_ON } from './MapStylePicker';
// Utils
import { MAP_TYPES } from '@/utils/map/mapTypes';
import { SETTINGS_SUBHEADING } from './settings/settingsLook';

const DESCRIPTIONS = {
  regular: 'Names and lines as you set them',
  detailed: 'Names and lines everywhere',
};

// my_planet's map types: Regular, or Detailed (every label and pin at every zoom), under the map
// styles: each card its picture on the left and its name and what it shows beside it (18 Dec
// 2026, the user's design). Each card is `relative` to keep its hidden radio inside it (see
// MapStylePicker).
function MapTypePicker({ value, onChange }) {
  return (
    <fieldset className='grid gap-3' data-map-type-picker=''>
      <legend className={`pb-1 ${SETTINGS_SUBHEADING}`}>Map type</legend>
      <div className='grid gap-3 sm:grid-cols-2'>
        {MAP_TYPES.map((type) => (
          <label
            key={type.id}
            className={`${PICTURE_CARD} grid-cols-[42%_minmax(0,1fr)] items-center ${value === type.id ? PICTURE_CARD_ON : PICTURE_CARD_OFF}`}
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
            <span className='grid gap-0.5 px-3 py-1.5'>
              <span className='text-base leading-snug'>{type.label}</span>
              <span className='text-xs text-atlas-muted'>{DESCRIPTIONS[type.id]}</span>
            </span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

export default MapTypePicker;
