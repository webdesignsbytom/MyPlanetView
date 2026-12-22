import React from 'react';
// Styles
import '@/styles/stubTicket.css';

// The perforation's punched ends, where it meets the ticket's edge, behind the 3rem stub
const NOTCH = 'stub-ticket-notch absolute left-[calc(3rem-1px-0.5rem)] size-4 rounded-full';

/**
 * One line of the year in travel's lists (a trip, a landmark stamped) as a slim ticket, as the
 * cover's "Coming up" and the years are (22 Dec 2026, the user's wish: "these sections of text for
 * travel items need redesigning to match the theme of the site better"): a stub at the left with
 * its `picture` (an icon, a passport stamp) behind a punched perforation, then its `name` and,
 * under it, its `words` (the trip's dates, the landmark's country). `figure`: the name is a number,
 * drawn big in gold over its words (the year in numbers). Other props go on the <li>.
 */
function RecapListTicket({ picture, name, words = '', figure = false, ...rest }) {
  return (
    <li className='stub-ticket stub-ticket-slim relative grid min-h-14 grid-cols-[3rem_minmax(0,1fr)] overflow-hidden' {...rest}>
      <span aria-hidden='true' className='grid place-items-center border-r-2 border-dashed border-atlas-gold-muted p-1.5 text-lg text-atlas-gold'>
        {picture}
      </span>
      <span className='grid min-w-0 content-center px-3 py-2' data-recap-ticket-words=''>
        <span className={figure ? 'font-travel text-2xl leading-none text-atlas-gold' : 'font-semibold leading-snug'}>{name}</span>
        {words ? (
          <span className='text-xs text-atlas-muted'>
            {/* "Paris again, 3 May…" to a screen reader; a number reads straight on ("2 countries") */}
            <span className='sr-only'>{figure ? ' ' : ', '}</span>
            {words}
          </span>
        ) : null}
      </span>
      <span aria-hidden='true' className={`${NOTCH} -top-2`} />
      <span aria-hidden='true' className={`${NOTCH} -bottom-2`} />
    </li>
  );
}

export default RecapListTicket;
