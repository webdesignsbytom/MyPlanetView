import React from 'react';
// Components
import RadioInput from '@/components/ui/RadioInput';
// Utils
import { LANDMARK_PIN_MODES } from '@/utils/map/mapSettings';
import { SETTINGS_HEADING } from './settings/settingsLook';

// When the map shows its landmark pins (17 Nov 2026, the user's wish: finer control of the
// dots): when zoomed in, always, only the landmarks stamped in the map's passport, or never.
// A group of radio buttons, one under another, headed as Settings' groups of switches are
// (18 Dec 2026, the user's design: Map overlays' right-hand column).
function LandmarkPinsPicker({ value, onChange }) {
  return (
    <fieldset className='grid gap-3' data-landmark-pins-picker=''>
      <legend className={`pb-2 ${SETTINGS_HEADING}`}>Landmark pins</legend>
      {LANDMARK_PIN_MODES.map((mode) => (
        <RadioInput
          key={mode.id}
          id={`landmark-pins-${mode.id}`}
          name='landmarkPins'
          value={mode.id}
          checked={value === mode.id}
          onChange={() => onChange(mode.id)}
          label={mode.label}
        />
      ))}
    </fieldset>
  );
}

export default LandmarkPinsPicker;
