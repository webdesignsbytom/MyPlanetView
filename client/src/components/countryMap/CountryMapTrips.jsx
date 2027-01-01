import React, { forwardRef, useId } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaSuitcaseRolling } from 'react-icons/fa';
// Components
import CloseStamp from '@/components/common/CloseStamp';
// Utils
import { tripPath } from '@/utils/constants/routes';
import { tripMonthsOf } from '@/utils/trips/tripDates';
import { pluralWord } from '@/utils/functions/plural';

// Each trip's photo a print with a white edge, tilted a little one way then the other, standing
// straight under the pointer
const TILTS = ['-rotate-[1.5deg]', 'rotate-[1.5deg]'];
const ROW = 'grid grid-cols-[6.5rem_minmax(0,1fr)] items-center gap-3 rounded-lg p-1.5';

/**
 * The trips that went to a country, at the bottom left of its own map on wide screens (15 Dec
 * 2026, the user's wishes: "a little section for my 3 trips ... the first image from each trip
 * and the title", then "on the bottom left and made to look a little nicer"; phones have no room:
 * CountryMapView hides it there). `trips`: `[{ trip, cover }]` (utils/map/countryMapTrips.js),
 * oldest first, each opening its trip unless `noLinks` (a share link's visitor can't open a map's
 * trips) or it's a group trip the viewer isn't on (`canOpen` false). `onClose`: its close stamp,
 * top right (the user's wish). Its box, for the map's fit.
 */
const CountryMapTrips = forwardRef(function CountryMapTrips({ name, trips, noLinks = false, onClose }, ref) {
  const headingId = useId();
  if (!trips.length) return null;
  return (
    <section
      ref={ref}
      aria-labelledby={headingId}
      data-country-map-trips=''
      className='ticket-edge paper-aged pointer-events-auto grid max-h-full grid-rows-[auto_auto_minmax(0,1fr)] gap-2.5 rounded-xl p-3 text-poster-ink'
    >
      <div className='grid grid-cols-[auto_minmax(0,1fr)_auto_auto] items-center gap-2.5 px-1'>
        <span aria-hidden='true' className='grid h-8 w-8 place-items-center rounded-full border border-atlas-gold-muted text-sm text-colour6'>
          <FaSuitcaseRolling />
        </span>
        <h3 id={headingId} className='font-travel text-base uppercase leading-tight tracking-wide text-colour6'>
          {pluralWord(trips.length, 'Trip')} to {name}
        </h3>
        <span aria-hidden='true' data-trip-count='' className='rounded-full border border-atlas-gold-muted px-2 text-xs font-semibold tabular-nums text-colour6'>
          {trips.length}
        </span>
        {onClose ? <CloseStamp label={`Close the trips to ${name}`} onClick={onClose} small /> : null}
      </div>
      <span aria-hidden='true' className='atlas-rule h-px' />
      <ul className='-mx-1 grid content-start gap-1 overflow-y-auto px-1'>
        {trips.map(({ trip, cover }, i) => {
          const dates = tripMonthsOf(trip);
          const body = (
            <>
              <span className={`block aspect-[4/3] overflow-hidden rounded-sm border-[3px] border-photo-white bg-photo-white shadow-paper transition duration-300 group-hover:rotate-0 ${TILTS[i % 2]}`}>
                {cover ? (
                  <img src={cover} alt='' loading='lazy' data-trip-cover='' className='h-full w-full object-cover transition duration-300 group-hover:scale-105' />
                ) : (
                  <span aria-hidden='true' className='paper-aged grid h-full w-full place-items-center text-2xl text-colour6'>
                    <FaSuitcaseRolling />
                  </span>
                )}
              </span>
              <span className='grid gap-0.5'>
                <span data-trip-title='' className='line-clamp-2 text-sm font-semibold leading-snug underline-offset-2 group-hover:text-atlas-gold-bright group-hover:underline'>
                  {trip.title}
                </span>
                {dates ? (
                  <span data-trip-dates='' className='text-xs text-atlas-gold-muted'>
                    {dates}
                  </span>
                ) : null}
              </span>
            </>
          );
          const opens = !noLinks && trip.canOpen !== false;
          return (
            <li key={trip.id} data-country-map-trip={trip.id}>
              {opens ? (
                <Link to={tripPath(trip.id)} className={`group ${ROW} transition hover:bg-atlas-gold-bright/10`}>
                  {body}
                </Link>
              ) : (
                <div className={ROW}>{body}</div>
              )}
            </li>
          );
        })}
      </ul>
    </section>
  );
});

export default CountryMapTrips;
