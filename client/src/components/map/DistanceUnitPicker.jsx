import React from 'react';
// Components
import RadioInput from '@/components/ui/RadioInput';
// Utils
import { DISTANCE_CHOICES } from '@/utils/map/distanceUnits';
import { SETTINGS_HEADING } from './settings/settingsLook';

// How the statistics and the flight log write distances: kilometres or miles (25 Nov 2026, the
// user's wish: just the two). `value` is the unit in use (distanceUnitFor), so until the viewer
// chooses, the one the map's home gives is ticked: miles in the United States and the UK,
// kilometres elsewhere. The other unit is always beside it. A group of radio buttons side by side
// on one row (19 Dec 2026, the user's wish: "miles and kilometres can be on the same row"), headed
// as Settings' groups of switches are (18 Dec 2026, the user's design: under the landmark pins, in
// Map overlays).
function DistanceUnitPicker({ value, onChange }) {
  return (
    <fieldset className='grid gap-3' data-distance-units=''>
      <legend className={`pb-2 ${SETTINGS_HEADING}`}>Distances</legend>
      <div className='grid grid-flow-col justify-start gap-x-10' data-distance-choices=''>
        {DISTANCE_CHOICES.map((unit) => (
          <RadioInput
            key={unit.id}
            id={`distance-unit-${unit.id}`}
            name='distanceUnit'
            value={unit.id}
            checked={value === unit.id}
            onChange={() => onChange(unit.id)}
            label={unit.label}
          />
        ))}
      </div>
    </fieldset>
  );
}

export default DistanceUnitPicker;
