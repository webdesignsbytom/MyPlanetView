import React from 'react';
// Data
import { homeAudience } from '@/utils/data/homeData';
// Utils
import { POINT_ICONS } from '@/utils/home/homeIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';
import HomeHeading from './HomeHeading';
// Styles
import '@/styles/stubTicket.css';

// A half circle punched out of the ticket's side, showing the page's ground with a gold rim, as the
// features' tickets have (HomePoints.jsx); the ticket clips it
const NOTCH = 'absolute top-1/2 z-10 size-5 -translate-y-1/2 rounded-full border border-atlas-gold atlas-navy';

/**
 * Who it's for, straight after "What it is" (1 Jan 2027, the user's wish: "a little section on the
 * home page saying we do accounts for solo, couples and families", then "we just need the cards and
 * a short title", picked in the design lab): a short title with the gold swash, in the middle, over
 * three cards, one for each kind of map (utils/data/homeData.js homeAudience), in a row from md.
 * Each is one of the home page's tickets (styles/stubTicket.css: navy, cream in dark mode) with its
 * icon in a gold ring, as the features' lines have, and a punched half circle half way down each
 * side. The words 1px under the page's size, as the features' tickets have.
 */
function HomeAudience() {
  return (
    <section aria-labelledby='home-audience-heading' data-home-audience='' className='ground-inset grid gap-8'>
      <HomeHeading id='home-audience-heading' title={homeAudience.title} centred />
      <ul className='grid gap-6 text-lg md:grid-cols-3'>
        {homeAudience.cards.map((card) => (
          <li
            key={card.id}
            data-home-audience-card={card.id}
            className='stub-ticket relative grid content-start justify-items-center gap-3 overflow-hidden px-6 py-8 text-center sm:px-8'
          >
            <span aria-hidden='true' data-ticket-notch='' className={`${NOTCH} -left-2.5`} />
            <span aria-hidden='true' data-ticket-notch='' className={`${NOTCH} -right-2.5`} />
            <span aria-hidden='true' className='grid size-14 place-items-center rounded-full border-2 border-atlas-gold text-atlas-gold'>
              <SvgIcon icon={POINT_ICONS[card.icon]} className='size-6' />
            </span>
            <h3 className='text-2xl font-bold leading-tight'>{card.title}</h3>
            <p className='text-[calc(1em-1px)] leading-snug' data-home-audience-words=''>
              {card.text}
            </p>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default HomeAudience;
