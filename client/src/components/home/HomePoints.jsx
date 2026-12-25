import React from 'react';
// Utils
import { POINT_ICONS } from '@/utils/home/homeIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';
// Styles
import '@/styles/stubTicket.css';

// A half circle punched out of the ticket's side, showing the page's ground with a gold rim, as the
// tickets' tear lines have (components/pricing/TicketParts.jsx TearLine); the ticket clips it
const NOTCH = 'absolute top-1/2 z-10 size-5 -translate-y-1/2 rounded-full border border-atlas-gold atlas-leather';

/**
 * A home page feature's short lines, each with its icon in a gold ring, two to a row from sm, one
 * beside the pictures from lg. `points` is `[{ icon, text }]` (utils/data/homeData.js). In one of
 * the site's tickets (styles/stubTicket.css: navy with a dashed line inside its edge, cream in dark
 * mode), tilted up a little on its right, with the tickets' punched half circles half way down each
 * side (21 Dec 2026, the user's wishes: "inside one of our cool looking blue containers", tried on
 * the photo album's row, then "do it on all of them"). The words 1px under the page's size at every
 * width (25 Dec 2026, the user: "make the text in these containers on the home page 1px smaller for
 * all page sizes").
 */
function HomePoints({ points }) {
  return (
    <div className='stub-ticket relative grid w-full -rotate-1 overflow-hidden px-6 py-6 sm:px-8 sm:py-7' data-home-points-ticket=''>
      <span aria-hidden='true' data-ticket-notch='' className={`${NOTCH} -left-2.5`} />
      <span aria-hidden='true' data-ticket-notch='' className={`${NOTCH} -right-2.5`} />
      {/* Two to a row while the words have the page's width, one under the other beside the
          pictures (lg), two again where that column is wide enough (2xl) */}
      <ul className='grid w-full gap-x-6 gap-y-3 sm:grid-cols-2 lg:grid-cols-1 2xl:grid-cols-2' data-home-points=''>
        {points.map(({ icon, text }) => (
          <li key={text} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 font-semibold leading-snug' data-home-point={icon}>
            <span aria-hidden='true' className='grid size-10 place-items-center rounded-full border-2 border-atlas-gold text-atlas-gold'>
              <SvgIcon icon={POINT_ICONS[icon]} className='size-4' />
            </span>
            <span className='text-[calc(1em-1px)]' data-home-point-words=''>
              {text}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default HomePoints;
