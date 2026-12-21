import React from 'react';
// Icons
import { FaStar } from 'react-icons/fa';
// Constants
import { CompanyName } from '@/utils/constants/constants';
import { monthPagePath } from '@/utils/constants/routes';
// Utils
import { formatDay } from '@/utils/countries/countryContent';
import { COUNTRIES_SECTION } from '@/utils/countries/countryRoutes';
import { MONTH_LABELS } from '@/utils/months/monthContent';
import { monthHeroPictures, monthHeroStamps } from '@/utils/months/monthHero';
// Components
import Breadcrumbs from '@/components/common/Breadcrumbs';
import CountryStamp from '@/components/common/CountryStamp';
import { LOADING_STAMPS } from '@/components/common/passportStampArt';
import Postmark from '@/components/common/Postmark';
import PrintsHero, { POSTMARK_PLACE } from '@/components/common/PrintsHero';

// The second postmark, on the ground under the back left print, clear of the front one
const MONTH_POSTMARK = 'absolute bottom-[3%] left-0 block h-auto w-[19%] -rotate-12';

// The country stamps' places round the three prints (21 Dec 2026, the user's wish: "put more stamps
// in the hero"), as the passport page's top scatters them: off the back left print's top corner onto
// the page, where the two prints behind meet, off the right print's foot onto the page, and off the
// front print's bottom corner. Those half on the page are never in the cream ink, which vanishes on
// light mode's paper, and take the cream ink in dark mode (`onPage`, styles/prints.css
// .stamp-cream-in-dark). Filled in order, as many as the month has
const STAMP_PLACES = [
  { ink: 'deep', rotate: -10, place: 'left-[-2%] top-[-4%] w-[27%]', onPage: true },
  { ink: 'orange', rotate: 8, place: 'left-[37%] top-0 w-[24%]' },
  { ink: 'green', rotate: 12, place: 'right-[-3%] top-[47%] w-[25%]', onPage: true },
  { ink: 'deep', rotate: -6, place: 'bottom-[-4%] right-[10%] w-[25%]', onPage: true },
];
// The countries with a stamp to draw
const STAMPED = new Set(LOADING_STAMPS.map((stamp) => stamp.code));
const hasStamp = (code) => STAMPED.has(code);

const countries = (count) => (count === 1 ? '1 country' : `${count} countries`);

/**
 * A month page's top (21 Dec 2026, the user's wish: "these pages need a hero like on the faq
 * page"), the FAQ's (PrintsHero) on the page's ground: the trail back to the country guides, "My
 * Planet View · Month by month" between gold lines, "Where to go in April" as the page's one h1,
 * a gold swash and the month's summary (#month-summary, the page's description), then the month
 * at a glance as a country guide's top has it: how many countries are at their best on a
 * burgundy ribbon, how many more are good, and the day it was last checked. Beside it from lg
 * (under it before), three prints of the month's countries at their best, their festivals that
 * month first (utils/months/monthHero.js), under a blue "Air mail" postmark and a green one with
 * the month, as the FAQ's, and up to four of the loading screen's country stamps, those of the
 * month's countries at their best (the same day, the user's wish: "put more stamps in the hero").
 * Its photos are the guides' own, credited on the credits page.
 */
function MonthPageHeader({ page }) {
  const label = MONTH_LABELS[page.month - 1];
  const title = `Where to go in ${label}`;
  // On two lines "Where to go" over "in April": a no-break space holds "to go" together
  const shownTitle = title.replace('to go', 'to\u00a0go');
  const best = page.picks.best.length;
  const good = page.picks.good.length;

  return (
    <PrintsHero
      name='month'
      headingId='month-title'
      kicker={`${CompanyName} · Month by month`}
      title={shownTitle}
      titleSize='own'
      lines={[page.summary]}
      linesId='month-summary'
      pictures={monthHeroPictures(page.picks.best, page.month)}
      trail={<Breadcrumbs items={[COUNTRIES_SECTION, { name: title, href: monthPagePath(page.slug) }]} className='w-full' />}
      postmark={
        <>
          {monthHeroStamps(page.picks.best, page.month, hasStamp).map((code, index) => {
            const { ink, rotate, place, onPage } = STAMP_PLACES[index];
            return (
              <CountryStamp
                key={code}
                id={`month-hero-stamp-${code}`}
                code={code}
                ink={ink}
                rotate={rotate}
                className={`absolute block h-auto ${place} ${onPage ? 'stamp-cream-in-dark' : ''}`}
                data-month-stamp={code}
              />
            );
          })}
          <Postmark id='month-postmark-air' top='AIR' bottom='MAIL' waves className={`postmark-blue ${POSTMARK_PLACE}`} data-month-postmark='air' />
          <Postmark
            id='month-postmark-month'
            top={label.toUpperCase()}
            bottom='BEST TIME'
            middle='compass'
            className={`postmark-green ${MONTH_POSTMARK}`}
            data-month-postmark='month'
          />
        </>
      }
    >
      {/* At a glance, as a country guide's top: one under the other on a phone, side by side from sm */}
      <dl className='grid max-w-full items-end gap-x-8 gap-y-4 sm:grid-flow-col sm:auto-cols-max sm:gap-x-10' data-month-glance=''>
        <div className='grid justify-items-start gap-1.5'>
          <dt className='guide-muted text-xs uppercase tracking-xl'>At their best</dt>
          <dd className='guide-ribbon grid grid-flow-col items-center gap-2 rounded-full px-4 py-1.5 text-lg font-bold'>
            <FaStar aria-hidden='true' className='guide-ribbon-star text-sm' />
            {countries(best)}
          </dd>
        </div>
        {good ? (
          <div className='grid justify-items-start gap-1.5'>
            <dt className='guide-muted text-xs uppercase tracking-xl'>Also good</dt>
            <dd className='py-1.5 text-lg font-semibold'>{countries(good)}</dd>
          </div>
        ) : null}
        <div className='grid justify-items-start gap-1.5'>
          <dt className='guide-muted text-xs uppercase tracking-xl'>Last checked</dt>
          <dd className='py-1.5 text-lg font-semibold'>{formatDay(page.lastChecked) || 'Not yet'}</dd>
        </div>
      </dl>
    </PrintsHero>
  );
}

export default MonthPageHeader;
