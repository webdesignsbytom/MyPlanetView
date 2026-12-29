import React, { useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
// Components
import LuggageTag from '@/components/map/LuggageTag';
import CloseStamp from '@/components/common/CloseStamp';
import TravelDesk from '@/components/offers/TravelDesk';
// Hooks
import usePlannedTripPlace from '@/hooks/usePlannedTripPlace';
import useCountryGuides from '@/hooks/useCountryGuides';
import useNoteClose from '@/hooks/useNoteClose';
import useTravelDeskShown from '@/hooks/useTravelDeskShown';
// Constants
import { tripPath } from '@/utils/constants/routes';
// Utils
import { nextPlannedTrip, placeCountries, todayString } from '@/utils/offers/offerContext';
import { COUNTDOWN_DAYS, closedMark, countdownClosed, countdownWords, daysUntil, whenWords } from '@/utils/trips/tripCountdown';

const CLOSED_KEY = 'mpv:tripCountdownClosed';
// The Travel Desk button on a phone: about 12.5px lettering on one line (the atlas draws it a
// tenth under --btn-size), a little padding. Set from its wrapper, these outrank the usual size
// the button's own classes set
const PHONE_DESK =
  'phone:[&_button]:whitespace-nowrap phone:[&_button]:[--btn-size:0.875rem] phone:[&_button]:[--btn-leading:1rem] phone:[&_button]:[--btn-pad-x:0.625rem] phone:[&_button]:[--btn-pad-y:0.25rem] phone:[&_svg]:text-xs';
// Kept in localStorage, so it stays closed across visits and sign-ins, not just the tab's
const readClosed = () => {
  try {
    return localStorage.getItem(CLOSED_KEY);
  } catch {
    return null;
  }
};

/**
 * The countdown to the map's next trip (22 Nov 2026, the user's wish): on a map someone is on
 * (not a share link), the soonest planned trip with a start date up to a year ahead, as a
 * luggage tag: "12 days until Japan in spring", whether that month suits its first country
 * with a guide, the trip itself and the Travel Desk for it. Closed, it stays away a week while
 * the trip is more than a week off, and for the day in its last week (19 Dec 2026, the user's
 * wish; `countdownClosed`): localStorage keeps the trip and the day closed. `trips` is the map's
 * list.
 */
function TripCountdownTag({ trips }) {
  // Today in the viewer's own calendar (the map page is never pre-rendered)
  const [today] = useState(() => todayString());
  const [closed, setClosed] = useState(readClosed);
  const trip = useMemo(() => nextPlannedTrip(trips, today), [trips, today]);
  const days = trip ? daysUntil(trip.startDate, today) : null;
  const shown = Boolean(trip) && days <= COUNTDOWN_DAYS && !countdownClosed(closed, trip.id, today, days);
  const place = usePlannedTripPlace(trip, { enabled: shown });
  const countries = useMemo(() => placeCountries(place), [place]);
  const [guide] = useCountryGuides(countries, { enabled: shown && countries.length > 0 });
  // The desk only when it has offers for the trip (none until real partners join, 29 Dec 2026)
  const deskShown = useTravelDeskShown(countries, { enabled: shown && countries.length > 0 });

  const close = () => {
    if (!shown) return;
    const key = closedMark(trip.id, today);
    try {
      localStorage.setItem(CLOSED_KEY, key);
    } catch {
      // Storage blocked: it closes for now
    }
    setClosed(key);
  };
  // In the map's notes, its close stamp closes them all
  const closeNotes = useNoteClose(close);

  if (!shown) return null;
  const when = whenWords(guide, trip.startDate);
  const canOpen = trip.canOpen !== false;
  const hasDesk = countries.length > 0 && deskShown;
  // On a phone it's small (19 Dec 2026, the user's report: "really badly designed for phones"):
  // narrower, closer lettering and less room round it, and the Travel Desk a small button on one
  // line, its size set here over the map button's own (`PHONE_DESK`)
  return (
    <LuggageTag
      as='section'
      aria-label='Your next trip'
      className='max-w-[min(24rem,calc(100vw-1.5rem))] text-sm phone:max-w-[min(17rem,100%)] phone:px-2.5 phone:py-1'
      data-trip-countdown
    >
      <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-2 phone:gap-x-1.5 phone:gap-y-1'>
        <span className='grid gap-1.5 phone:gap-0.5'>
          <span className='font-semibold phone:text-[0.8125rem] phone:leading-snug'>{countdownWords(trip.title, days)}</span>
          {when ? <span className='text-xs phone:leading-snug'>{when}</span> : null}
        </span>
        <CloseStamp small onClick={closeNotes} label='Close: your next trip' />
        {/* Two columns under the words, across the whole tag: the trip's link on the left, the
            Travel Desk in the bottom right corner (23 Nov 2026, the user's wish) */}
        {canOpen || hasDesk ? (
          <span className='col-span-2 grid grid-cols-2 items-center gap-3 phone:gap-2' data-trip-countdown-actions>
            {canOpen ? (
              <Link to={tripPath(trip.id)} className='justify-self-start text-xs font-semibold text-poster-red-deep underline underline-offset-2'>
                Open the trip
              </Link>
            ) : null}
            {hasDesk ? (
              <span className={`col-start-2 justify-self-end ${PHONE_DESK}`} data-trip-countdown-desk>
                <TravelDesk inMapPanel countryCodes={countries} trip={place} />
              </span>
            ) : null}
          </span>
        ) : null}
      </span>
    </LuggageTag>
  );
}

export default TripCountdownTag;
