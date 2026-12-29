import React, { Suspense, lazy, useId, useState } from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaPen, FaPlus, FaShareAlt, FaTrashAlt } from 'react-icons/fa';
import { FiCalendar, FiCheck, FiClock, FiGlobe, FiList, FiMapPin, FiNavigation, FiSend, FiUsers } from 'react-icons/fi';
import { IoClose } from 'react-icons/io5';
// Api
import { putTripTravellers, updateTrip } from '@/api/travelApi';
// Constants
import { mapPath } from '@/utils/constants/routes';
// Styles: the people ticket's (stub-ticket)
import '@/styles/stubTicket.css';
// Components
import TripTravellerChips from './TripTravellerChips';
import TripCompanionField, { CompanionTags } from './TripCompanions';
import TicketPartHeading from '@/components/common/TicketPartHeading';
import TripHeroPrint from './TripHeroPrint';
import Button from '@/components/common/Button';
import GoldSwash from '@/components/common/GoldSwash';
import InlineAlert from '@/components/common/InlineAlert';
import LinedKicker from '@/components/common/LinedKicker';
import PaperCard from '@/components/common/PaperCard';
import PlaneArrow from '@/components/common/PlaneArrow';
import MapIconButton from '@/components/map/MapIconButton';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
// Utils
import { TRIP_STATUS_LABELS, tripPeopleLabel } from '@/utils/trips/tripStatus';
import { tripDatesOf } from '@/utils/trips/tripDates';
import { tripPlacesWords } from '@/utils/trips/tripPlaces';
import { NAVY_PILL, NAVY_PILL_ICON } from '@/utils/layout/navyPill';

// The editors' form, loaded when editing starts: share links never download it (19 Nov 2026, the audit)
const TripForm = lazy(() => import('./TripForm'));

// What someone added to the trip (not its owner) may do, after the dates
const ROLE_SUMMARY = { EDITOR: 'You can edit', VIEWER: 'You can view' };

// The way back to the map and "All trips": the passport's and the bucket list's navy pills on the
// page's ground, a size smaller (19 Dec 2026)
const TOP_LINK = `${NAVY_PILL} px-4! py-2! text-sm!`;
const TOP_ICON = `${NAVY_PILL_ICON} h-4!`;

