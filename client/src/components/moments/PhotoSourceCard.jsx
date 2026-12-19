import React, { useId } from 'react';
// Icons
import { FaChevronDown } from 'react-icons/fa';
// Utils
import { clearPointerFocus, markPointerFocus } from '@/utils/map/pointerFocus';

// The card's box, a button or a file picker's label
const CARD = 'relative grid items-center gap-3 rounded-lg border px-3 py-2.5 text-start transition';

function CardWords({ uid, icon, title, line, live }) {
  return (
    <>
      <span aria-hidden='true' className='grid size-9 place-items-center rounded-full bg-atlas-deep text-atlas-gold'>
        {icon}
      </span>
      <span className='grid'>
        <span id={`${uid}-title`} className='text-sm font-semibold text-atlas-cream'>
          {title}
        </span>
        <span id={`${uid}-line`} className='text-xs text-atlas-muted' aria-live={live ? 'polite' : undefined}>
          {line}
        </span>
      </span>
    </>
  );
}

/**
 * One of a photo picker's two ways in, each drawn the same (15 Dec 2026, the user's wish: "2
 * containers designed the same for choose from albums and one for upload images"): a box that
 * opens its part under it, an `icon` (an element) in a round well, its `title` (the button's name) and a
 * `line` under it (its description; `live` reads a change out, the album's count). Pressed
 * open it wears the gold edge, its arrow turned up. Pressed, it shows no focus ring however
 * many keys follow (the user's report: "this annoying square border"); reached by Tab it shows
 * as ever (utils/map/pointerFocus.js). Other `data-*` props are passed on.
 * `file` ({ accept, onChange, ...the input's own props }) makes it a file picker instead, drawn
 * the same, with no arrow: a press opens the device's files (a phone offers its camera), as the
 * flight log's "Scan a boarding pass" (15 Dec 2026). `arrow={false}` drops the arrow, for a box that
 * opens a dialog rather than a part under it (the print shop's "Choose from your albums").
 */
function PhotoSourceCard({ icon, title, line, live = false, expanded, controls, onClick, disabled = false, file = null, arrow = true, ...data }) {
  const uid = useId();
  if (file) {
    const { accept, onChange, ...input } = file;
    return (
      <label
        className={`${CARD} grid-cols-[auto_minmax(0,1fr)] cursor-pointer border-atlas-gold-muted/60 bg-atlas-field/40 hover:border-atlas-gold has-[:disabled]:cursor-not-allowed has-[:disabled]:opacity-50 has-[:focus-visible:not([data-pointer-focus])]:ring-2 has-[:focus-visible:not([data-pointer-focus])]:ring-atlas-gold`}
        {...data}
      >
        <CardWords uid={uid} icon={icon} title={title} line={line} live={live} />
        <input
          type='file'
          accept={accept}
          onChange={onChange}
          disabled={disabled}
          aria-labelledby={`${uid}-title`}
          aria-describedby={`${uid}-line`}
          className='sr-only'
          {...input}
        />
      </label>
    );
  }
  return (
    <button
      type='button'
      aria-expanded={expanded}
      aria-controls={controls}
      aria-labelledby={`${uid}-title`}
      aria-describedby={`${uid}-line`}
      onClick={onClick}
      onPointerDownCapture={markPointerFocus}
      onBlur={clearPointerFocus}
      disabled={disabled}
      className={`${CARD} ${arrow ? 'grid-cols-[auto_minmax(0,1fr)_auto]' : 'grid-cols-[auto_minmax(0,1fr)]'} disabled:cursor-not-allowed disabled:opacity-50 data-[pointer-focus]:outline-none! ${
        expanded ? 'border-atlas-gold bg-atlas-field' : 'border-atlas-gold-muted/60 bg-atlas-field/40 hover:border-atlas-gold'
      }`}
      {...data}
    >
      <CardWords uid={uid} icon={icon} title={title} line={line} live={live} />
      {arrow ? (
        <FaChevronDown aria-hidden='true' className={`text-xs text-atlas-muted transition motion-reduce:transition-none ${expanded ? 'rotate-180' : ''}`} />
      ) : null}
    </button>
  );
}

export default PhotoSourceCard;
