import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import PassportLeaf from './PassportLeaf';
import PassportOfficeStamp from './PassportOfficeStamp';
import StatTile from '@/components/map/StatTile';
// Utils
import { CONTINENT_TOTAL, SPECIAL_PLACE_TOTAL } from '@/utils/map/specialPlaces';
import { UN_MEMBER_TOTAL } from '@/utils/map/unMembers';
import { aboutDistance } from '@/utils/map/travelStatWords';

/**
 * The back page: the passport's totals (countries and special places as the map's stats
 * count them, regions once there's one, continents with Antarctica, and the landmarks and
 * UNESCO sites stamped), then more travel stats (16 Dec 2026, the user's wish: the UN member
 * states, the capital cities ticked, the flights logged, the days away and the distance
 * travelled, in the viewer's `distanceUnit`, as the map's statistics count them); and how a
 * landmark gets its stamp, with the passport office's own stamp under it.
 */
function PassportBackPage({ totals, hasVisas, pageNumber, headingId, distanceUnit = 'km' }) {
  const distance = aboutDistance(totals.distanceKm, distanceUnit);
  return (
    <PassportLeaf pageNumber={pageNumber} labelledBy={headingId}>
      {/* Wide screens: the totals on the left-hand page, how stamps work on the right */}
      <div className='grid content-start gap-5 md:grid-cols-2 md:gap-x-16'>
        <div className='grid content-start gap-5'>
          <h2 id={headingId} className='font-travel text-3xl uppercase leading-tight text-colour6'>
            Totals
          </h2>
          <dl className='grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-2' data-passport-totals=''>
            <StatTile label='Countries' value={totals.countries} large />
            <StatTile label='Continents' value={totals.continents} outOf={CONTINENT_TOTAL} large />
            <StatTile label='Special places' value={totals.specialPlaces} outOf={SPECIAL_PLACE_TOTAL} large />
            {totals.regions ? <StatTile label='Regions' value={totals.regions} large /> : null}
            <StatTile label='Landmarks stamped' value={totals.landmarks} large />
            <StatTile label='UNESCO sites' value={totals.unesco} large />
            {/* Labels short enough for one line, the unit in the distance's, so the page fits */}
            <StatTile label='UN countries' value={totals.unCountries} outOf={UN_MEMBER_TOTAL} large />
            <StatTile label='Capital cities' value={totals.capitals} large />
            <StatTile label='Flights' value={(totals.flights ?? 0).toLocaleString('en-GB')} large />
            <StatTile label='Days away' value={(totals.daysAway ?? 0).toLocaleString('en-GB')} large />
            <StatTile label={distance.unit === 'miles' ? 'Miles travelled' : 'Km travelled'} value={distance.value} large />
          </dl>
        </div>
        <div className='grid content-start gap-5 md:pt-12'>
          <section className='grid gap-2 text-sm' aria-labelledby={`${headingId}-how`}>
            <h3 id={`${headingId}-how`} className='font-travel text-lg uppercase leading-tight tracking-wide text-colour9'>
              How stamps work
            </h3>
            <p>
              {hasVisas ? '' : 'No visa pages yet. '}A country gets its page once it’s marked visited or lived in. A landmark is stamped
              when a photo of it on this map is confirmed (a match from the photo’s location, or one chosen by hand): no photo, no stamp.
              The stamp shows the earliest photo, unless the map’s owner or an editor picks another.
            </p>
          </section>
          <p aria-hidden='true' className='font-travel text-xs uppercase tracking-2xl text-colour9'>
            Issued by {CompanyName}
          </p>
          {/* The passport office's own stamp, pressed under the words about stamps */}
          <PassportOfficeStamp className='max-w-44 justify-self-center md:max-w-48' />
        </div>
      </div>
    </PassportLeaf>
  );
}

export default PassportBackPage;
