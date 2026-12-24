import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { monthPagePath } from '@/utils/constants/routes';
// Utils
import { MONTH_LABELS } from '@/utils/months/monthContent';
import { CHECKED_MONTH_PAGES } from '@/utils/months/monthPages';
// Components
import AppLink from '@/components/common/AppLink';
import PlaneArrow from '@/components/common/PlaneArrow';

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
// `look='pill'` (a country guide's When to go card; 19 Dec 2026, the user's report: the dashed
// boxes looked like empty fields): each month a pill in the card's own colours with an arrow
const PILL_COLUMNS = 'grid-cols-[repeat(auto-fill,minmax(8.5rem,1fr))] sm:grid-cols-3 lg:grid-cols-6';
export const MONTH_PILL =
  'grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 rounded-full border border-colour9 bg-colour3 py-1.5 pl-4 pr-3 text-sm font-semibold text-colour4 transition-colors hover:border-colour6';

/**
 * Links to the published "Where to go in <month>" pages, as a line of month names: all of
 * them in calendar order (the country index), or only `months`, 1–12, in the order given (a
 * guide's best months; Where to go next's this month, then the next). Nothing when none is
 * published, so a page never links to a draft or a missing page. `columns` sets the list's columns
 * (Where to go next's two pills, side by side in its narrow panel; 22 Dec 2026).
 */
function MonthLinks({ months = null, lead, look = 'box', columns = null }) {
  const pill = look === 'pill';
  const pages = months
    ? months.map((month) => CHECKED_MONTH_PAGES.find((page) => page.month === month)).filter(Boolean)
    : [...CHECKED_MONTH_PAGES].sort((a, b) => a.month - b.month);
  if (!pages.length) return null;
  return (
    <nav aria-label='Where to go, month by month' className='grid gap-2'>
      <p className='text-sm leading-relaxed text-colour5'>{lead}</p>
      <ul className={`grid grid-flow-row gap-2 ${columns ?? (pill ? PILL_COLUMNS : MONTH_COLUMNS)}`}>
        {pages.map(({ month, slug }) => (
          <li key={slug}>
            {pill ? (
              // Three letters (24 Dec 2026, the user's wish: "September" ran under the arrow); the
              // link's name is the whole month
              <Link to={monthPagePath(slug)} className={MONTH_PILL} aria-label={MONTH_LABELS[month - 1]} data-month-link={month}>
                <span>{MONTH_LABELS[month - 1].slice(0, 3)}</span>
                <PlaneArrow />
              </Link>
            ) : (
            <AppLink
              to={monthPagePath(slug)}
              label={MONTH_LABELS[month - 1]}
              className={MONTH_LINK}
              data-month-link={month}
            />
            )}
          </li>
        ))}
      </ul>
    </nav>
  );
}

export default MonthLinks;
