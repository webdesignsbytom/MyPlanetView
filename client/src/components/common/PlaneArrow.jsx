import React from 'react';

/**
 * The site's arrow: a jet seen from above, its wings and tail swept back about 52° so it reads as an
 * arrow (24 Dec 2026, the user's pick, "D2" from a sheet of plane arrows, for every arrow on the
 * site). Its nose is at the right; the 24-unit box's middle is the turning point.
 */
export const PLANE_ARROW_PATH =
  'M21.5 12C21.5 12.7 20.8 13 20 13H16L6.5 20.5H4.3L10.8 13H6.3L3.2 15.4H1.8L3.2 12L1.8 8.6H3.2L6.3 11H10.8L4.3 3.5H6.5L16 11H20C20.8 11 21.5 11.3 21.5 12Z';

// Each way it can point, turned inside the box, so a caller's own transforms (a hover nudge, the
// daily game's compass turns) still move the whole icon
const TURNS = Object.freeze({ right: undefined, down: 'rotate(90 12 12)', left: 'rotate(180 12 12)', up: 'rotate(270 12 12)' });

/**
 * The plane arrow, pointing `way` ('right', 'left', 'up' or 'down'), drawn in the text's colour.
 * 1.3em by default, the size beside a button's or link's words; alone in an icon button it takes
 * `size-[1.1em]`, to sit level with the button's other icons; any size class sets it instead.
 * Always hidden from screen readers: the words beside it, or the button's label, say where it goes.
 */
function PlaneArrow({ way = 'right', className = '', ...rest }) {
  return (
    <svg
      viewBox='0 0 24 24'
      width='1.3em'
      height='1.3em'
      fill='currentColor'
      className={className || undefined}
      data-plane-arrow={way}
      {...rest}
      aria-hidden='true'
      focusable='false'
    >
      <path d={PLANE_ARROW_PATH} transform={TURNS[way]} />
    </svg>
  );
}

/**
 * The plane at the end of a line of words, as the "→" it replaces was: after a no-break space, drawn
 * over an em space so the words' underline runs on under it (a drawn icon takes none) and it never
 * wraps onto a line of its own.
 */
export function InlinePlaneArrow() {
  return (
    <span aria-hidden='true' className='whitespace-nowrap' data-inline-plane-arrow=''>
      {'\u00A0'}
      <span className='relative'>
        {'\u2003\u2009'}
        <span className='absolute inset-x-0 top-1/2 grid -translate-y-1/2 place-items-center'>
          <PlaneArrow className='block size-[1.24em]' />
        </span>
      </span>
    </span>
  );
}

export default PlaneArrow;
