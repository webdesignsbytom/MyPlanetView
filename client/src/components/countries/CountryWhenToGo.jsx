import React from 'react';
// Icons
import { FaCalendarAlt, FaCloudSun } from 'react-icons/fa';
import { FiCalendar } from 'react-icons/fi';
// Utils
import { MONTH_SHORT, monthNumbersText } from '@/utils/countries/countryContent';
import { festivalGuidePhoto } from '@/utils/countries/guidePhotos';
import { GROUND_MONTH_TONES } from '@/utils/countries/monthTones';
// Components
import MonthStrip from './MonthStrip';
import MonthStripSummary from './MonthStripSummary';
import MonthLinks from '@/components/months/MonthLinks';
import MonthRatingsKey from './MonthRatingsKey';
import StampHeading from './StampHeading';
import GuidePhoto from './GuidePhoto';
import GuideSection, { GUIDE_SUBHEADING } from './GuideSection';
import SeasonIcon from './SeasonIcon';
// Styles: the ticket's (stub-ticket)
import '@/styles/stubTicket.css';

/**
 * When to go (19 Dec 2026, the guides' new look): the months on a ticket ("Month by month": the
 * strip, what its ratings mean, the month pages for its best months),
 * then on the page's
 * ground, each subsection under a gold line of its own (`guide-subsection`; the same day, the
 * user's report: they ran together), a line per season with its icon, the weather set off by a
 * gold rule, the festivals with their photos as deckle-edged prints, their months on burgundy
 * ribbons (hidden from screen readers: the day in words under the name says it), and how the
 * regions differ (each with a strip of its own where the content gives one).
 */
function CountryWhenToGo({ name, named = name, whenToGo }) {
  const { stripLabel, months, seasons, weather, festivals, regions = [] } = whenToGo;

  return (
    <GuideSection id='country-when-heading' kicker={`The best time to visit ${named}`} title='When to go' gap='gap-12'>
      {/* The site's ticket, as the guides' index's "Best, good or avoid" (21 Dec 2026, the user's
          report: the ring and the title didn't line up, and the card wasn't styled as the site's
          others): its heading beside a calendar on a gold rubber stamp, a gold rule, what the
          strip covers (the card's whole width on every screen), the strip; then, behind a dashed
          perforation punched at both ends, what each rating means (MonthRatingsKey, the index's
          own), and under a dashed line the month pages for its best months */}
      <section aria-labelledby='country-months-heading' className='stub-ticket relative grid overflow-hidden' data-guide-months=''>
        <div className='grid gap-6 px-6 py-8 sm:px-10 sm:py-10'>
          <StampHeading icon={FiCalendar} id='country-months-heading' level={3} title='Month by month' data-guide-months-head='' />
          <span aria-hidden='true' className='atlas-rule h-px' />
          {stripLabel ? (
            <p className='max-w-prose leading-relaxed' data-guide-months-note=''>
              {stripLabel}
            </p>
          ) : null}
          <MonthStrip months={months} label={`${name}, month by month`} />
        </div>
        <MonthRatingsKey data-month-key=''>
          {/* Where else is at its best in this country's best months (published month pages only) */}
          <MonthLinks
            months={months.map((rating, i) => (rating === 'best' ? i + 1 : null)).filter(Boolean)}
            lead={`Where else is at its best in ${name}’s best months:`}
            look='pill'
          />
        </MonthRatingsKey>
      </section>

      <section aria-labelledby='country-seasons-heading' className='guide-subsection ground-inset grid gap-6'>
        <h3 id='country-seasons-heading' className={GUIDE_SUBHEADING}>
          Season by season
        </h3>
        <ul className='grid gap-x-10 gap-y-8 md:grid-cols-2 xl:grid-cols-3'>
          {seasons.map((season) => (
            <li key={season.name} className='grid content-start gap-3'>
              <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4'>
                <SeasonIcon name={season.name} />
                <span className='grid'>
                  <span className='text-xl font-bold leading-tight'>{season.name}</span>{' '}
                  <span className='guide-muted text-sm'>({monthNumbersText(season.months)})</span>
                </span>
              </p>
              <p className='text-lg leading-relaxed'>{season.text}</p>
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby='country-weather-heading' className='guide-subsection ground-inset grid gap-5'>
        <h3 id='country-weather-heading' className={`grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 ${GUIDE_SUBHEADING}`}>
          <FaCloudSun aria-hidden='true' className='text-ground-gold' />
          The weather
        </h3>
        <p className='guide-rule max-w-4xl pl-6 text-lg leading-relaxed sm:text-xl sm:leading-relaxed'>{weather}</p>
      </section>

      <section aria-labelledby='country-festivals-heading' className='guide-subsection ground-inset grid gap-6'>
        <h3 id='country-festivals-heading' className={GUIDE_SUBHEADING}>
          Festivals and holidays
        </h3>
        <ul className='grid gap-x-10 gap-y-12 md:grid-cols-2 xl:grid-cols-3'>
          {festivals.map((festival, index) => (
            <li key={festival.name} className='grid content-start gap-3' data-guide-festival=''>
              {/* Its photo (images/src/tools/festival-photos.mjs), when one was found, as a print */}
              {festival.photo ? (
                <GuidePhoto photo={festivalGuidePhoto(festival)} frameClass='aspect-[16/10]' look='deckle' tilt={index % 2 ? 'rotate-1' : '-rotate-1'} />
              ) : null}
              {/* Its months on a burgundy ribbon, then its day and place in words */}
              {festival.months?.length ? (
                <p aria-hidden='true' className='guide-ribbon grid grid-flow-col items-center gap-2 justify-self-start rounded-full px-3.5 py-1 text-sm font-semibold'>
                  <FaCalendarAlt className='guide-ribbon-star text-xs' />
                  {festival.months.map((month) => MONTH_SHORT[month - 1]).join(' · ')}
                </p>
              ) : null}
              <p className='text-xl font-bold leading-tight'>{festival.name}</p>
              <p className='guide-muted text-sm font-semibold leading-snug'>
                {festival.when}
                {festival.place ? ` · ${festival.place}` : ''}
              </p>
              <p className='leading-relaxed'>{festival.text}</p>
            </li>
          ))}
        </ul>
      </section>

      {regions.length ? (
        <section aria-labelledby='country-regions-heading' className='guide-subsection ground-inset grid gap-6'>
          <h3 id='country-regions-heading' className={GUIDE_SUBHEADING}>
            How regions differ
          </h3>
          <ul className='grid gap-x-10 gap-y-8 md:grid-cols-2'>
            {regions.map((region) => (
              <li key={region.name} className='grid content-start gap-2.5'>
                <p className='text-xl font-bold leading-tight'>{region.name}</p>
                {region.months ? (
                  <div className='grid gap-1.5'>
                    {/* On the ground, so in a card's colours of the other mode, to show on it */}
                    <div className={GROUND_MONTH_TONES}>
                      <MonthStrip months={region.months} compact />
                    </div>
                    <MonthStripSummary months={region.months} />
                  </div>
                ) : null}
                <p className='text-lg leading-relaxed'>{region.text}</p>
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </GuideSection>
  );
}

export default CountryWhenToGo;
