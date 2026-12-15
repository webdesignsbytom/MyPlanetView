import React from 'react';
// Icons
import { FaChevronDown } from 'react-icons/fa';
// Utils
import { clearPointerFocus, markPointerFocus } from '@/utils/map/pointerFocus';

// A country ticket's section headings, Moments and Album alike: a capital at the start only (15
// Dec 2026, the user's wish: Photos was in capitals beside Moments)
export const SECTION_HEADING_CLASS = 'font-travel text-lg leading-tight tracking-wide text-colour9';

/**
 * A ticket section's heading that folds it (`open`, `onToggle`): the heading is the button, with
 * an arrow pointing down while it's open, up once it's closed (27 Nov 2026, the user's wish, as
 * the badges' groups). `controls` is the id of what it folds. No focus ring after a click, until
 * it loses focus (15 Dec 2026, the user's report: a key pressed after a click, a screenshot's
 * shortcut too, drew one round it); reached by Tab it shows as ever (utils/map/pointerFocus.js).
 * Other `data-*` props go on the button.
 */
function TicketFoldHeading({ id, label, open, onToggle, controls, ...data }) {
  return (
    <h3 id={id} className={`grid justify-start ${SECTION_HEADING_CLASS}`}>
      <button
        type='button'
        aria-expanded={open}
        aria-controls={controls}
        onClick={onToggle}
        onPointerDownCapture={markPointerFocus}
        onBlur={clearPointerFocus}
        className='grid min-h-8 grid-cols-[auto_auto] items-center gap-2 text-left data-[pointer-focus]:outline-none!'
        {...data}
      >
        <span>{label}</span>
        <FaChevronDown aria-hidden='true' className={`text-sm transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`} />
      </button>
    </h3>
  );
}

export default TicketFoldHeading;
