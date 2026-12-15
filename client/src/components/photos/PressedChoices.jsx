import React from 'react';

/**
 * A row of choices, the chosen one pressed (the photo album's views, a country's trip folders):
 * buttons in a labelled group, as the badges' owner switch. `options` are `{ key, label }`;
 * `value` the chosen key. Each carries `data-<name>={key}` for the tests.
 * Each looks like a key, not the round blue button (15 Dec 2026, the user's wish: the dashed
 * outlines didn't look pressable): squarer corners, a solid edge, a faint fill and a ledge under
 * it; the chosen one is pressed in, its ledge gone, in the look's gold.
 */
const CHOICE_CLASS = 'truncate rounded-md border-2 px-2 py-1 text-sm font-semibold transition-[transform,box-shadow,border-color] motion-reduce:transition-none';
const UP_CLASS = 'border-poster-brown/70 bg-poster-paper/50 text-colour4 shadow-[0_3px_0_var(--poster-brown)] hover:border-poster-red/80';
const DOWN_CLASS = 'translate-y-[3px] border-poster-red bg-poster-paper text-poster-red-deep shadow-none';
function PressedChoices({ label, options, value, onChange, name, className = 'grid grid-cols-2 gap-2 sm:grid-flow-col sm:auto-cols-fr' }) {
  return (
    <div role='group' aria-label={label} className={className}>
      {options.map((option) => {
        const on = option.key === value;
        return (
          <button
            key={option.key}
            type='button'
            aria-pressed={on}
            onClick={() => onChange(option.key)}
            {...{ [`data-${name}`]: option.key }}
            className={`${CHOICE_CLASS} ${on ? DOWN_CLASS : UP_CLASS}`}
          >
            {option.label}
          </button>
        );
      })}
    </div>
  );
}

export default PressedChoices;
