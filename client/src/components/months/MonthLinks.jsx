import React from 'react';
// Constants
import { monthPagePath } from '@/utils/constants/routes';
// Utils
import { MONTH_LABELS } from '@/utils/months/monthContent';
import { CHECKED_MONTH_PAGES } from '@/utils/months/monthPages';
// Components
import AppLink from '@/components/common/AppLink';

// As many to a row as the room it's in holds (never more than six), each box wide enough for
// "September": by the screen's width, a narrow panel on a wide screen (Where to go next)
// squeezed six to a row and the month ran out of its box (15 Dec 2026, the user's report). The
// names small and as written, never in capitals (17 Dec 2026, the user's report: in capitals at
// the body's size they ran out of their boxes on a phone, and were far too big), so three fit
// to a row on a 360px phone ("September" is about 67px at text-sm: 80px less the edges' 4 and
// the padding's 8 leaves room)
const MONTH_COLUMNS = 'grid-cols-[repeat(auto-fill,minmax(max(5rem,calc((100%_-_2.5rem)/6)),1fr))]';
export const MONTH_BOX = 'block whitespace-nowrap px-1 py-1.5 text-center font-travel text-sm leading-tight';
const MONTH_LINK = `${MONTH_BOX} border-2 border-dashed border-poster-brown/60 text-colour6 hover:bg-paper-cream`;

/**
 * Links to the published "Where to go in <month>" pages, as a line of month names: all of
 * them in calendar order (the country index), or only `months`, 1–12, in the order given (a
 * guide's best months; Where to go next's this month, then the next). Nothing when none is
 * published, so a page never links to a draft or a missing page.
 */
function MonthLinks({ months = null, lead }) {
  const pages = months
    ? months.map((month) => CHECKED_MONTH_PAGES.find((page) => page.month === month)).filter(Boolean)
    : [...CHECKED_MONTH_PAGES].sort((a, b) => a.month - b.month);
  if (!pages.length) return null;
  return (
    <nav aria-label='Where to go, month by month' className='grid gap-2'>
      <p className='text-sm leading-relaxed text-colour5'>{lead}</p>
      <ul className={`grid grid-flow-row gap-2 ${MONTH_COLUMNS}`}>
        {pages.map(({ month, slug }) => (
          <li key={slug}>
            <AppLink
              to={monthPagePath(slug)}
              label={MONTH_LABELS[month - 1]}
              className={MONTH_LINK}
              data-month-link={month}
            />
          </li>
        ))}
      </ul>
    </nav>
  );
}

export default MonthLinks;
