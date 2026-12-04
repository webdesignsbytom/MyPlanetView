import React from 'react';

// Half-circle punches where the perforation meets the pass's edge, showing the page's leather
// with a gold rim: top and bottom of the column (sm up), left and right of the phone strip. The
// pass clips them to halves.
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * The boarding pass's tear-off stub in the atlas look: a dashed gold perforation, a round gold
 * stamp, a few ticket details and a barcode. Decorative (hidden from screen readers); a strip
 * along the bottom on phones, a column down the right from sm up. `stamp` is the stamp's words,
 * one per line.
 */
export default function BoardingPassStub({ lines = [], stamp = ['Admit', 'one'] }) {
  return (
    <aside
      aria-hidden='true'
      className='relative grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4 border-t border-dashed border-atlas-gold-muted px-7 py-5 uppercase sm:grid-cols-1 sm:content-center sm:justify-items-center sm:gap-6 sm:border-l sm:border-t-0 sm:px-3 sm:text-center'
    >
      <span className={`${NOTCH} -left-2.5 -top-2.5`} />
      <span className={`${NOTCH} -right-2.5 -top-2.5 sm:-bottom-2.5 sm:-left-2.5 sm:right-auto sm:top-auto`} />
      <span className='grid size-20 -rotate-12 place-content-center rounded-full border-4 border-double border-atlas-gold text-center text-2xs font-bold leading-tight tracking-wider text-atlas-gold'>
        {stamp.map((word) => (
          <span key={word}>{word}</span>
        ))}
      </span>
      <ul className='grid gap-1.5 text-2xs tracking-xl text-atlas-gold-muted'>
        {lines.map((line) => (
          <li key={line}>{line}</li>
        ))}
      </ul>
      <span data-barcode='' className='atlas-barcode h-10 w-16 sm:h-12 sm:w-24' />
    </aside>
  );
}
