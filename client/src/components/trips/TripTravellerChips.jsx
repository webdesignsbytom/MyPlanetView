import React from 'react';
import { FaCheck, FaPlus } from 'react-icons/fa';

// A tag in the atlas look, as the form's own fields (9 Dec 2026, the user's reports: the square
// paper tag with its shadow was the old look's, and a gold-filled pill an ugly gold button):
// rounded-md corners, a 1px edge. 40px tall on touch screens. The atlas's own tokens, as every
// page showing them is an atlas page.
const TAG = 'grid grid-flow-col items-center gap-1.5 rounded-md border px-3 py-1 text-sm transition pointer-coarse:py-2';

// Who went (or is going): one toggle tag per traveller on the map. A chosen traveller's is a
// field (its navy fill, a gold edge) with a gold tick; the others are see-through with a faint
// edge and a plus, waiting to be picked. Read-only when `onChange` is missing: only the chosen
// travellers' tags show, as fields with no mark. `legend` names the group (a moment's form:
// "Who it’s about"). `inline` puts the name of the group and its tags on one row (the trip's
// header; 15 Dec 2026, the user's wish), the legend then read out alone. `legendClassName` (the
// bucket list's tick form, 18 Dec 2026, the user's design: its headings with an icon) draws the
// legend another way. `children` go after the tags in their row: the trip page's people who came
// along who aren't on the map (TripCompanions' CompanionTags; 21 Dec 2026).
const LEGEND = 'font-travel text-base uppercase tracking-wide text-poster-brown';

function TripTravellerChips({
  travellers,
  selectedIds,
  onChange,
  disabled = false,
  legend = 'Who’s going',
  inline = false,
  legendClassName = LEGEND,
  children = null,
}) {
  if (!travellers?.length && !children) return null;
  const toggle = (id) =>
    onChange(selectedIds.includes(id) ? selectedIds.filter((x) => x !== id) : [...selectedIds, id]);

  return (
    <fieldset className={inline ? 'grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3' : 'grid gap-2'} data-traveller-chips=''>
      <legend className={inline ? 'sr-only' : legendClassName}>{legend}</legend>
      {inline ? (
        <span aria-hidden='true' className='font-travel text-sm uppercase tracking-wide text-poster-brown' data-traveller-chips-label=''>
          {legend}
        </span>
      ) : null}
      <div className='grid grid-row-wrap gap-2'>
        {(travellers || []).map((traveller) => {
          const on = selectedIds.includes(traveller.id);
          return onChange ? (
            <button
              key={traveller.id}
              type='button'
              aria-pressed={on}
              disabled={disabled}
              onClick={() => toggle(traveller.id)}
              data-traveller-chip={on ? 'on' : 'off'}
              className={`${TAG} disabled:opacity-50 ${
                on
                  ? 'border-atlas-gold bg-atlas-field text-atlas-cream'
                  : 'border-atlas-gold-muted/50 text-atlas-muted hover:border-atlas-gold-muted hover:bg-atlas-field/50 hover:text-atlas-cream'
              }`}
            >
              {on ? <FaCheck aria-hidden='true' className='text-xs text-atlas-gold' /> : <FaPlus aria-hidden='true' className='text-xs' />}
              <span>{traveller.name}</span>
            </button>
          ) : on ? (
            <span key={traveller.id} className={`${TAG} border-atlas-gold-muted bg-atlas-field text-atlas-cream`}>
              {traveller.name}
            </span>
          ) : null;
        })}
        {children}
      </div>
    </fieldset>
  );
}

export default TripTravellerChips;
