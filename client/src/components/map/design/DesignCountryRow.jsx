import React, { memo } from 'react';
// Components
import ResetColourButton from './ResetColourButton';
import { COLOUR_INPUT } from './DesignColourField';

// One place in a map design's country colours: its name, its colour (the style's own until
// one is chosen) and a reset button back to it. Memoised: a colour picker's every move
// re-renders only its own row.
function DesignCountryRow({ code, name, colour, usual, onChange }) {
  return (
    <li className='grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-2 py-1' data-design-place={code}>
      <span className='text-sm'>{name}</span>
      <input
        type='color'
        aria-label={`Colour of ${name}`}
        value={colour || usual}
        onChange={(e) => onChange(code, e.target.value)}
        className={COLOUR_INPUT}
      />
      <ResetColourButton name={name} disabled={!colour} onClick={() => onChange(code, null)} />
    </li>
  );
}

export default memo(DesignCountryRow);
