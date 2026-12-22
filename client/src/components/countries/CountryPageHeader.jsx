import React from 'react';
// Icons
import { FaStar } from 'react-icons/fa';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Utils
import { bestMonthsText, formatDay } from '@/utils/countries/countryContent';
import { COUNTRIES_SECTION } from '@/utils/countries/countryRoutes';
import { countryPagePath } from '@/utils/constants/routes';
import { guideTitleSizes } from '@/utils/countries/guideTitle';
import { landmarkGuidePhoto } from '@/utils/countries/guidePhotos';
// Components
import Breadcrumbs from '@/components/common/Breadcrumbs';
import GoldSwash from '@/components/common/GoldSwash';
import LinedKicker from '@/components/common/LinedKicker';
import Postmark from '@/components/common/Postmark';
import LoadingCountryStamp from '@/components/common/CountryStamp';
import { cityStampsFor } from '@/utils/countries/cityStamps';
import CountryPagePoster from './CountryPagePoster';
// Styles: the deckle-edged prints
import '@/styles/prints.css';

// The title's size at each width (`--title-xs` to `--title-lg`, guideTitle.js): small enough for
// its widest word to fit the words' column whole
const TITLE_BANDS = 'text-[length:var(--title-xs)] sm:text-[length:var(--title-sm)] md:text-[length:var(--title-md)] lg:text-[length:var(--title-lg)]';

/**
 * A country guide's top (19 Dec 2026, the user's wish: "a cross between the about page and bucket
 * list page"), the bucket list's: on the page's ground, the trail back to the index, "My Planet
 * View · Country guide" between gold lines, the country's name as the page's one h1, a gold
 * swash, its summary (#country-summary, the page's description), and its best months on a
 * burgundy ribbon (the burgundy of the site's main buttons) with the day it was last checked
 * (who writes and checks the guides is at the end of the practical facts, CountryFacts: 21 Dec
 * 2026, the user's wish); beside it from lg (under it before), the country's travel poster and its best-known landmark's
 * photo as deckle-edged prints, tilted apart, with a blue "Safe travels" postmark by them (21 Dec
 * 2026, the user's wish: "a travel stamp here") and two city stamps of the country, the map's loading
 * screen's kind (22 Dec 2026, the user's wish: "1 circle one and 2 city stamps"; CITY_STAMPS). No entry stamp or credit there (19 Dec 2026, the
 * user's wish: the entry stamp moved to the room under the Overview heading, CountryStamp; the
 * photo is credited on the credits page, with every landmark's).
 *
 * The h1 gives the country's own name after the English where it's spelt otherwise ("Germany –
 * Deutschland", `page.ownName` from scripts/country-pages.mjs; 13 Dec 2026, the user's wish), on
 * a row of its own, in a `bdi` with its language, so the device draws its script and an Arabic
 * name keeps its direction. No word is ever split mid-word (the user's wish): the title shrinks
 * at each width until its longest word fits (guideTitle.js). The trail and poster keep the English.
 */
function CountryPageHeader({ page }) {
  const bestMonths = bestMonthsText(page.whenToGo.months, { short: true });
  const checked = formatDay(page.lastChecked);
  const featured = (page.landmarks || []).find((landmark) => landmark.photo) || null;

  return (
    <header className='guide-paper grid items-center gap-10 pb-2 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:gap-12 lg:pl-12' data-guide-hero=''>
      {/* Its words in from the page's edge as a card's are, below lg (ground-inset) */}
      <div className='ground-inset grid min-w-0 justify-items-start gap-5 lg:gap-6'>
        <Breadcrumbs items={[COUNTRIES_SECTION, { name: page.name, href: countryPagePath(page.slug) }]} className='w-full' />
        <LinedKicker line='bg-ground-gold'>{`${CompanyName} · Country guide`}</LinedKicker>
        {/* At every width, small enough for its longest word to fit the line whole: a word is
            never split (guideTitle.js) */}
        <h1
          id='country-title'
          style={guideTitleSizes(page.name, page.ownName?.name)}
          className={`max-w-full font-bold leading-[1.05] text-ground-title ${TITLE_BANDS}`}
        >
          {page.ownName ? (
            <>
              {/* Two rows (the user's wish): the English name, then the own one */}
              <span className='block'>{`${page.name} – `}</span>
              <bdi lang={page.ownName.lang} className='block'>
                {page.ownName.name}
              </bdi>
            </>
          ) : (
            page.name
          )}
        </h1>
        <GoldSwash className='h-4 w-48 text-ground-gold sm:w-60' />
        <p id='country-summary' className='max-w-2xl text-xl leading-snug sm:text-2xl'>
          {page.summary}
        </p>

        {/* One under the other on a phone, where side by side they ran past the screen's edge (19 Dec
            2026), side by side from sm */}
        <dl className='grid max-w-full items-end gap-x-8 gap-y-4 sm:grid-flow-col sm:auto-cols-max sm:gap-x-10' data-guide-glance=''>
          <div className='grid justify-items-start gap-1.5'>
            <dt className='guide-muted text-xs uppercase tracking-xl'>Best months</dt>
            <dd className='guide-ribbon grid grid-flow-col items-center gap-2 rounded-full px-4 py-1.5 text-lg font-bold'>
              <FaStar aria-hidden='true' className='guide-ribbon-star text-sm' />
              {bestMonths || 'No month stands out'}
            </dd>
          </div>
          <div className='grid justify-items-start gap-1.5'>
            <dt className='guide-muted text-xs uppercase tracking-xl'>Last checked</dt>
            <dd className='py-1.5 text-lg font-semibold'>{checked || 'Not yet'}</dd>
          </div>
        </dl>
      </div>

      <CountryHeroPrints code={page.code} name={page.name} featured={featured} />
    </header>
  );
}

