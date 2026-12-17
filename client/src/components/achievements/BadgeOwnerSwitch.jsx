import React from 'react';
import { DASHED_CHOICE, DASHED_CHOICE_OFF, DASHED_CHOICE_ON } from '@/utils/layout/tabStyles';

/**
 * Whose badges the suitcase shows: the whole map's ("Everyone") or one traveller's (from
 * the completed trips they were on). Buttons in a labelled group, the chosen one pressed.
 * `value` is null for the map, else a traveller's id.
 */
function BadgeOwnerSwitch({ travellers, value, onChange }) {
  const options = [{ id: null, name: 'Everyone' }, ...travellers];
  return (
    <div role='group' aria-label='Whose badges' className='grid grid-flow-row grid-cols-2 gap-2 sm:grid-cols-3'>
      {options.map((option) => {
        const on = option.id === value;
        return (
          <button
            key={option.id ?? 'map'}
            type='button'
            aria-pressed={on}
            onClick={() => onChange(option.id)}
            className={`${DASHED_CHOICE} ${on ? DASHED_CHOICE_ON : DASHED_CHOICE_OFF}`}
          >
            {option.name}
          </button>
        );
      })}
    </div>
  );
}

export default BadgeOwnerSwitch;
