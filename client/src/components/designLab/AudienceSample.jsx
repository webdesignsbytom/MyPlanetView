import React from 'react';
// Data
import { homeAudience } from '@/utils/data/homeData';
// Utils
import { POINT_ICONS } from '@/utils/home/homeIcons';
// Components
import SvgIcon from '@/components/common/SvgIcon';
import HomeHeading from '@/components/home/HomeHeading';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/audienceLab.css';

// A half circle punched out of each side of the ticket, showing the ground with a gold rim, as the
// home page's tickets have (components/home/HomePoints.jsx)
const NOTCH = 'absolute top-1/2 z-10 size-5 -translate-y-1/2 rounded-full border border-atlas-gold atlas-navy';

// Each mode's ground and its tickets, whatever the device is set to (styles/audienceLab.css)
const MODES = Object.freeze({
  light: { name: 'Light mode', ground: 'audience-lab-light', ticket: 'stub-ticket atlas-tokens-navy' },
  dark: { name: 'Dark mode', ground: 'atlas-band audience-lab-dark', ticket: 'stub-ticket stub-ticket-cream atlas-tokens-cream' },
});

/**
 * The design lab's "Who it's for" (1 Jan 2027, the user's wish: "we just need the cards and a short
 * title"): the home page's who it's for (components/home/HomeAudience.jsx, its words from
 * utils/data/homeData.js homeAudience) drawn on `mode`'s ground ('light' or 'dark') whatever the
 * device is set to, to see both modes at once.
 */
function AudienceSample({ mode }) {
  const { name, ground, ticket } = MODES[mode];
  const headingId = `lab-audience-${mode}-heading`;

  return (
    <div className='grid gap-2'>
      <p className='text-sm font-semibold text-ground-muted'>{name}</p>
      <div className={`${ground} grid rounded-xl border border-atlas-gold-muted px-4 py-12 sm:px-8 sm:py-16`}>
        <section aria-labelledby={headingId} className='ground-inset grid gap-8'>
          <HomeHeading id={headingId} title={homeAudience.title} centred />
          <ul className='grid gap-6 text-lg md:grid-cols-3'>
            {homeAudience.cards.map((card) => (
              <li key={card.id} className={`${ticket} relative grid content-start justify-items-center gap-3 overflow-hidden px-6 py-8 text-center sm:px-8`}>
                <span aria-hidden='true' className={`${NOTCH} -left-2.5`} />
                <span aria-hidden='true' className={`${NOTCH} -right-2.5`} />
                <span aria-hidden='true' className='grid size-14 place-items-center rounded-full border-2 border-atlas-gold text-atlas-gold'>
                  <SvgIcon icon={POINT_ICONS[card.icon]} className='size-6' />
                </span>
                <h3 className='text-2xl font-bold leading-tight'>{card.title}</h3>
                <p className='text-[calc(1em-1px)] leading-snug'>{card.text}</p>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}

export default AudienceSample;
