import React, { Suspense, lazy, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaPen, FaShareAlt, FaTrashAlt } from 'react-icons/fa';
import { FiArrowLeft, FiCalendar, FiCheck, FiClock, FiList, FiNavigation } from 'react-icons/fi';
// Api
import { putTripTravellers, updateTrip } from '@/api/travelApi';
// Constants
import { mapPath } from '@/utils/constants/routes';
// Components
import TripTravellerChips from './TripTravellerChips';
import Button from '@/components/common/Button';
import GoldSwash from '@/components/common/GoldSwash';
import InlineAlert from '@/components/common/InlineAlert';
import LinedKicker from '@/components/common/LinedKicker';
import PaperCard from '@/components/common/PaperCard';
import MapIconButton from '@/components/map/MapIconButton';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
// Utils
import { TRIP_STATUS_LABELS, tripPeopleLabel } from '@/utils/trips/tripStatus';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { NAVY_PILL, NAVY_PILL_ICON } from '@/utils/layout/navyPill';

// The editors' form, loaded when editing starts: share links never download it (19 Nov 2026, the audit)
const TripForm = lazy(() => import('./TripForm'));

// What someone added to the trip (not its owner) may do, after the dates
const ROLE_SUMMARY = { EDITOR: 'You can edit', VIEWER: 'You can view' };

// The way back to the map and "All trips": the passport's and the bucket list's navy pills on the
// page's ground, a size smaller (19 Dec 2026)
const TOP_LINK = `${NAVY_PILL} px-4! py-2! text-sm!`;
const TOP_ICON = `${NAVY_PILL_ICON} h-4!`;

// The status's tag above the title, each with its mark
const STATUS_ICONS = { PLANNED: FiClock, ACTIVE: FiNavigation, COMPLETED: FiCheck };

