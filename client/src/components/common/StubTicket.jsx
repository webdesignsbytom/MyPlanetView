import React from 'react';
// Styles
import '@/styles/stubTicket.css';

// A punched notch where the stub's perforation meets the ticket's edge, showing the page's ground
// (the boarding pass's, components/auth/BoardingPassStub.jsx)
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * A card drawn as a ticket (About's "What you can keep", 19 Dec 2026, the user's wish: "a bit of a
 * design like the tickets we do. so the left hand side with just a icon is a bit cooler looking";
 * the country guides' "What a guide tells you" the same day): a tear-off stub, hidden from screen
 * readers, with the `icon` (a react-icons component) as a round rubber stamp, the ticket's
 * `number` ("No. 01") and a barcode, behind a dashed perforation punched at both ends; then the
 * body (`children`), as a list item (`as` another element when it's on its own: the challenges
 * list's empty ticket is a div). The stub is a strip along the top on a phone and a column down
 * the left from sm. `className` adds to its own (its place in a grid) and the rest (its data-*)
 * go on it too. Its look is styles/stubTicket.css.
 */
function StubTicket({ as = 'li', icon: Icon = null, number, className = '', children, ...rest }) {
  const Tag = as;
  return (
    <Tag {...rest} className={`stub-ticket relative grid overflow-hidden sm:grid-cols-[7rem_minmax(0,1fr)] ${className}`}>
      <div
        aria-hidden='true'
        data-tear-off=''
        className='stub-ticket-stub relative grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-4 border-b-2 border-dashed px-6 py-4 sm:grid-cols-1 sm:content-center sm:justify-items-center sm:gap-3 sm:border-b-0 sm:border-r-2 sm:px-3 sm:py-6'
      >
        <span className='grid size-14 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-2xl text-atlas-gold'>
          {Icon ? <Icon /> : null}
        </span>
        <span className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>No. {String(number).padStart(2, '0')}</span>
        <span data-barcode='' className='atlas-barcode h-8 w-14 sm:h-9 sm:w-16' />
        {/* Punched where the perforation meets the edge: its two ends */}
        <span className={`${NOTCH} -bottom-2.5 -left-2.5 sm:-top-2.5 sm:bottom-auto sm:-right-2.5 sm:left-auto`} />
        <span className={`${NOTCH} -bottom-2.5 -right-2.5`} />
      </div>
      <div className='grid content-start gap-2 p-6 sm:p-8'>{children}</div>
    </Tag>
  );
}

export default StubTicket;
