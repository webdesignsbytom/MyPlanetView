import React from 'react';
// Components
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
// Utils
import { ADMIN_FILTER, ADMIN_FILTER_ON, ADMIN_FILTERS } from '@/utils/layout/tabStyles';

/**
 * An admin list's "Show" filter, each choice with its count: the feedback reports' statuses and
 * the print shop's orders' (17 Dec 2026, the user's report from a phone: "Reports is terrible",
 * the buttons squeezed into one row were circles with their words spilling out).
 * On a phone the site's dropdown, "New (1)"; from sm the site's small buttons, blue with the
 * chosen one burgundy, as many to a row as fit.
 * `choices` [{ id, label, count }] (ids are strings), `value` the chosen id, `onChange(id)`,
 * `mark` the data-* attribute each button carries with its id (the tests find them by it).
 */
function AdminStatusFilter({ id, legend = 'Show', choices, value, onChange, mark }) {
  const words = (choice) => `${choice.label} (${choice.count})`;
  return (
    <div className='grid min-w-0'>
      <div className='sm:hidden'>
        <FormField id={id} label={legend} align='start' className='grid gap-y-1'>
          {/* Drawn again when a count changes: the closed box's copy of the chosen option
              (<selectedcontent>) kept "New (0)" from before the counts came in */}
          <PlainOptionSelect
            key={choices.map(words).join('|')}
            name={`${id}-choice`}
            value={value}
            onChange={(e) => onChange(e.target.value)}
            options={choices.map((choice) => ({ value: choice.id, label: words(choice) }))}
          />
        </FormField>
      </div>
      <fieldset className='hidden gap-2 sm:grid'>
        <legend className='pb-2 text-sm font-medium'>{legend}</legend>
        <div className={ADMIN_FILTERS}>
          {choices.map((choice) => (
            <button
              key={choice.id}
              type='button'
              aria-pressed={value === choice.id}
              onClick={() => onChange(choice.id)}
              className={value === choice.id ? ADMIN_FILTER_ON : ADMIN_FILTER}
              {...{ [`data-${mark}`]: choice.id }}
            >
              {words(choice)}
            </button>
          ))}
        </div>
      </fieldset>
    </div>
  );
}

export default AdminStatusFilter;
