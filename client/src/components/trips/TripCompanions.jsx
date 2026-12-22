import React, { useEffect, useId, useRef, useState } from 'react';
// Icons
import { FaPlus, FaTimes } from 'react-icons/fa';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import TextInput from '@/components/ui/TextInput';
// Utils
import { MOMENT_PEOPLE_MAX, MOMENT_PERSON_MAX } from '@/utils/moments/momentKinds';
import { addPerson } from '@/utils/moments/peopleMet';

// A name's tag, as the traveller chips' chosen ones (TripTravellerChips) and a moment's people met
// (PeopleMetField): the field's navy, a gold edge; with room for its cross while it can be taken off
const TAG = 'grid grid-flow-col items-center gap-1.5 rounded-md border border-atlas-gold bg-atlas-field py-1 text-sm text-atlas-cream pointer-coarse:py-2';

/**
 * The people who came along on a trip who aren't on its map (21 Dec 2026, the user's wish: "a plus
 * icon to add more people to a trip"): names as typed, as a moment's people met (the trip's
 * `companions`, docs/API.md "Trips"), each a tag after the map's travellers. Read only (a viewer,
 * a share link) without `onChange`. For an editor each tag has a cross to take it off, and while
 * `adding` (the "Who went" heading's round plus, TripHeader) a box to type a name in, then its
 * plus or Enter; it stays open for the next. `onChange(names)` saves the whole list and resolves
 * once saved; `saving` while it does. At most MOMENT_PEOPLE_MAX.
 */
export function CompanionTags({ names = [], onChange, saving = false }) {
  if (!names.length) return null;
  return names.map((name) => (
    <span key={name} className={`${TAG} ${onChange ? 'ps-3 pe-1' : 'px-3'}`} data-trip-companion={name}>
      <span>{name}</span>
      {onChange ? (
        <button
          type='button'
          disabled={saving}
          onClick={() => onChange(names.filter((other) => other !== name))}
          aria-label={`Take ${name} off the trip`}
          title={`Take ${name} off the trip`}
          className='grid size-6 place-items-center rounded-full text-xs text-atlas-muted transition hover:bg-atlas-night/40 hover:text-atlas-cream disabled:opacity-50'
          data-trip-companion-remove=''
        >
          <FaTimes aria-hidden='true' />
        </button>
      ) : null}
    </span>
  ));
}

function TripCompanionField({ id, names, onChange, saving = false }) {
  const uid = useId();
  const [draft, setDraft] = useState('');
  const inputRef = useRef(null);
  const full = names.length >= MOMENT_PEOPLE_MAX;

  // Opened by the plus: straight into the box
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const add = async () => {
    const next = addPerson(names, draft);
    if (next === names) {
      // Empty, or there already: nothing to save
      if (draft.trim()) setDraft('');
      return;
    }
    const saved = await onChange(next);
    if (saved !== false) {
      setDraft('');
      inputRef.current?.focus();
    }
  };

  return (
    <div id={id} className='grid gap-2' data-trip-companion-field=''>
      <label htmlFor={`${uid}-name`} className='text-sm text-atlas-cream'>
        Someone who came along
      </label>
      <p id={`${uid}-hint`} className='text-sm text-atlas-muted'>
        {full ? 'That’s 20, the most one trip can have.' : 'Anyone who isn’t on this map: type a name, then add it.'}
      </p>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
        <TextInput
          id={`${uid}-name`}
          refProp={inputRef}
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key !== 'Enter' || e.nativeEvent.isComposing) return;
            e.preventDefault();
            if (!saving) add();
          }}
          maxLength={MOMENT_PERSON_MAX}
          disabled={full}
          autoComplete='off'
          ariaDescribedBy={`${uid}-hint`}
        />
        <MapIconButton quiet label='Add this person' onClick={add} disabled={full || saving || !draft.trim()} data-trip-companion-add=''>
          <FaPlus aria-hidden='true' />
        </MapIconButton>
      </div>
    </div>
  );
}

export default TripCompanionField;
