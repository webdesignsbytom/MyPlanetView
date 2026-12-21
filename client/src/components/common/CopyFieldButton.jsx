import React from 'react';
// Icons
import { FaRegCopy } from 'react-icons/fa';
import { FiCheck } from 'react-icons/fi';

// Where it sits in its field: a one-line field's whole height but 2px top and bottom, square
// (a fixed size on a touch screen was a pixel taller than the link's field), or the top corner of
// a text box
const PLACES = {
  middle: 'inset-y-0.5 aspect-square',
  top: 'top-1 size-9 pointer-coarse:size-10',
};

/**
 * A copy icon inside a field, at its right (20 Dec 2026, the user's wish: "a copy icon people can
 * tap on the right inside the input"; 21 Dec 2026, the share dialog's message and link too): the
 * gold copy mark, a tick for a moment once copied (`copied`). Its field is wrapped in a `relative`
 * box and leaves room on its right (`pr-12`). `label` names it for screen readers (what it copies,
 * which never changes: the copy is said by its caller's live note); `place` `middle` or `top`.
 * Anything else (`data-*`) goes on the button.
 */
function CopyFieldButton({ copied = false, onCopy, label, title = label, place = 'middle', ...rest }) {
  return (
    <button
      {...rest}
      type='button'
      onClick={onCopy}
      aria-label={label}
      title={title}
      data-copied={copied ? 'true' : 'false'}
      className={`absolute right-1 grid place-items-center rounded-md text-base text-atlas-gold transition hover:bg-atlas-gold/15 ${PLACES[place] || PLACES.middle}`}
    >
      {copied ? <FiCheck aria-hidden='true' strokeWidth={3} /> : <FaRegCopy aria-hidden='true' />}
    </button>
  );
}

export default CopyFieldButton;
