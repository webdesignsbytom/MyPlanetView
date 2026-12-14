import React from 'react';
// Components
import DesignOpacityField from './DesignOpacityField';
import ResetColourButton from './ResetColourButton';
import SavingSpinner from './SavingSpinner';
// Utils
import { splitOpacity, withOpacity } from '@/utils/map/mapDesign';

// The look of a colour picker in a map design's settings: the colour itself, its size as it
// always was, with no frame (14 Dec 2026, the user's wish: a gold frame round a navy box round
// the colour "looked stupid"; only the frame was to go). The browser's own swatch inside it
// loses its border and padding, in Chrome and Firefox alike.
export const COLOUR_INPUT =
  'h-9 w-12 cursor-pointer rounded-md border-0 bg-transparent p-0 ' +
  '[&::-webkit-color-swatch-wrapper]:p-0 [&::-webkit-color-swatch]:rounded-md [&::-webkit-color-swatch]:border-0 ' +
  '[&::-moz-color-swatch]:rounded-md [&::-moz-color-swatch]:border-0';

// One colour of a map design (the names, the grid; docs/API.md "Map designs"): the browser's
// own colour picker (it works with the keyboard and on phones), showing the style's own colour
// until one is chosen, and a reset button back to it (ResetColourButton).
// `alpha` (the strings' colour; 25 Nov 2026, the user's wish: a see-through string): the colour
// may carry an opacity ("#rrggbbaa", or "#rrggbb" while fully opaque), kept when the colour
// changes, with its "Opacity" slider (DesignOpacityField) on a row of its own under it, unless
// `opacityBelow` is false: then the caller puts the slider where it belongs (a two tone string's
// goes under its second colour: 25 Nov 2026, the user's wish).
// `saving`: its change is on its way, a small spinner by its name (SavingSpinner).
function DesignColourField({ id, label, value, usual, onChange, alpha = false, opacityBelow = true, saving = false }) {
  const { hex, opacity } = splitOpacity(value || usual);
  return (
    <div className='grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-2'>
      <span className='grid grid-cols-[minmax(0,auto)_auto] items-center justify-start gap-2'>
        <label htmlFor={id} className='text-sm font-medium'>
          {label}
        </label>
        <SavingSpinner saving={saving} />
      </span>
      <input
        id={id}
        type='color'
        value={hex}
        onChange={(e) => onChange(alpha ? withOpacity(e.target.value, opacity) : e.target.value)}
        className={COLOUR_INPUT}
      />
      <ResetColourButton name={label} disabled={!value} onClick={() => onChange(null)} />
      {alpha && opacityBelow ? (
        <div className='col-span-3 grid'>
          <DesignOpacityField id={id} label={label} value={value} usual={usual} onChange={onChange} />
        </div>
      ) : null}
    </div>
  );
}

export default DesignColourField;
