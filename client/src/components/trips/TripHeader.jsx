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
import InlineAlert from '@/components/common/InlineAlert';
import PaperCard from '@/components/common/PaperCard';
import MapIconButton from '@/components/map/MapIconButton';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
// Utils
import { TRIP_STATUS_LABELS, tripPeopleLabel } from '@/utils/trips/tripStatus';
import { tripDatesOf } from '@/utils/trips/tripDates';

// The editors' form, loaded when editing starts: share links never download it (19 Nov 2026, the audit)
const TripForm = lazy(() => import('./TripForm'));

// What someone added to the trip (not its owner) may do, after the dates
const ROLE_SUMMARY = { EDITOR: 'You can edit', VIEWER: 'You can view' };

// The way back to the map and "All trips", gold underlined words with an icon
const TOP_LINK = 'grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm text-atlas-gold underline underline-offset-4 hover:no-underline';

// The status's tag above the title, each with its mark
const STATUS_ICONS = { PLANNED: FiClock, ACTIVE: FiNavigation, COMPLETED: FiCheck };

// The trip's title card, in one reading order, everything lined up on the left (15 Dec 2026, the
// user's wish: "so ugly. and badly arranged": a centred title over left-aligned parts, the way
// back under it, the buttons on a row of their own under a dashed line). From the top: the way
// back to its map, with the editors' pencil and bin at the far right; the status as a small tag;
// the title (the page's h1) in gold capitals; the dates with a calendar; the notes; then, beside
// the title from sm (under it on a phone), the Travel Desk and Share; a gold rule; who's on it, in
// the trip's tense ("Who went"), its words and names on one row (15 Dec 2026, the user's wishes).
// Editors edit it in the same card, so the h1 stays; the buttons go while the form shows.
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

  const header = (
    <header className='grid gap-4 px-6 pt-6 sm:px-8' data-trip-header=''>
      {backLink || tools ? (
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
          {backLink ? (
            <nav aria-label='Trips' className='grid justify-items-start gap-x-6 gap-y-2 sm:grid-flow-col sm:justify-start' data-trip-nav=''>
              <Link to={mapPath(trip.mapId)} className={TOP_LINK}>
                <FiArrowLeft aria-hidden='true' />
                Back to {trip.mapName}
              </Link>
              {onShowTrips ? (
                <button type='button' onClick={onShowTrips} aria-haspopup='dialog' className={TOP_LINK} data-all-trips=''>
                  <FiList aria-hidden='true' />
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

      <div className={`grid items-end gap-4 ${shared ? 'sm:grid-cols-[minmax(0,1fr)_auto]' : ''}`}>
        <div className='grid min-w-0 justify-items-start gap-2'>
          <p
            className='grid grid-flow-col items-center gap-1.5 rounded-full border border-atlas-gold-muted px-2.5 py-0.5 text-2xs uppercase tracking-wider text-atlas-gold'
            data-trip-status={trip.status}
          >
            <StatusIcon aria-hidden='true' />
            {TRIP_STATUS_LABELS[trip.status]}
          </p>
          <h1 id='trip-title' className='text-3xl uppercase leading-tight tracking-wide text-balance text-atlas-title sm:text-4xl'>
            {trip.title}
          </h1>
          {dates || role ? (
            <p className='grid grid-flow-col items-center justify-start gap-2 text-sm text-atlas-muted' data-trip-dates=''>
              {dates ? <FiCalendar aria-hidden='true' className='text-atlas-gold' /> : null}
              <span>{[dates, role].filter(Boolean).join(' · ')}</span>
            </p>
          ) : null}
          {trip.description && !editing ? <p className='max-w-prose whitespace-pre-line pt-1'>{trip.description}</p> : null}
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
      <span aria-hidden='true' className='atlas-rule h-px' />
    </header>
  );

  return (
    <PaperCard aria-labelledby='trip-title' className='paper-fields' bodyClassName='gap-5' header={header}>
      {editing ? (
        <section className='grid gap-3' aria-labelledby='trip-edit-heading'>
          <h2 id='trip-edit-heading' className='font-travel text-xl uppercase tracking-wide text-poster-red-deep'>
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
  );
}

export default TripHeader;
