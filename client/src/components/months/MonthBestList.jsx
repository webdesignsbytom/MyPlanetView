import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FiCalendar } from 'react-icons/fi';
// Constants
import { countryPagePath } from '@/utils/countries/countryPages';
// Data
import { postersFor, posterUrl } from '@/utils/map/posterData';
// Components
import Button from '@/components/common/Button';
import PlaneArrow from '@/components/common/PlaneArrow';
import GuideSection from '@/components/countries/GuideSection';
import PosterPlaceholder from '@/components/map/PosterPlaceholder';
import { useMonthPaging } from './monthPaging';
// Styles
import '@/styles/stubTicket.css';
import '@/styles/countryGuide.css';

// A punched notch where the stub's perforation meets the ticket's edge, showing the page's ground
// (components/common/StubTicket.jsx's)
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-navy';

// The travel poster on the stub, in a fine gold edge with square corners, tilted one way then the
// other down the list (the guides' index's cards): loaded as it nears the screen, and hidden from
// screen readers, as the name beside it says the same
function StubPoster({ code, name }) {
  const [poster] = postersFor(code);
  return (
    <div aria-hidden='true' data-month-poster={poster ? 'poster' : 'none'} className='w-full -rotate-2 [li:nth-child(even)_&]:rotate-2'>
      {poster ? (
        <picture className='block'>
          <source type='image/avif' srcSet={posterUrl(poster.name, 'avif')} />
          <img
            src={posterUrl(poster.name, 'webp')}
            alt=''
            loading='lazy'
            decoding='async'
            className='block aspect-[2/3] w-full border border-atlas-gold-muted object-cover shadow-lg'
          />
        </picture>
      ) : (
        <PosterPlaceholder countryName={name} small />
      )}
    </div>
  );
}

/**
 * The countries at their best in the month (21 Dec 2026, the user's wish: "all the containers
 * need a glow up to match the styles on other pages"), as a country guide's part: its heading on
 * the page's ground, then each country a ticket (the site's tickets, styles/stubTicket.css): its
 * travel poster on a stub behind a dashed perforation punched at both ends, then its name (a link
 * to its guide that covers the whole ticket, a shade lighter when pointed at), what the season is
 * like then and, under a dashed line, its festivals that month, all from the guide. Two to a row
 * from lg. Since 1 Jan 2027 the first 20, then "Show more countries" shows 20 more each press
 * (monthPaging.js).
 */
function MonthBestList({ label, picks }) {
  const { shown, listRef, showMore, more } = useMonthPaging(picks.length);
  return (
    <GuideSection id='month-best-heading' kicker='The best time to go' title={`At their best in ${label}`} gap='gap-8' data-month-best=''>
      <ul ref={listRef} id='month-best-list' className='grid gap-6 lg:grid-cols-2'>
        {picks.map((pick, index) => (
          <li
            key={pick.code}
            hidden={index >= shown}
            data-month-country={pick.code}
            className='stub-ticket stub-ticket-link relative grid grid-cols-[6.5rem_minmax(0,1fr)] overflow-hidden sm:grid-cols-[9rem_minmax(0,1fr)]'
          >
            <div aria-hidden='true' className='stub-ticket-stub relative grid content-start border-r-2 border-dashed px-3 py-6 sm:px-5 sm:py-7'>
              <StubPoster code={pick.code} name={pick.name} />
              <span className={`${NOTCH} -right-2.5 -top-2.5`} />
              <span className={`${NOTCH} -bottom-2.5 -right-2.5`} />
            </div>
            <div className='grid content-start gap-3 p-5 sm:p-7'>
              <h3 className='break-words text-[min(1.5rem,6vw)] font-bold uppercase leading-tight tracking-wide sm:text-2xl'>
                <Link
                  to={countryPagePath(pick.slug)}
                  className='text-atlas-title underline-offset-4 after:absolute after:inset-0 after:rounded-[inherit] hover:underline'
                >
                  {pick.name}
                </Link>
              </h3>
              {pick.season ? <p className='text-sm leading-relaxed sm:text-base'>{pick.season}</p> : null}
              {pick.festivals.length ? (
                <div className='grid gap-2 border-t border-dashed border-atlas-gold-muted/60 pt-3' data-month-festivals=''>
                  <p aria-hidden='true' className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
                    In {label}
                  </p>
                  <ul className='grid gap-2 text-sm' aria-label={`Festivals in ${pick.name} in ${label}`}>
                    {pick.festivals.map((festival) => (
                      <li key={festival.name} className='grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-2'>
                        <FiCalendar aria-hidden='true' className='translate-y-0.5 text-atlas-gold' />
                        <span>
                          <span className='font-semibold'>{festival.name}</span>
                          {festival.place ? `, ${festival.place}` : ''}: {festival.when}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
              ) : null}
              <p aria-hidden='true' className='grid grid-flow-col items-center justify-start gap-1.5 text-xs font-bold uppercase tracking-xl text-atlas-gold'>
                Read the guide
                <PlaneArrow />
              </p>
            </div>
          </li>
        ))}
      </ul>
      {more > 0 ? (
        <Button
          quiet
          onClick={showMore}
          ariaLabel={`Show more countries at their best in ${label}`}
          ariaControls='month-best-list'
          className='justify-self-center'
        >
          Show more countries
        </Button>
      ) : null}
    </GuideSection>
  );
}

export default MonthBestList;
