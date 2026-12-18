import React, { useId } from 'react';
// Icons
import { FiPlus, FiUser, FiX } from 'react-icons/fi';
// Components
import TickLabel from './TickLabel';
import MapIconButton from '@/components/map/MapIconButton';
import TextInput from '@/components/ui/TextInput';
// Utils
import { MOMENT_PEOPLE_MAX, MOMENT_PERSON_MAX } from '@/utils/moments/momentKinds';
import { addPerson } from '@/utils/moments/peopleMet';

// A name's tag: the field's navy, a gold edge
const TAG = 'grid grid-flow-col items-center gap-1.5 rounded-md border border-atlas-gold bg-atlas-field py-0.5 ps-3 pe-1 text-sm text-atlas-cream';

/**
 * The people met there, in the tick form (18 Dec 2026, the user's design): "People met there"
 * with its person, one field with a round plus inside its right end (or Enter) to add the name
 * typed, then each name a tag with its own cross. `draft` is the name being typed, kept by the
 * form, so one typed but not added yet is saved with the rest. At most MOMENT_PEOPLE_MAX. The
 * people on the map itself are never asked for here (15 Dec 2026, the user's wish).
 */
function BucketTickPeople({ names, draft, onChange, onDraftChange }) {
  const uid = useId();
  const full = names.length >= MOMENT_PEOPLE_MAX;

  const add = () => {
    const next = addPerson(names, draft);
    if (next !== names) onChange(next);
    // Gone from the box once it's on the list (or was already)
    if (next !== names || draft.trim()) onDraftChange('');
  };

  return (
    <div className='grid content-start gap-2' data-people-met=''>
      <TickLabel icon={<FiUser />} htmlFor={`${uid}-name`}>
        People met there
      </TickLabel>
      <p id={`${uid}-hint`} className={full ? 'text-sm text-atlas-muted' : 'sr-only'}>
        {full ? 'That’s 20, the most one tick can have.' : 'Anyone you met who isn’t on this map: type a name, then add it.'}
      </p>
      {/* The field, then the round plus beside it (19 Dec 2026, the user's wish: outside the
          field, as the moment form's) */}
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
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
          <FiPlus aria-hidden='true' />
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
                <FiX aria-hidden='true' />
              </button>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

export default BucketTickPeople;