// A notch punched in the people ticket's edge where its perforation meets it
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold-muted atlas-navy';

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
// mode's paper, cream on dark mode's navy. Under it, a ticket (`data-trip-people`; 20 Dec 2026,
// the user's wish: "merge these two and style them better"): who's on it, in the trip's tense
// ("Who went"), then beside it from lg (under it before), behind a dashed perforation punched at
// both ends, `myMaps` (TripMyMaps: the trip on your own maps), each half headed by its icon on a
// gold rubber stamp. Editors edit the trip on a card of its own in the ticket's place
// (`data-trip-edit-card`), so the h1 stays; the buttons go while the form shows.
// Every change hands back the whole trip. Beside the way back, "All trips" (`tripsHref`) opens the
// map's trips page (15 Dec 2026, the user's report: "im stuck on this one page"; a dialog until 21
// Dec 2026, the user's wish: "a new page for all trips. That we go to if we click the button on the
// individual trip page").
// `locked`: an editor whose email address isn't verified yet; the note says why the buttons are missing.
// `travelDesk`: the Travel Desk's button, for everyone (share-link visitors too); it draws nothing
// while there are no partner offers for the trip, and the row goes with it when there's no Share.
// `picture`: one of the trip's photos (hooks/useTripHeroPhoto.js), on a print beside the title from
// lg, under it before (21 Dec 2026, the user's wish: "a image on the right in the hero taken from the
// trips photo list, a random one each time"); none while it's editing or there's none.
function TripHeader({ trip, canEdit, locked = false, linkToMap = true, onChanged, onShare, onSendCopy = null, onDelete, tripsHref = null, travelDesk = null, myMaps = null, picture = null }) {
  const [editing, setEditing] = useState(false);
  const [error, setError] = useState(null);
  const [savingTravellers, setSavingTravellers] = useState(false);
  // The box for someone who came along, opened by the "Who went" heading's round plus
  const [addingCompanion, setAddingCompanion] = useState(false);
  const companionFieldId = useId();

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

  // The people who came along who aren't on the map, the whole list (21 Dec 2026, the user's
  // wish); false when it couldn't be saved, so the box keeps the name typed
  const changeCompanions = async (companions) => {
    setSavingTravellers(true);
    setError(null);
    try {
      const { trip: updated } = await updateTrip(trip.id, { companions });
      onChanged(updated);
      return true;
    } catch (err) {
      setError(err.friendlyMessage || 'That change could not be saved.');
      return false;
    } finally {
      setSavingTravellers(false);
    }
  };

  const backLink = linkToMap && trip.canOpenMap && trip.mapName;
  // Only the map's owner and editors may delete it (the server's canDelete); not someone added to the trip alone
  const canDelete = canEdit && trip.canDelete && onDelete;
  const tools = !editing && (canEdit || canDelete);
  const shared = !editing && (travelDesk || onShare);
  const shown = !editing && Boolean(picture);
  const dates = tripDatesOf(trip);
  const role = ROLE_SUMMARY[trip.role] || null;
  const StatusIcon = STATUS_ICONS[trip.status] || FiCheck;
  // Where it went, under the title: its stops' places and their continents (21 Dec 2026)
  const places = tripPlacesWords(trip.stops);
  const companions = trip.companions || [];

  // Who's on it, while not editing, and for its editors the round plus to add someone who came
  // along who isn't on the map; the ticket also holds the trip on your own maps (`myMaps`)
  const who = !editing && Boolean(trip.travellers?.length || companions.length || canEdit || error || locked);
  const peopleLabel = tripPeopleLabel(trip.status);
  const ticket = who || Boolean(myMaps);

  return (
    <div className='grid gap-6' data-trip-top=''>
      <header className='grid gap-5 pt-2 text-ground-ink' data-trip-header=''>
        {backLink || tools ? (
          <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
            {backLink ? (
              <nav aria-label='Trips' className='grid justify-items-start gap-x-3 gap-y-2 sm:grid-flow-col sm:justify-start' data-trip-nav=''>
                <Link to={mapPath(trip.mapId)} className={TOP_LINK}>
                  <PlaneArrow way='left' className={TOP_ICON} />
                  Back to {trip.mapName}
                </Link>
                {tripsHref ? (
                  <Link to={tripsHref} className={TOP_LINK} data-all-trips=''>
                    <FiList aria-hidden='true' className={TOP_ICON} />
                    All trips
                  </Link>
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

        <div className={`grid items-center gap-8 ${shown ? 'lg:grid-cols-[minmax(0,1fr)_minmax(0,26rem)] lg:gap-12' : ''}`}>
        <div className={`grid items-end gap-5 ${shared && !shown ? 'sm:grid-cols-[minmax(0,1fr)_auto]' : ''}`}>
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
            {places ? (
              <p className='grid grid-cols-[auto_minmax(0,1fr)] items-baseline gap-x-2 text-lg' data-trip-places=''>
                <FiMapPin aria-hidden='true' className='translate-y-0.5 text-ground-gold' />
                <span>
                  <span data-trip-countries=''>{places.places}</span>
                  {places.continents ? (
                    <>
                      <span aria-hidden='true' className='px-2 text-ground-gold'>
                        ·
                      </span>
                      <span className='sr-only'>, in </span>
                      <span data-trip-continents=''>
                        <FiGlobe aria-hidden='true' className='me-1.5 inline align-[-0.125em] text-ground-gold' />
                        {places.continents}
                      </span>
                    </>
                  ) : null}
                </span>
              </p>
            ) : null}
            {dates || role ? (
              <p className='grid grid-flow-col items-center justify-start gap-2 text-lg' data-trip-dates=''>
                {dates ? <FiCalendar aria-hidden='true' className='text-ground-gold' /> : null}
                <span>{[dates, role].filter(Boolean).join(' · ')}</span>
              </p>
            ) : null}
            {trip.description && !editing ? <p className='max-w-prose whitespace-pre-line'>{trip.description}</p> : null}
          </div>
          {shared ? (
            <div className='grid grid-flow-col justify-start gap-2 empty:hidden' data-trip-actions=''>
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
        {shown ? <TripHeroPrint photo={picture} tripTitle={trip.title} /> : null}
        </div>
      </header>

      {editing ? (
        <PaperCard as='div' bodyClassName='gap-5' data-trip-edit-card=''>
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
        </PaperCard>
      ) : null}

      {ticket ? (
        <div
          className={`stub-ticket relative grid overflow-hidden ${who && myMaps ? 'lg:grid-cols-[minmax(0,1fr)_minmax(0,1.6fr)]' : ''}`}
          data-trip-people=''
        >
          {who ? (
            <div className='grid content-start gap-4 px-6 py-6 sm:px-8' data-trip-people-part='who'>
              {/* The chips' own legend names them; this is its picture. Beside it, for the trip's
                  editors, the round plus to add someone who came along who isn't on the map (21
                  Dec 2026, the user's wish), a red cross while its box is open */}
              {trip.travellers?.length || companions.length || canEdit ? (
                <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3'>
                  <TicketPartHeading aria-hidden='true' icon={<FiUsers />}>
                    {peopleLabel}
                  </TicketPartHeading>
                  {canEdit ? (
                    <MapIconButton
                      quiet={!addingCompanion}
                      danger={addingCompanion}
                      small
                      label={addingCompanion ? 'Stop adding people' : 'Add someone who came along'}
                      expanded={addingCompanion}
                      controls={addingCompanion ? companionFieldId : undefined}
                      onClick={() => setAddingCompanion((on) => !on)}
                      data-trip-add-companion={addingCompanion ? 'cancel' : ''}
                    >
                      {addingCompanion ? <IoClose aria-hidden='true' /> : <FaPlus aria-hidden='true' />}
                    </MapIconButton>
                  ) : null}
                </div>
              ) : null}
              <TripTravellerChips
                travellers={trip.travellers}
                selectedIds={trip.travellerIds || []}
                onChange={canEdit ? changeTravellers : undefined}
                disabled={savingTravellers}
                legend={peopleLabel}
                legendClassName='sr-only'
              >
                {companions.length ? (
                  <CompanionTags names={companions} onChange={canEdit ? changeCompanions : undefined} saving={savingTravellers} />
                ) : null}
              </TripTravellerChips>
              {canEdit && addingCompanion ? (
                <TripCompanionField id={companionFieldId} names={companions} onChange={changeCompanions} saving={savingTravellers} />
              ) : null}
              {/* A copy for someone who was there, for the map's owner and co-owners (docs/API.md
                  "Sending a trip"; 25 Dec 2026, the user's wish) */}
              {onSendCopy ? (
                <Button small quiet onClick={onSendCopy} className='justify-self-start'>
                  <FiSend aria-hidden='true' />
                  Send a copy
                </Button>
              ) : null}
              <InlineAlert>{error}</InlineAlert>
              {locked ? <VerifyFirstNote action='change this trip, its stops, moments or photos' /> : null}
            </div>
          ) : null}
          {myMaps ? (
            <div
              className={`relative grid px-6 py-6 sm:px-8 ${who ? 'border-t-2 border-dashed border-atlas-gold-muted lg:border-l-2 lg:border-t-0' : ''}`}
              data-trip-people-maps=''
            >
              {who ? (
                <>
                  {/* Punched where the perforation meets the ticket's edge, showing the page's ground */}
                  <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} data-ticket-notch='' />
                  <span
                    aria-hidden='true'
                    className={`${NOTCH} -right-2.5 -top-2.5 lg:-bottom-2.5 lg:-left-2.5 lg:right-auto lg:top-auto`}
                    data-ticket-notch=''
                  />
                </>
              ) : null}
              {myMaps}
            </div>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}

export default TripHeader;
