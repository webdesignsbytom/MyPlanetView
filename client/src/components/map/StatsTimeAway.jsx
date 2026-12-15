import React from 'react';
// Components
import PanelFoldSection from './PanelFoldSection';
// Utils
import { countryName } from '@/utils/map/countries';
import { dayWords, withShares } from '@/utils/map/travelStatWords';

// Each list folded away for the rest of the visit (sessionStorage)
export const DAYS_BY_YEAR_CLOSED_KEY = 'mpv:daysByYearClosed';
export const DAYS_BY_PLACE_CLOSED_KEY = 'mpv:daysByPlaceClosed';

// One list of days with a bar each, the biggest the full width (the bars are drawn only: the
// words carry the numbers)
function DayBars({ rows, labelOf, keyOf }) {
  return (
    <ul className='grid gap-3 text-sm'>
      {withShares(rows).map((row) => (
        <li key={keyOf(row)} className='grid gap-1.5'>
          <span className='grid grid-cols-[minmax(0,1fr)_auto] gap-2'>
            <span className='truncate'>{labelOf(row)}</span>
            <span className='font-semibold'>{dayWords(row.days)}</span>
          </span>
          <span aria-hidden='true' className='grid h-1.5 overflow-hidden rounded-full bg-poster-brown/15'>
            <span className='block h-full rounded-full bg-poster-red/80' style={{ width: `${row.share}%` }} />
          </span>
        </li>
      ))}
    </ul>
  );
}

/**
 * Time away in more detail (docs/API.md "Stats"; 23 Nov 2026, the user's wish): the days away
 * each year, and the days spent in each country, counted by the server from the completed trips
 * (`daysByYear`, `daysByPlace`). Each list folds away under an arrow on the right of its heading
 * (PanelFoldSection), and every country shows at once (15 Dec 2026, the user's wish: it was the
 * first six, then "Show all"). Nothing when no trip has dates.
 */
function StatsTimeAway({ daysByYear = [], daysByPlace = [] }) {
  return (
    <>
      {daysByYear.length ? (
        <PanelFoldSection title='Days away each year' storageKey={DAYS_BY_YEAR_CLOSED_KEY} className='grid gap-4 pt-3' data-days-by-year>
          <DayBars rows={daysByYear} labelOf={(row) => String(row.year)} keyOf={(row) => row.year} />
        </PanelFoldSection>
      ) : null}
      {daysByPlace.length ? (
        <PanelFoldSection title='Days in each country' storageKey={DAYS_BY_PLACE_CLOSED_KEY} className='grid gap-4 pt-3' data-days-by-place>
          <DayBars rows={daysByPlace} labelOf={(row) => countryName(row.countryCode)} keyOf={(row) => row.countryCode} />
        </PanelFoldSection>
      ) : null}
    </>
  );
}

export default StatsTimeAway;
