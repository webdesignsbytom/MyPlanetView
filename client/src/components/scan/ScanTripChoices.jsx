import React, { useId } from 'react';
// Components
import CheckboxInput from '@/components/ui/CheckboxInput';
// Utils
import { count } from '@/utils/scan/scanWords';
import { formatDayRange } from '@/utils/functions/dates';
import { tripDatesOf } from '@/utils/trips/tripDates';

/**
 * The photo scan's trips (15 Dec 2026, the user's wish: photos uploaded after a trip sorted
 * under it by their dates): the map's trips the photos were taken on, ticked to start with, and
 * runs of photos away from home that look like trips of their own, offered as new ones (not
 * ticked). `tripPlan` from utils/scan/scanTrips.js; `chosen` the keys ticked.
 */
function ScanTripChoices({ tripPlan, chosen, onToggle }) {
  const uid = useId();
  if (!tripPlan.existing.length && !tripPlan.suggested.length) return null;
  return (
    <fieldset className='grid gap-3' data-scan-trips=''>
      <legend className='pb-2 font-medium'>Your trips</legend>
      {tripPlan.existing.length ? (
        <ul className='grid gap-2'>
          {tripPlan.existing.map((choice) => (
            <li key={choice.key} data-scan-trip={choice.key}>
              <CheckboxInput
                id={`${uid}-${choice.key}`}
                checked={chosen.has(choice.key)}
                onChange={() => onToggle(choice.key)}
                label={
                  <span className='grid'>
                    <span className='font-medium'>
                      Put {count(choice.photos.length, 'photo')} on {choice.trip.title}
                    </span>
                    <span className='text-sm opacity-80'>Taken {tripDatesOf(choice.trip) || 'on that trip'}</span>
                  </span>
                }
              />
            </li>
          ))}
        </ul>
      ) : null}
      {tripPlan.suggested.length ? (
        <div className='grid gap-2'>
          <p className='text-sm'>These photos look like trips you haven’t added yet. Tick one to make it a trip, with its photos on it.</p>
          <ul className='grid gap-2'>
            {tripPlan.suggested.map((choice) => (
              <li key={choice.key} data-scan-new-trip={choice.from}>
                <CheckboxInput
                  id={`${uid}-${choice.key}`}
                  checked={chosen.has(choice.key)}
                  onChange={() => onToggle(choice.key)}
                  label={
                    <span className='grid'>
                      <span className='font-medium'>Make a trip: {choice.title}</span>
                      <span className='text-sm opacity-80'>
                        {formatDayRange(choice.from, choice.to)}, {count(choice.photos.length, 'photo')}
                      </span>
                    </span>
                  }
                />
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      <p className='text-sm opacity-80'>The rest go in on no trip. You can change a photo’s trip later.</p>
    </fieldset>
  );
}

export default ScanTripChoices;
