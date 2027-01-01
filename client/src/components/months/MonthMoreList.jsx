import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { countryPagePath } from '@/utils/countries/countryPages';
// Components
import Button from '@/components/common/Button';
import GuideSection from '@/components/countries/GuideSection';
import CountryFlag from '@/components/countryMap/CountryFlag';
import { useMonthPaging } from './monthPaging';
// Styles
import '@/styles/stubTicket.css';

// A punched notch where the stub's perforation meets the ticket's edge, showing the page's ground
const NOTCH = 'absolute size-4 rounded-full border border-atlas-gold atlas-navy';

/**
 * The month's second list, in short (21 Dec 2026, the user's wish: "all the containers need a
 * glow up"): the countries also good then (`kind: 'good'`, with the season's line), or the
 * regions at their best where the rest of the country isn't (`kind: 'regions'`, the region's name
 * with its country under it, and the region's line). A country guide's part, its heading on the
 * page's ground (`kicker`, `title`, `titleId`), then each a slim ticket: the country's flag on a
 * stub behind a dashed perforation, its name a link to its guide that covers the ticket. Two to a
 * row from md. Since 1 Jan 2027 the first 20, then "Show more countries" (or regions) shows 20
 * more each press (monthPaging.js).
 */
function MonthMoreList({ kicker, title, titleId, picks, kind }) {
  const regions = kind === 'regions';
  const { shown, listRef, showMore, more } = useMonthPaging(picks.length);
  const moreWords = regions ? 'Show more regions' : 'Show more countries';
  return (
    <GuideSection id={titleId} kicker={kicker} title={title} gap='gap-8' data-month-more={kind}>
      <ul ref={listRef} id={`month-${kind}-list`} className='grid gap-4 md:grid-cols-2'>
        {picks.map((pick, index) => (
          <li
            key={regions ? `${pick.code}-${pick.region}` : pick.code}
            hidden={index >= shown}
            data-month-country={pick.code}
            className='stub-ticket stub-ticket-slim stub-ticket-link relative grid grid-cols-[4.75rem_minmax(0,1fr)] overflow-hidden'
          >
            <div aria-hidden='true' className='stub-ticket-stub relative grid content-start justify-items-center border-r-2 border-dashed px-2 pb-5 pt-6'>
              <CountryFlag code={pick.code} className='h-7 w-[2.375rem] -rotate-6 border border-atlas-gold-muted [li:nth-child(even)_&]:rotate-6' />
              <span className={`${NOTCH} -right-2 -top-2`} />
              <span className={`${NOTCH} -bottom-2 -right-2`} />
            </div>
            <div className='grid content-start gap-1.5 p-4 sm:p-5'>
              <h3 className='break-words text-lg font-bold uppercase leading-tight tracking-wide'>
                <Link
                  to={countryPagePath(pick.slug)}
                  className='text-atlas-title underline-offset-4 after:absolute after:inset-0 after:rounded-[inherit] hover:underline'
                >
                  {regions ? (
                    <>
                      {pick.region}
                      <span className='sr-only'>, </span>
                      <span className='mt-0.5 block text-2xs tracking-xl text-atlas-gold'>{pick.name}</span>
                    </>
                  ) : (
                    pick.name
                  )}
                </Link>
              </h3>
              <p className='text-sm leading-relaxed'>{regions ? pick.text : pick.season}</p>
            </div>
          </li>
        ))}
      </ul>
      {more > 0 ? (
        <Button quiet onClick={showMore} ariaLabel={`${moreWords} (${title})`} ariaControls={`month-${kind}-list`} className='justify-self-center'>
          {moreWords}
        </Button>
      ) : null}
    </GuideSection>
  );
}

export default MonthMoreList;
