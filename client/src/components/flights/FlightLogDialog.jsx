import React, { useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
// Icons
import { FaChevronDown, FaPlane, FaPlus, FaTrashAlt } from 'react-icons/fa';
import { FiX } from 'react-icons/fi';
// Api
import { addFlights, deleteFlight } from '@/api/flightsApi';
import { createStop, createTrip } from '@/api/travelApi';
// Components
import Modal from '@/components/common/Modal';
import InlineAlert from '@/components/common/InlineAlert';
import ConfirmModal from '@/components/modals/ConfirmModal';
import MapIconButton from '@/components/map/MapIconButton';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import FlightAddForm from './FlightAddForm';
import AirportStamp from './AirportStamp';
// Utils
import { countryName } from '@/utils/map/countries';
import { airportFrom, loadAirports, loadedAirports } from '@/utils/flights/airports';
import { fetchFlightLog, keptFlightLog, loadFlightLog } from '@/utils/flights/flightLogCache';
import { distanceParts, distanceWords, firstFlownByAirport, flightCode } from '@/utils/flights/flightLog';
import { distanceLike } from '@/utils/map/distanceComparisons';
// Hooks
import useDistanceUnit from '@/hooks/useDistanceUnit';
// Styles
import '@/styles/stubTicket.css';
import { formatDay } from '@/utils/functions/dates';

const word = (n, one, many) => `${n.toLocaleString('en-GB')} ${n === 1 ? one : many}`;

// The sections folded away (25 Nov 2026, the user's wish: the airports and the flights each fold
// under an arrow on the right), kept for the rest of the visit, as the badges' groups are
export const FLIGHT_LOG_CLOSED_KEY = 'mpv:flightLogClosed';
const closedForVisit = () => {
  try {
    const saved = JSON.parse(sessionStorage.getItem(FLIGHT_LOG_CLOSED_KEY) || '[]');
    return Array.isArray(saved) ? saved.filter((id) => typeof id === 'string') : [];
  } catch {
    return [];
  }
};

/**
 * One of the log's sections that folds away: its heading is the button, the name on the left and
 * an arrow on the far right, pointing down while it's open and to the side once it's closed.
 * `extra` goes just after the name, on the left ("Flights taken"'s round plus; 22 Dec 2026, the
 * user's wish: "put the add button next to the text on the left"), the arrow still at the far
 * right: the heading's button spans the whole row as a subgrid (name, the extra's room, the rest,
 * the arrow), and the extra sits over it in its own column, so the row still folds wherever else
 * it's pressed. `rowProps` go on that row. `buttonRef` is the heading's button, where the focus
 * goes once a flight is deleted (its bin goes with it).
 */
function FoldSection({ id, title, open, onToggle, extra = null, rowProps = {}, gap = 'gap-2', buttonRef = null, children }) {
  const headingId = useId();
  const bodyId = `${headingId}-body`;
  return (
    <section className={`grid ${gap}`} aria-labelledby={headingId} data-flight-section={id}>
      <div className={`grid items-center gap-2 border-b-2 border-dashed border-poster-brown/40 ${extra ? 'grid-cols-[auto_auto_minmax(0,1fr)_auto]' : ''}`} {...rowProps}>
        <h3 id={headingId} className={`grid font-travel text-lg uppercase tracking-wide text-colour9 ${extra ? 'col-span-full row-start-1 grid-cols-subgrid' : ''}`}>
          <button
            ref={buttonRef}
            type='button'
            aria-expanded={open}
            aria-controls={bodyId}
            onClick={onToggle}
            className={`grid min-h-9 w-full items-center gap-2 pb-1 text-left uppercase ${extra ? 'col-span-full grid-cols-subgrid' : 'grid-cols-[minmax(0,1fr)_auto]'}`}
          >
            <span className={extra ? 'col-start-1' : ''}>{title}</span>
            {/* Down to open, up to close (27 Nov 2026, the user's wish, as the badges' groups) */}
            <FaChevronDown aria-hidden='true' className={`text-sm transition-transform motion-reduce:transition-none ${extra ? 'col-start-4' : ''} ${open ? 'rotate-180' : ''}`} />
          </button>
        </h3>
        {extra ? <span className='relative z-[1] col-start-2 row-start-1 grid pb-1'>{extra}</span> : null}
      </div>
      <div id={bodyId} hidden={!open} className={`grid ${gap}`}>
        {children}
      </div>
    </section>
  );
}

// A ticket on the log's navy: the atlas's raised navy into its deep one, a fine gold edge and a
// dashed line inside it (the site's tickets, styles/stubTicket.css)
const TICKET = 'relative grid overflow-hidden rounded-xl border border-atlas-gold-muted bg-linear-to-br from-atlas-raised to-atlas-deep';
const TICKET_LABEL = 'text-2xs font-bold uppercase tracking-xl text-atlas-gold';

// One of the log's numbers as a ticket stub: its label in small gold capitals, the number, a small
// word after it ("miles"), a line under it ("About as far as the Moon")
function TotalStub({ label, value, unit = null, note = null }) {
  return (
    <div className={`${TICKET} content-start gap-1 px-4 py-3 outline-1 -outline-offset-4 outline-dashed outline-atlas-gold-muted/60`} data-flight-total=''>
      <dt className={TICKET_LABEL}>{label}</dt>
      <dd className='font-travel text-2xl leading-none text-atlas-gold-bright'>
        {value}
        {unit ? <span className='font-main text-sm text-atlas-muted'> {unit}</span> : null}
      </dd>
      {note ? <dd className='text-xs text-atlas-muted'>{note}</dd> : null}
    </div>
  );
}

// The log's numbers as four ticket stubs (22 Dec 2026, the user's pick from the design lab; the
// statistics panel's tiles since 15 Dec 2026 until then), the distance flown in the map's unit
// alone (Settings chooses it) and what it's like ("About twice round the world":
// distanceComparisons.js; 24 Nov 2026)
function FlightTotals({ totals, unit }) {
  const flown = distanceParts(totals.distanceKm, unit);
  return (
    <dl className='grid grid-cols-2 gap-3 sm:grid-cols-4' data-flight-totals>
      <TotalStub label='Flights' value={totals.flights.toLocaleString('en-GB')} />
      <TotalStub label='Flown' value={flown.value} unit={flown.unit} note={totals.distanceKm ? distanceLike(totals.distanceKm) : null} />
      <TotalStub label='Airports' value={totals.airports.length.toLocaleString('en-GB')} />
      <TotalStub label='Airlines' value={totals.airlines.toLocaleString('en-GB')} />
    </dl>
  );
}

// The punched notches where a pass's perforation meets its edge, top and bottom
const NOTCH = 'stub-ticket-notch absolute left-[calc(var(--stub)-1px-0.625rem)] z-[2] size-5 rounded-full';

/**
 * A flight as a slim boarding pass (22 Dec 2026, the user's pick from the design lab): on a stub
 * behind a punched perforation, its flight ("JL 44", else "Flown") and the day; then the two
 * airports' codes large, each with its city under it, a plane on a dashed line between them with
 * the distance under it (not on a phone, where the room is the codes'); then, for an editor, the
 * red bin (`onDelete`). For the eye only: in words, it's said as a line ("LHR to FCO · BA 548") and
 * the day, the cities and the distance under it.
 */
function FlightPass({ flight, from, to, unit, onDelete = null }) {
  const code = flightCode(flight);
  const day = formatDay(flight.flownOn);
  const fromCity = from?.city || flight.from;
  const toCity = to?.city || flight.to;
  const distance = distanceWords(flight.distanceKm, unit);
  return (
    <li className={`${TICKET} grid-cols-[var(--stub)_minmax(0,1fr)_auto] items-center [--stub:4.75rem] sm:[--stub:6rem]`} data-flight={`${flight.from}-${flight.to}`}>
      <span aria-hidden='true' className='grid h-full content-center justify-items-center gap-0.5 border-r-2 border-dashed border-atlas-gold-muted px-1 py-3 text-center text-atlas-gold' data-flight-stub=''>
        <span className={TICKET_LABEL}>{code ? 'Flight' : 'Flown'}</span>
        {code ? <span className='font-travel text-lg leading-none'>{code}</span> : null}
        <span className='text-2xs text-atlas-muted'>{day}</span>
      </span>
      <span aria-hidden='true' className='grid grid-cols-[minmax(0,auto)_minmax(1.5rem,1fr)_minmax(0,auto)] items-center gap-2 px-3 py-3' data-flight-route=''>
        <span className='grid min-w-0'>
          <span className='font-travel text-xl leading-none text-atlas-cream sm:text-3xl'>{flight.from}</span>
          <span className='truncate text-2xs text-atlas-muted'>{fromCity}</span>
        </span>
        <span className='grid justify-items-center gap-0.5'>
          <span className='grid w-full grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-1 text-atlas-gold'>
            <span className='border-t border-dashed border-atlas-gold-muted' />
            <FaPlane />
            <span className='border-t border-dashed border-atlas-gold-muted' />
          </span>
          <span className='hidden text-2xs text-atlas-muted sm:block'>{distance}</span>
        </span>
        <span className='grid min-w-0 text-right'>
          <span className='font-travel text-xl leading-none text-atlas-cream sm:text-3xl'>{flight.to}</span>
          <span className='truncate text-2xs text-atlas-muted'>{toCity}</span>
        </span>
      </span>
      {/* "to", never a typed arrow: a screen reader said "LHR right arrow FCO" (2 Jan 2027, the
          browser test run's finding 25); the delete button says "to" too */}
      <span className='sr-only'>
        <span>
          {flight.from} to {flight.to}
          {code ? ` · ${code}` : ''}
        </span>{' '}
        <span>
          {day} · {fromCity} to {toCity} · {distance}
        </span>
      </span>
      {onDelete ? (
        <span className='grid pr-3'>
          <MapIconButton danger small label={`Delete the flight ${flight.from} to ${flight.to}, ${day}`} onClick={onDelete} data-flight-delete=''>
            <FaTrashAlt aria-hidden='true' />
          </MapIconButton>
        </span>
      ) : null}
      <span aria-hidden='true' className={`${NOTCH} top-[-0.625rem]`} />
      <span aria-hidden='true' className={`${NOTCH} bottom-[-0.625rem]`} />
    </li>
  );
}

/**
 * The flight log (23 Nov 2026, the user's wish; docs/API.md "Flights"): from the statistics and
 * the trips panel. Its numbers (flights, distance, airports, airlines) as ticket stubs, each flight
 * taken as a boarding pass (FlightPass), then the airports collected as stamps (AirportStamp),
 * the two folding away (FoldSection): the user's pick from the design lab on 22 Dec 2026 ("the flights
 * taken section from number 3, the airports collected from number 1 and the stats section from
 * number 3"). For an editor (`canEdit`, verified: `canAdd`), the plus on "Flights taken" adds
 * flights from a boarding pass, its text or typed (FlightAddForm), which fills in the trip and the
 * countries.
 * `onSetVisit(code, status)` marks a place; `onChanged()` reloads the map's trips and visits.
 * The map page loads the log, and the airports when it has flights, behind its loading screen
 * (utils/flights/flightLogCache.js; 8 Dec 2026, the user's wish), so it opens with them at once
 * and asks for the log again quietly.
 */
function FlightLogDialog({ mapId, trips = [], visitsByCode = {}, splitUk = false, canEdit = false, canAdd = false, onSetVisit, onChanged, onClose }) {
  const unit = useDistanceUnit();
  const [log, setLog] = useState(() => keptFlightLog(mapId));
  const [airports, setAirports] = useState(loadedAirports);
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState('');
  const [note, setNote] = useState('');
  // The flight whose bin was pressed, asked about first in the site's confirm box, as a photo's
  // and a bucket list thing's are (2 Jan 2027, the browser test run's finding 19: the bin deleted
  // it at once); and where the focus goes once it's gone, "Flights taken"'s heading
  const [deleting, setDeleting] = useState(null);
  const flightsHeading = useRef(null);
  const [closed, setClosed] = useState(closedForVisit);
  const flightsOpen = !closed.includes('flights');
  const toggle = (section) => {
    const next = closed.includes(section) ? closed.filter((s) => s !== section) : [...closed, section];
    setClosed(next);
    try {
      if (next.length) sessionStorage.setItem(FLIGHT_LOG_CLOSED_KEY, JSON.stringify(next));
      else sessionStorage.removeItem(FLIGHT_LOG_CLOSED_KEY);
    } catch {
      // Storage blocked: it stays as chosen while the log is open
    }
  };

  const reload = useCallback(
    () =>
      fetchFlightLog(mapId)
        .then(setLog)
        .catch(() => setError('Your flight log couldn’t be loaded.')),
    [mapId],
  );
  useEffect(() => {
    let live = true;
    // A kept log is shown at once and asked for again quietly: a failure then isn't worth saying
    const shown = keptFlightLog(mapId);
    (shown ? fetchFlightLog(mapId) : loadFlightLog(mapId))
      .then((next) => live && setLog(next))
      .catch(() => live && !shown && setError('Your flight log couldn’t be loaded.'));
    if (!loadedAirports()) {
      loadAirports()
        .then((data) => live && setAirports(data))
        .catch(() => live && setError('The airports couldn’t be loaded.'));
    }
    return () => {
      live = false;
    };
  }, [mapId]);

  const airportOf = (code) => airportFrom(airports, code);
  const stamps = useMemo(() => (log && airports ? log.totals.airports.map((code) => airportFrom(airports, code) ?? { code, city: '' }) : []), [log, airports]);
  const firstFlown = useMemo(() => firstFlownByAirport(log?.flights), [log]);

  const api = useMemo(() => ({ createTrip, createStop, addFlights, setVisit: onSetVisit }), [onSetVisit]);
  const saved = async (result) => {
    setAdding(false);
    setNote(
      [
        result.added ? `${word(result.added, 'flight', 'flights')} added` : 'Those flights were already in your log',
        result.skipped && result.added ? `${word(result.skipped, 'was', 'were')} already there` : '',
        result.marked.length ? `${result.marked.map(countryName).join(', ')} marked visited` : '',
      ]
        .filter(Boolean)
        .join('; ') + '.',
    );
    await reload();
    onChanged?.();
  };
  const remove = async (flight) => {
    setError('');
    // The last add's "1 flight added." no longer says how the log is (finding 19): the delete's
    // own line takes its place
    setNote('');
    try {
      await deleteFlight(flight.id);
      setNote(`The flight ${flight.from} to ${flight.to} was deleted.`);
      await reload();
      // The map read again, as after an add: a flight dates "First went" where it landed, so its
      // going can move that day (2 Jan 2027, the browser test run's finding 22)
      onChanged?.();
      flightsHeading.current?.focus();
    } catch (err) {
      setError(err?.friendlyMessage || 'That flight couldn’t be deleted.');
    }
  };

  return createPortal(
    <Modal title='Flight log' onClose={onClose} wide>
      <div className='grid gap-5'>
        {/* Loading, the site's stamp loader in a card's shape with the plane, as the other dialogs'
            (22 Dec 2026, the user's wish: "it needs one of the custom loading containers"; a line of
            words until then) */}
        {log ? <FlightTotals totals={log.totals} unit={unit} /> : <PanelEmptyState busy shape='card' icon={<FaPlane />} title='Loading your flights…' />}
        {note ? (
          <p role='status' className='text-sm font-medium'>
            {note}
          </p>
        ) : null}
        <InlineAlert>{error}</InlineAlert>

        {/* "Flights taken" (22 Dec 2026, the user's pick from the design lab): for an editor, a round
            plus at its heading's far right that opens the ways in, a red cross in the same place
            while they're open (15 Dec 2026, the user's wish, as a ticket's "Add a moment"; on a
            heading of its own, "Add flights", until 22 Dec 2026), then each flight a boarding pass,
            two to a row on a wide screen. It folds away under its arrow as the airports do (the
            same day, the user's wish: "flights taken needs to be collapsable like the travel
            stamps"), the plus beside the arrow; the plus opens it again if it's folded */}
        <FoldSection
          id='flights'
          title='Flights taken'
          gap='gap-3'
          open={flightsOpen}
          onToggle={() => toggle('flights')}
          rowProps={{ 'data-flight-add': '' }}
          buttonRef={flightsHeading}
          extra={
            canEdit && canAdd ? (
              adding ? (
                <MapIconButton danger small label='Stop adding flights' expanded controls='flight-add-body' onClick={() => setAdding(false)} data-flight-add-toggle='close'>
                  <FiX aria-hidden='true' />
                </MapIconButton>
              ) : (
                <MapIconButton
                  quiet
                  small
                  label='Add flights'
                  expanded={false}
                  controls='flight-add-body'
                  disabled={!airports}
                  onClick={() => {
                    setNote('');
                    setAdding(true);
                    if (!flightsOpen) toggle('flights');
                  }}
                  data-flight-add-toggle='open'
                >
                  <FaPlus aria-hidden='true' />
                </MapIconButton>
              )
            ) : null
          }
        >
          {canEdit && !canAdd ? (
            <p className='text-sm'>Verify your email address to add flights.</p>
          ) : canEdit && adding && airports ? (
            <div id='flight-add-body'>
              <FlightAddForm mapId={mapId} airports={airports} trips={trips} visitsByCode={visitsByCode} splitUk={splitUk} api={api} onSaved={saved} />
            </div>
          ) : null}
          {log && !log.flights.length ? <p className='text-sm'>No flights yet: add one from a boarding pass, or type it in, to start your log.</p> : null}
          {log?.flights.length ? (
            <ol className='grid gap-3 lg:grid-cols-2' data-flight-passes=''>
              {log.flights.map((flight) => (
                <FlightPass
                  key={flight.id}
                  flight={flight}
                  from={airportOf(flight.from)}
                  to={airportOf(flight.to)}
                  unit={unit}
                  onDelete={canEdit && canAdd ? () => setDeleting(flight) : null}
                />
              ))}
            </ol>
          ) : null}
        </FoldSection>

        {/* Under the flights since 22 Dec 2026 (the user's pick from the design lab), still folding
            away under its arrow */}
        {stamps.length ? (
          <FoldSection id='airports' title='Airports collected' open={!closed.includes('airports')} onToggle={() => toggle('airports')}>
            <ul className='grid grid-cols-[repeat(auto-fill,minmax(6.5rem,1fr))] gap-x-3 gap-y-4 p-2' data-airport-stamps>
              {stamps.map((airport) => {
                const first = firstFlown.get(airport.code);
                return (
                  <li key={airport.code} title={airport.name}>
                    <AirportStamp airport={airport} firstFlownOn={first} />
                    <span className='sr-only'>
                      {airport.name || airport.code} ({airport.code}){first ? `, first flown ${formatDay(first)}` : ''}
                    </span>
                  </li>
                );
              })}
            </ul>
          </FoldSection>
        ) : null}
      </div>
      {/* In the middle of the screen over the log, as the bucket list's (finding 19) */}
      {deleting ? (
        <ConfirmModal
          portal
          danger
          header='Delete this flight?'
          message={`The flight ${deleting.from} to ${deleting.to} on ${formatDay(deleting.flownOn)} will be deleted from your flight log. It can’t be brought back.`}
          confirmLabel='Delete'
          onConfirm={() => remove(deleting)}
          onClose={() => setDeleting(null)}
        />
      ) : null}
    </Modal>,
    document.body,
  );
}

export default FlightLogDialog;
