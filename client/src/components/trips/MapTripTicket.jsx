import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaSuitcaseRolling } from 'react-icons/fa';
// Constants
import { tripPath } from '@/utils/constants/routes';
// Styles: the ticket's (stub-ticket)
import '@/styles/stubTicket.css';
// Utils
import { TRIP_STATUS_LABELS } from '@/utils/trips/tripStatus';
import { tripTicketFields } from '@/utils/trips/mapTripsPage';

// The status as a rubber stamp, tilted, in the ticket's gold (darker on dark mode's cream): filled
// faintly while the trip is on, plain while it's planned, faded once it's done (the challenges
// list's stamps)
const STATUS_LOOK = {
  ACTIVE: 'border-atlas-gold bg-atlas-gold/15 text-atlas-gold',
  PLANNED: 'border-atlas-gold text-atlas-gold',
  COMPLETED: 'border-atlas-gold-muted text-atlas-gold-muted',
};

// A punched notch where the stub's perforation meets the ticket's edge, showing the page's ground,
// over the dashed line drawn again across the photo (stub-ticket-line, z 1): at the perforation's
// two ends, left and right under the strip on a phone, top and bottom beside the column from sm
const NOTCH = 'absolute z-[2] size-5 rounded-full border border-atlas-gold atlas-leather';

/**
 * A trip on the map's trips page (21 Dec 2026, the user's wish: "a new page for all trips"), as a
 * ticket (stub-ticket, the challenges list's): its cover photo on the stub, reaching the ticket's
 * edge with the dashed line drawn over it (a strip across the top on a phone, a column down the
 * left from sm), else the suitcase as a gold rubber stamp, behind a dashed perforation punched at
 * both ends; then its title in capitals, its status stamped beside it, and when, where, its stops
 * and photos as a boarding pass's fields. A group trip added from another map says whose. The
 * whole ticket opens the trip (its title's link stretched over it), unless the viewer can't open
 * it (a group trip they aren't on: its title, status, days and places only).
 */
function MapTripTicket({ trip }) {
  const opens = trip.canOpen !== false;
  const fields = tripTicketFields(trip);

  return (
    <li
      className={`stub-ticket relative grid overflow-hidden sm:grid-cols-[10rem_minmax(0,1fr)] ${opens ? 'stub-ticket-link' : ''}`}
      data-map-trip={trip.id}
    >
      <div
        aria-hidden='true'
        className={`stub-ticket-stub relative grid border-b-2 border-dashed sm:min-h-40 sm:border-b-0 sm:border-r-2 ${trip.coverThumbUrl ? 'h-40 sm:h-auto' : 'h-24 sm:h-auto'}`}
        data-trip-stub={trip.coverThumbUrl ? 'photo' : 'icon'}
      >
        {trip.coverThumbUrl ? (
          <img src={trip.coverThumbUrl} alt='' loading='lazy' className='absolute inset-0 size-full object-cover' />
        ) : (
          <span className='grid size-14 -rotate-12 place-items-center self-center justify-self-center rounded-full border-4 border-double border-atlas-gold text-2xl text-atlas-gold'>
            <FaSuitcaseRolling />
          </span>
        )}
        <span className={`${NOTCH} -bottom-2.5 -left-2.5 sm:-right-2.5 sm:-top-2.5 sm:bottom-auto sm:left-auto`} data-ticket-notch='' />
        <span className={`${NOTCH} -bottom-2.5 -right-2.5`} data-ticket-notch='' />
      </div>

      <div className='grid content-start gap-4 p-6 sm:p-7'>
        <div className='grid gap-3 sm:grid-cols-[minmax(0,1fr)_auto] sm:items-start sm:gap-4'>
          <div className='grid gap-1'>
            {trip.linked ? (
              <p className='text-2xs font-bold uppercase tracking-xl text-atlas-gold' data-trip-group-from=''>
                Group trip · From {trip.organiserMapName}
              </p>
            ) : null}
            <h3 className='break-words text-xl font-bold uppercase leading-tight tracking-wide sm:text-2xl'>
              {opens ? (
                // The whole ticket opens it: the link's press area stretched over the ticket
                <Link
                  to={tripPath(trip.id)}
                  className='text-atlas-title underline-offset-4 after:absolute after:inset-0 after:z-[3] after:rounded-[16px] hover:underline'
                >
                  {trip.title}
                </Link>
              ) : (
                trip.title
              )}
            </h3>
          </div>
          <span
            className={`-rotate-6 justify-self-start rounded-md border-2 border-double px-2.5 py-1 text-2xs font-bold uppercase tracking-xl sm:justify-self-end ${STATUS_LOOK[trip.status] || STATUS_LOOK.COMPLETED}`}
            data-trip-ticket-status={trip.status}
          >
            {TRIP_STATUS_LABELS[trip.status]}
          </span>
        </div>
        {/* Two to a row at every width, a long value wrapping in its own column */}
        <dl className='grid grid-cols-2 gap-x-6 gap-y-3 border-t border-dashed border-atlas-gold-muted pt-4'>
          {fields.map(({ key, label, value }) => (
            <div key={key} className='grid content-start gap-0.5' data-trip-field={key}>
              <dt className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{label}</dt>
              <dd className='text-sm font-semibold'>{value}</dd>
            </div>
          ))}
        </dl>
      </div>
      {/* The ticket's dashed line again, over the photo (whose part is positioned, so painted over
          the ticket's own outline), as the banners back to the map have it */}
      <span aria-hidden='true' data-ticket-line='' className='stub-ticket-line' />
    </li>
  );
}

export default MapTripTicket;
