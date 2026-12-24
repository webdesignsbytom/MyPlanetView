import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FiCalendar, FiMapPin } from 'react-icons/fi';
// Constants
import { monthPagePath } from '@/utils/constants/routes';
// Utils
import { MONTH_LABELS } from '@/utils/months/monthContent';
// Components
import { MONTH_PILL } from './MonthLinks';
import PlaneArrow from '@/components/common/PlaneArrow';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/countryGuide.css';

// Each month a pill with an arrow, as a guide's When to go card has them (MonthLinks look='pill'),
// small and as written, kept on one line (17 Dec 2026, the user's report: in capitals at the
// body's size "September" ran out of its box on a phone); the one shown burgundy, the site's
// chosen look, with a pin in place of the arrow
// One size smaller below 360px (24 Dec 2026, the user's wish: at 320 "September" ran under its arrow),
// their own size as soon as the longest name fits
const PILL_TEXT = 'text-xs min-[360px]:text-sm';
const PILL_SHAPE = `grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 whitespace-nowrap rounded-full py-1.5 pl-4 pr-3 ${PILL_TEXT} font-semibold`;
const OTHER_PILL = `${MONTH_PILL.replace('text-sm', PILL_TEXT)} whitespace-nowrap`;
const CURRENT_PILL = `${PILL_SHAPE} guide-ribbon`;

/**
 * The other months this build has (`months`: [{ month, slug }]), in calendar order, the current
 * one named but not linked: the section has no index page, so they link each other. A ticket (21
 * Dec 2026, the user's wish: "all the containers need a glow up"), as the guides' index's "Month by
 * month": a calendar on a gold rubber stamp beside its heading, a gold rule, then the months as
 * pills, two to a row on a phone and six from xl.
 */
function MonthNav({ months, current }) {
  return (
    <section aria-labelledby='month-nav-heading' className='stub-ticket grid gap-6 px-6 py-8 sm:px-10' data-month-nav=''>
      <header className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4'>
        <span
          aria-hidden='true'
          className='grid size-12 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-lg text-atlas-gold sm:size-14 sm:text-xl'
        >
          <FiCalendar />
        </span>
        <div className='grid gap-1'>
          <h2 id='month-nav-heading' className='text-2xl font-bold uppercase leading-tight tracking-wide sm:text-3xl'>
            Other months
          </h2>
          <p className='text-sm leading-relaxed opacity-85'>Where to go, month by month, from the country guides.</p>
        </div>
      </header>
      <span aria-hidden='true' className='atlas-rule h-px' />
      <ul className='grid grid-cols-2 gap-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-6' aria-label='Where to go, month by month'>
        {months.map(({ month, slug }) => (
          <li key={slug}>
            {month === current ? (
              // The name straight in the pill, so the element named by it is the one marked current
              <span aria-current='page' className={CURRENT_PILL}>
                {MONTH_LABELS[month - 1]}
                <FiMapPin aria-hidden='true' />
              </span>
            ) : (
              <Link to={monthPagePath(slug)} className={OTHER_PILL} data-month-link={month}>
                <span>{MONTH_LABELS[month - 1]}</span>
                <PlaneArrow />
              </Link>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}

export default MonthNav;
