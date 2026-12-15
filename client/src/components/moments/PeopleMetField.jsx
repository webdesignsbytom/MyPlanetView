import React, { useId } from 'react';
// Icons
import { FaPlus, FaTimes } from 'react-icons/fa';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import TextInput from '@/components/ui/TextInput';
// Utils
import { MOMENT_PEOPLE_MAX, MOMENT_PERSON_MAX } from '@/utils/moments/momentKinds';
import { addPerson } from '@/utils/moments/peopleMet';

// A name's tag, as the traveller chips' chosen ones (TripTravellerChips): the field's navy, a
// gold edge
const TAG = 'grid grid-flow-col items-center gap-1.5 rounded-md border border-atlas-gold bg-atlas-field py-0.5 ps-3 pe-1 text-sm text-atlas-cream';

/**
 * The people met there who aren't on the map (15 Dec 2026, the user's wish: "the 'with'
 * buttons should only be for adding extra people who you might of met on holiday. not one of
 * the map owners"): a name typed, then the plus (or Enter), each name a tag with its own cross
 * to take it off. `draft` is the name being typed, kept by the form, so one typed but not
 * added yet is saved with the rest (MomentForm). At most MOMENT_PEOPLE_MAX.
 */
function PeopleMetField({ names, draft, onChange, onDraftChange }) {
  const uid = useId();
  const full = names.length >= MOMENT_PEOPLE_MAX;

  const add = () => {
    const next = addPerson(names, draft);
    if (next !== names) onChange(next);
    // Gone from the box once it's on the list (or was already)
    if (next !== names || draft.trim()) onDraftChange('');
  };

  return (
    <fieldset className='grid gap-2' data-people-met=''>
      <legend className='font-travel text-base uppercase tracking-wide text-poster-brown'>People met there</legend>
      <p id={`${uid}-hint`} className='text-sm opacity-80'>
        {full ? 'That’s 20, the most one moment can have.' : 'Anyone you met who isn’t on this map: type a name, then add it.'}
      </p>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
        <label htmlFor={`${uid}-name`} className='sr-only'>
          Name of someone you met
        </label>
        <TextInput
          id={`${uid}-name`}
          value={draft}
          onChange={(e) => onDraftChange(e.target.value)}
          onKeyDown={(e) => {
            // Enter adds the name, never sends the whole form
            if (e.key !== 'Enter' || e.nativeEvent.isComposing) return;
            e.preventDefault();
            add();
          }}
          maxLength={MOMENT_PERSON_MAX}
          disabled={full}
          autoComplete='off'
          ariaDescribedBy={`${uid}-hint`}
        />
        <MapIconButton quiet label='Add this person' onClick={add} disabled={full || !draft.trim()} data-people-met-add=''>
          <FaPlus aria-hidden='true' />
        </MapIconButton>
      </div>
      {names.length ? (
        <ul className='grid grid-row-wrap gap-2' aria-label='People met there'>
          {names.map((name) => (
            <li key={name} className={TAG} data-person-met={name}>
              <span>{name}</span>
              <button
                type='button'
                onClick={() => onChange(names.filter((other) => other !== name))}
                aria-label={`Take ${name} off`}
                title={`Take ${name} off`}
                className='grid size-6 place-items-center rounded-full text-xs text-atlas-muted transition hover:bg-atlas-night/40 hover:text-atlas-cream'
              >
                <FaTimes aria-hidden='true' />
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </fieldset>
  );
}

export default PeopleMetField;
