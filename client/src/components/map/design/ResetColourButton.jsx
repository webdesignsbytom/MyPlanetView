import React from 'react';
// Icons
import { FaUndoAlt } from 'react-icons/fa';

/**
 * Back to the map style's own colour, beside a map design's colour picker: a round icon button
 * (14 Dec 2026, the user's wish: it was a "Usual" button, "a bad word"), named for screen
 * readers by what it resets (`name`), faded while there's nothing to reset.
 */
function ResetColourButton({ name, disabled = false, onClick }) {
  return (
    <button
      type='button'
      onClick={onClick}
      disabled={disabled}
      aria-label={`${name}: reset to the default colour`}
      title='Reset to the default colour'
      data-reset-colour=''
      className='grid h-9 w-9 place-items-center rounded-full text-base transition hover:bg-current/10 disabled:cursor-default disabled:opacity-30 disabled:hover:bg-transparent pointer-coarse:h-10 pointer-coarse:w-10'
    >
      <FaUndoAlt aria-hidden='true' />
    </button>
  );
}

export default ResetColourButton;
