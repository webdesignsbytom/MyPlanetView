import React from 'react';
// Icons
import { FiCalendar } from 'react-icons/fi';
// Components
import { INPUT_SURFACE_CLASS } from '@/components/ui/TextInput';

// The browser's own date field, drawn as the user's design of the trip planner (19 Dec 2026): a
// calendar at its start, and while it's empty and not focused a word in the placeholder's colour
// ("Start date") in place of the browser's dd/mm/yyyy, which is hidden meanwhile. A press anywhere
// on it opens the browser's calendar (showPicker), so its own calendar button is put away where the
// browser lets us (Chrome, Edge, Safari; Firefox keeps its own); the keyboard still types the day.
const FIELD =
  'peer pl-9! [&::-webkit-calendar-picker-indicator]:hidden [&::-webkit-date-and-time-value]:text-left [&[data-empty]:not(:focus)]:text-transparent';

/**
 * A trip's day (`value` YYYY-MM-DD, or '' for none). FormField gives it its `id` and the
 * aria props; `placeholder` is the word shown while it's empty.
 */
function TripDateInput({ id, value, onChange, min, placeholder = '', ariaInvalid = false, ariaDescribedBy }) {
  const empty = !value;
  return (
    <div className='relative grid' data-trip-date=''>
      <input
        id={id}
        type='date'
        value={value}
        onChange={onChange}
        min={min}
        aria-invalid={ariaInvalid ? 'true' : 'false'}
        aria-describedby={ariaDescribedBy}
        data-empty={empty ? '' : undefined}
        onClick={(e) => {
          try {
            e.currentTarget.showPicker?.();
          } catch {
            // Not allowed here (a frame from another site): the field still takes the day typed
          }
        }}
        className={`${INPUT_SURFACE_CLASS} ${FIELD}`}
      />
      <FiCalendar aria-hidden='true' className='pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-atlas-gold' />
      {empty ? (
        // After the field, so it goes as the field takes the focus (peer-focus)
        <span
          aria-hidden='true'
          className='pointer-events-none absolute top-1/2 left-9 -translate-y-1/2 text-[var(--set-placeholder,color-mix(in_srgb,var(--atlas-cream)_55%,transparent))] peer-focus:hidden'
          data-trip-date-placeholder=''
        >
          {placeholder}
        </span>
      ) : null}
    </div>
  );
}

export default TripDateInput;