// The postmark's place, its wavy lines running off to the left of its ring (21 Dec 2026, the user's
// wish): with the landmark's photo, in the room above it and left of the poster, its ring's foot on
// the photo's top edge; with the poster alone, half on the poster's left edge, low down
const POSTMARK_PLACE = {
  withPhoto: 'left-[18%] top-[-4%] w-[36%] -rotate-[8deg]',
  posterOnly: 'left-[4%] top-[54%] w-[36%] -rotate-[8deg]',
};
// The country's two city stamps (utils/countries/cityStamps.js; 22 Dec 2026, the user's wish: "the
// country pages only have stamps for that country and custom ones … 1 circle one and 2 city
// stamps", the circle the postmark): the first off the poster's foot onto the page, right of the
// photo's foot, inside the box (past it, it ran out of the top), or with the poster alone over its
// bottom right corner; the second on the photo's lower left corner, or with the poster alone over
// its top right one. Each in its own ink and turn; half on the page, so in the cream ink in dark
// mode (.stamp-cream-in-dark)
const CITY_STAMPS = [
  { ink: 'deep', rotate: 8, withPhoto: 'bottom-[-4%] right-0 w-[34%]', posterOnly: 'bottom-[2%] right-[8%] w-[34%]' },
  { ink: 'orange', rotate: -10, withPhoto: 'bottom-[1%] left-0 w-[30%]', posterOnly: 'right-[6%] top-[2%] w-[30%]' },
];

/**
 * The top's prints: the travel poster in front, high on the right, the landmark's photo behind it,
 * lower on the left, tilted apart, the postmark over them (POSTMARK_PLACE) and the country's two
 * city stamps (CITY_STAMPS), decorative. Without
 * a photo, the poster alone in the middle.
 */
function CountryHeroPrints({ code, name, featured }) {
  const photo = featured ? landmarkGuidePhoto(featured) : null;
  const postmarkPlace = photo ? POSTMARK_PLACE.withPhoto : POSTMARK_PLACE.posterOnly;
  const cityStamps = cityStampsFor(code);
  return (
    <div className='grid w-full max-w-xl justify-self-center lg:max-w-none' data-guide-prints=''>
      <div className='relative aspect-[4/3] w-full'>
        {photo ? (
          <div className='deckle-shadow absolute left-0 top-[20%] w-[63%] -rotate-[5deg]' data-guide-print='landmark'>
            <div className='deckle-print deckle-print-hero'>
              <div className='aspect-[4/3] overflow-hidden bg-atlas-deep'>
                <picture className='block size-full'>
                  <source type='image/avif' srcSet={photo.avif} />
                  <img
                    src={photo.webp}
                    alt={`${featured.name}, ${name}`}
                    width={photo.width}
                    height={photo.height}
                    decoding='async'
                    referrerPolicy='no-referrer'
                    className='block size-full object-cover'
                  />
                </picture>
              </div>
            </div>
          </div>
        ) : null}
        <div
          className={`deckle-shadow absolute top-0 w-[44%] ${photo ? 'right-[3%] rotate-3' : 'left-[28%] rotate-2'}`}
          data-guide-print='poster'
        >
          <div className='deckle-print deckle-print-hero'>
            <CountryPagePoster code={code} name={name} className='block overflow-hidden' />
          </div>
        </div>
        {/* Blue, as it's mostly on the page's ground: laid on in dark mode, where the other inks
            would vanish on the leather (styles/prints.css) */}
        <Postmark
          id='guide-postmark'
          top='SAFE'
          bottom='TRAVELS'
          waves='left'
          aria-hidden='true'
          className={`postmark-blue absolute block h-auto ${postmarkPlace}`}
          data-guide-postmark=''
        />
        {cityStamps.map((stamp, i) => (
          <LoadingCountryStamp
            key={stamp.place}
            id={`guide-hero-stamp-${i}`}
            stamp={stamp}
            ink={CITY_STAMPS[i].ink}
            rotate={CITY_STAMPS[i].rotate}
            className={`stamp-cream-in-dark absolute block h-auto ${photo ? CITY_STAMPS[i].withPhoto : CITY_STAMPS[i].posterOnly}`}
            data-guide-hero-stamp={stamp.place}
          />
        ))}
      </div>
    </div>
  );
}

export default CountryPageHeader;
