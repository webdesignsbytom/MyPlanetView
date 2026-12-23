import React, { useId } from 'react';
// Utils
import { TICKET_LOOKS } from '@/utils/pictures/ticketLookChoice';

// The site's choice buttons, the blue one and the chosen one burgundy (a radio hidden in each, so
// it's a real choice for the keyboard and screen readers), small: as the share card's Post and Story
const SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.75rem] [--btn-pad-y:0.375rem] [--btn-size:1rem]';
const FOCUS =
  'has-[:focus-visible:not([data-pointer-focus])]:outline-2 has-[:focus-visible:not([data-pointer-focus])]:outline-offset-2 has-[:focus-visible:not([data-pointer-focus])]:outline-atlas-gold-bright';

/**
 * Which ticket a picture is drawn on (24 Dec 2026, the user's decision: people pick, the choice
 * remembered): Navy, Cream or Admit one. `value` the chosen look's id, `onChange(id)`; the
 * caller keeps it (ticketLookChoice.js).
 */
function TicketLookChoice({ value, onChange, legend = 'Ticket', className = '' }) {
  const uid = useId();
  return (
    <fieldset className={`grid w-full ${className}`} data-ticket-look-choice={value}>
      <legend className='mb-1 text-sm font-semibold'>{legend}</legend>
      <div className='grid w-full grid-cols-3 gap-2'>
        {TICKET_LOOKS.map((look) => {
          const on = value === look.id;
          return (
            <label key={look.id} className={`relative text-center ${SIZE} ${FOCUS} ${on ? 'btn-poster' : 'btn-paper'}`} data-ticket-look-option={look.id}>
              <input type='radio' className='sr-only' name={`${uid}-look`} value={look.id} checked={on} onChange={() => onChange(look.id)} />
              {look.label}
            </label>
          );
        })}
      </div>
    </fieldset>
  );
}

export default TicketLookChoice;