// The trip's top, in one reading order, everything lined up on the left (15 Dec 2026, the user's
// wish: "so ugly. and badly arranged"). Since 19 Dec 2026 (the user's wish: "The header needs
// restyling as well to match the theme. Check out the other pages") it's drawn as the other pages'
// tops are, on the page's own paper with no card round it (the account page's, AccountPageHeader):
// the way back to its map and "All trips" as navy pills, with the editors' pencil and bin at the
// far right; the status between gold lines (LinedKicker); the title (the page's h1) large in bold
// capitals; the gold swash; the dates with a calendar; the notes; then, beside the title from sm
// (under it on a phone), the Travel Desk and Share. Its words are the ground's: navy on light
// mode's paper, cream on dark mode's leather. Under it, on a card of its own (`data-trip-people`):
// who's on it, in the trip's tense ("Who went"), its words and names on one row (15 Dec 2026, the
// user's wishes); editors edit the trip there, so the h1 stays; the buttons go while the form shows.
// Every change hands back the whole trip. Beside the way back, "All trips" (`onShowTrips`) lists
// the map's other trips (15 Dec 2026, the user's report: "im stuck on this one page").
// `locked`: an editor whose email address isn't verified yet; the note says why the buttons are missing.
// `travelDesk`: the Travel Desk's button, for everyone (share-link visitors too).
function TripHeader({ trip, canEdit, locked = false, linkToMap = true, onChanged, onShare, onDelete, onShowTrips = null, travelDesk = null }) {
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState(null);
  const [savingTravellers, setSavingTravellers] = useState(false);

  const changeTravellers = async (travellerIds) => {
    setSavingTravellers(true);
    setError(null);
    try {
      const { trip: updated } = await putTripTravellers(trip.id, travellerIds);
      onChanged(updated);
    } catch (err) {
      setError(err.friendlyMessage || 'That change could not be saved.');
    } finally {
      setSavingTravellers(false);
    }
  };

  const backLink = linkToMap && trip.canOpenMap && trip.mapName;
  // Only the map's owner and editors may delete it (the server's canDelete); not someone added to the trip alone
  const canDelete = canEdit && trip.canDelete && onDelete;
  const tools = !editing && (canEdit || canDelete);
  const shared = !editing && (travelDesk || onShare);
  const dates = tripDatesOf(trip);
  const role = ROLE_SUMMARY[trip.role] || null;
  const StatusIcon = STATUS_ICONS[trip.status] || FiCheck;

  const people = editing || trip.travellers?.length || error || locked;

  return (
    <div className='grid gap-6' data-trip-top=''>
      <header className='grid gap-5 pt-2 text-ground-ink' data-trip-header=''>
        {backLink || tools ? (
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
            {backLink ? (
              <nav aria-label='Trips' className='grid justify-items-start gap-x-3 gap-y-2 sm:grid-flow-col sm:justify-start' data-trip-nav=''>
                <Link to={mapPath(trip.mapId)} className={TOP_LINK}>
                  <FiArrowLeft aria-hidden='true' className={TOP_ICON} />
                  Back to {trip.mapName}
                </Link>
                {onShowTrips ? (
                  <button type='button' onClick={onShowTrips} aria-haspopup='dialog' className={TOP_LINK} data-all-trips=''>
                    <FiList aria-hidden='true' className={TOP_ICON} />
                    All trips
                  </button>
                ) : null}
              </nav>
            ) : (
              <span />
            )}
            {tools ? (
              <div className='grid grid-flow-col gap-2' data-trip-tools=''>
                {canEdit ? (
                  <MapIconButton quiet small label='Edit trip' onClick={() => setEditing(true)} data-trip-edit=''>
                    <FaPen aria-hidden='true' />
                  </MapIconButton>
                ) : null}
                {canDelete ? (
                  <MapIconButton danger small label='Delete trip' onClick={onDelete} data-trip-delete=''>
                    <FaTrashAlt aria-hidden='true' />
                  </MapIconButton>
                ) : null}
              </div>
            ) : null}
          </div>
        ) : null}

        <div className={`grid items-end gap-5 ${shared ? 'sm:grid-cols-[minmax(0,1fr)_auto]' : ''}`}>
          <div className='grid min-w-0 justify-items-start gap-3'>
            <LinedKicker size='small' line='bg-ground-gold' className='text-ground-gold'>
              <span className='grid grid-flow-col items-center gap-2' data-trip-status={trip.status}>
                <StatusIcon aria-hidden='true' />
                {TRIP_STATUS_LABELS[trip.status]}
              </span>
            </LinedKicker>
            <h1
              id='trip-title'
              className='max-w-full text-4xl font-bold uppercase leading-none tracking-wide text-balance break-words text-ground-title sm:text-6xl'
            >
              {trip.title}
            </h1>
            <GoldSwash className='h-4 w-44 text-ground-gold sm:w-56' />
            {dates || role ? (
              <p className='grid grid-flow-col items-center justify-start gap-2 text-lg' data-trip-dates=''>
                {dates ? <FiCalendar aria-hidden='true' className='text-ground-gold' /> : null}
                <span>{[dates, role].filter(Boolean).join(' · ')}</span>
              </p>
            ) : null}
            {trip.description && !editing ? <p className='max-w-prose whitespace-pre-line'>{trip.description}</p> : null}
          </div>
          {shared ? (
            <div className='grid grid-flow-col justify-start gap-2' data-trip-actions=''>
              {travelDesk}
              {onShare ? (
                <Button quiet onClick={onShare}>
                  <FaShareAlt aria-hidden='true' />
                  Share
                </Button>
              ) : null}
            </div>
          ) : null}
        </div>
      </header>

      {people ? (
        <PaperCard as='div' className='paper-fields' bodyClassName='gap-5' data-trip-people=''>
          {editing ? (
            <section className='grid gap-3' aria-labelledby='trip-edit-heading'>
              <h2 id='trip-edit-heading' className='text-xl uppercase tracking-wide text-atlas-title'>
                Edit trip
              </h2>
              <Suspense fallback={null}>
                <TripForm
                  initial={trip}
                  showTravellers={false}
                  submitLabel='Save trip'
                  onCancel={() => setEditing(false)}
                  onSubmit={async (body) => {
                    const { trip: updated } = await updateTrip(trip.id, body);
                    onChanged(updated);
                    setEditing(false);
                  }}
                />
              </Suspense>
            </section>
          ) : (
            <>
              <TripTravellerChips
                travellers={trip.travellers}
                selectedIds={trip.travellerIds || []}
                onChange={canEdit ? changeTravellers : undefined}
                disabled={savingTravellers}
                legend={tripPeopleLabel(trip.status)}
                inline
              />
              <InlineAlert>{error}</InlineAlert>
              {locked ? <VerifyFirstNote action='change this trip, its stops, moments or photos' /> : null}
            </>
          )}
        </PaperCard>
      ) : null}
    </div>
  );
}

export default TripHeader;
