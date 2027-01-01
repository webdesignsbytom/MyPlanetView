import React, { useEffect, useId, useRef, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
// Icons
import { FaSuitcaseRolling } from 'react-icons/fa';
// Constants
import { MAP_PAGE_URL, MAP_TRIPS_PAGE_URL, TRIPS_PAGE_URL, WELCOME_PAGE_URL, mapPath } from '@/utils/constants/routes';
// Hooks
import useDefaultMap from '@/hooks/useDefaultMap';
import useMapTripList from '@/hooks/useMapTripList';
import useRememberLastMap from '@/hooks/useRememberLastMap';
// Components
import AppPageHead from '@/components/utils/AppPageHead';
import AppPageShell from '@/components/common/AppPageShell';
import Button from '@/components/common/Button';
import GoldSwash from '@/components/common/GoldSwash';
import InlineAlert from '@/components/common/InlineAlert';
import LinedKicker from '@/components/common/LinedKicker';
import ListLoading from '@/components/common/ListLoading';
import PlaneArrow from '@/components/common/PlaneArrow';
import { UNDER_HERO_WIDTH } from '@/components/common/PrintsHero';
import MapTripTicket from '@/components/trips/MapTripTicket';
import TripsBackToMap from '@/components/trips/TripsBackToMap';
// Utils
import { tripListGroups } from '@/utils/trips/tripList';
import { tripsSummary } from '@/utils/trips/mapTripsPage';
import { NAVY_PILL, NAVY_PILL_ICON } from '@/utils/layout/navyPill';

// The way back to the map: the trip page's navy pill
const BACK_LINK = `${NAVY_PILL} px-4! py-2! text-sm!`;
const BACK_ICON = `${NAVY_PILL_ICON} h-4!`;

// How many tickets each group shows at first, and how many more each "Show more trips" adds (1 Jan
// 2027, the user's wish: "each trip section needs limiting at 10 items and then having a load more
// button")
export const TRIPS_PER_PAGE = 10;

// One group of trips: its heading on the page's ground with its count (all of them), then its first
// ten tickets, two to a row on a wide screen, and "Show more trips" (the site's navy button) adding
// ten more each press, the keyboard's focus going to the first new one
function TripGroup({ group }) {
  const headingId = useId();
  const [shown, setShown] = useState(TRIPS_PER_PAGE);
  const listRef = useRef(null);
  // The first ticket a press of "Show more" brought in, to put the focus on once it's drawn
  const focusFrom = useRef(null);
  useEffect(() => {
    if (focusFrom.current === null) return;
    listRef.current?.querySelectorAll('[data-map-trip]')[focusFrom.current]?.querySelector('h3 a')?.focus();
    focusFrom.current = null;
  }, [shown]);
  const showMore = () => {
    focusFrom.current = shown;
    setShown((count) => count + TRIPS_PER_PAGE);
  };
  return (
    <section aria-labelledby={headingId} className='grid gap-4' data-trip-group={group.key}>
      <h2 id={headingId} className='ground-inset grid grid-flow-col items-baseline justify-start gap-3 text-3xl font-bold leading-tight text-ground-title sm:text-4xl'>
        {group.title}
        <span className='text-lg font-normal text-ground-muted' data-trip-group-count=''>
          <span className='sr-only'>, </span>
          {group.trips.length}
        </span>
      </h2>
      <ul ref={listRef} className='grid gap-5 xl:grid-cols-2'>
        {group.trips.slice(0, shown).map((trip) => (
          <MapTripTicket key={trip.id} trip={trip} />
        ))}
      </ul>
      {group.trips.length > shown ? (
        <Button quiet onClick={showMore} className='justify-self-center'>
          Show more trips
        </Button>
      ) : null}
    </section>
  );
}

/**
 * Every trip on a map, a page of its own (21 Dec 2026, the user's wish: "a new page for all trips",
 * where the trip page's "All trips" goes; the map's trips panel has a button to it too):
 * /maps/:mapId/trips, for anyone on the map (never through a share link), and your own map's at
 * /trips (found as /map finds it: the footer's "Trips", the same day). Its top is the account
 * page's, on the page's own paper: the way back to the map, the map's name between gold lines, the
 * h1, the gold swash and how many trips; then "Coming up" (on the go first, then the planned ones
 * soonest first) and "Past trips" (newest first; utils/trips/tripList.js), each trip a ticket
 * (MapTripTicket), ten to a group at first, then "Show more trips" (1 Jan 2027). The list was fetched as a trip's page opened (useMapTripList), so it usually
 * shows at once and is asked again quietly; else the trips' loading stamp. At its foot, every page's
 * banner back to the map (TripsBackToMap; the same day, the user's wish).
 */
function MapTripsPage() {
  const { mapId: routeMapId } = useParams();
  const ownMap = !routeMapId;
  const defaultMap = useDefaultMap(ownMap);
  const mapId = routeMapId || defaultMap.mapId;
  const headingId = useId();
  const list = useMapTripList(mapId, { enabled: Boolean(mapId) });
  const { trips, map } = list;
  // Your own map's: none to open, or the list of maps couldn't be read
  const lookupError = ownMap && !mapId ? (defaultMap.noMap ? 'You don’t have a map yet.' : defaultMap.error) : null;
  const error = lookupError || list.error;
  // The map whose trips are open is the one every page with no map in its address opens
  useRememberLastMap(map?.id || null);
  const groups = trips ? tripListGroups(trips) : [];

  return (
    <>
      <AppPageHead route={ownMap ? TRIPS_PAGE_URL : MAP_TRIPS_PAGE_URL} title={map ? `Trips: ${map.name}` : undefined} />
      <AppPageShell
        width='max-w-[104rem]'
        mainProps={{ 'aria-labelledby': headingId, 'aria-describedby': trips ? `${headingId}-summary` : undefined, 'aria-busy': !trips && !error ? 'true' : undefined }}
      >
        <div className={`grid gap-10 ${UNDER_HERO_WIDTH}`} data-map-trips=''>
          <header className='ground-inset grid justify-items-start gap-3 text-ground-ink' data-map-trips-header=''>
            <Link to={ownMap ? MAP_PAGE_URL : mapPath(mapId)} className={`${BACK_LINK} mb-2`} data-map-trips-back=''>
              <PlaneArrow way='left' className={BACK_ICON} />
              Back to the map
            </Link>
            {map ? (
              // Its words the ground's ink, as the account page's (the ground's gold, light mode's muted
              // gold, is for its lines: as words on the cream paper it's 2.6:1)
              <LinedKicker size='small' line='bg-ground-gold'>
                {map.name}
              </LinedKicker>
            ) : null}
            <h1 id={headingId} className='text-5xl font-bold uppercase leading-none tracking-wide text-ground-title sm:text-6xl'>
              All trips
            </h1>
            <GoldSwash className='h-4 w-44 text-ground-gold sm:w-56' />
            {trips ? (
              <p id={`${headingId}-summary`} className='text-lg' data-map-trips-summary=''>
                {tripsSummary(groups)}
              </p>
            ) : null}
          </header>

          {error ? (
            <div className='atlas-card grid gap-3 px-6 py-5'>
              <InlineAlert>{error}</InlineAlert>
              {ownMap && defaultMap.noMap ? (
                <Link to={WELCOME_PAGE_URL} className='justify-self-start font-medium underline underline-offset-2'>
                  Set up my map
                </Link>
              ) : null}
            </div>
          ) : !trips ? (
            // The trips' loading stamp, never a plain spinner
            <ListLoading icon={<FaSuitcaseRolling />} words='Loading the trips…' data-list-loading='trips' />
          ) : groups.length ? (
            groups.map((group) => <TripGroup key={group.key} group={group} />)
          ) : (
            <p className='atlas-card px-6 py-5' data-map-trips-empty=''>
              Trips planned or taken on this map show up here.
            </p>
          )}
          {/* Every page's banner back to the map, once the trips are in (21 Dec 2026, the user's wish) */}
          {trips && map && !error ? <TripsBackToMap map={map} ownMap={ownMap} /> : null}
        </div>
      </AppPageShell>
    </>
  );
}

export default MapTripsPage;
