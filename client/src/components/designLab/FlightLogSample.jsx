import React, { useId, useMemo, useState } from 'react';
// Icons
import { FaChevronDown, FaPlane, FaPlus, FaTrashAlt } from 'react-icons/fa';
// Components
import PaperStripHeader from '@/components/common/PaperStripHeader';
import MapActionButton from '@/components/map/MapActionButton';
import MapIconButton from '@/components/map/MapIconButton';
import StatTile from '@/components/map/StatTile';
import AirportStamp from '@/components/flights/AirportStamp';
import { TICKET_LABEL } from './shareDialog/labParts';
// Utils
import { distanceParts, distanceWords, firstFlownByAirport, flightCode } from '@/utils/flights/flightLog';
import { distanceLike } from '@/utils/map/distanceComparisons';
import { SAMPLE_AIRPORTS, SAMPLE_FLIGHTS, SAMPLE_TOTALS } from '@/utils/designLab/flightLogOptions';

const NOTHING = () => {};
// The user's log is in miles (their screenshot)
const UNIT = 'miles';
const STAMPS = Object.values(SAMPLE_AIRPORTS);
const airportOf = (code) => SAMPLE_AIRPORTS[code];
const dayWords = (day) => new Date(`${day}T12:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' });
const shortDay = (day) => new Date(`${day}T12:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' });
const count = (n, one, many) => `${n.toLocaleString('en-GB')} ${n === 1 ? one : many}`;
const FLOWN = distanceParts(SAMPLE_TOTALS.distanceKm, UNIT);
const LIKE = distanceLike(SAMPLE_TOTALS.distanceKm);
// The log's four numbers, as label, value, unit and a line under it
const NUMBERS = [
  { label: 'Flights', value: SAMPLE_TOTALS.flights.toLocaleString('en-GB') },
  { label: 'Flown', value: FLOWN.value, unit: FLOWN.unit, note: LIKE },
  { label: 'Airports', value: SAMPLE_TOTALS.airports.toLocaleString('en-GB') },
  { label: 'Airlines', value: SAMPLE_TOTALS.airlines.toLocaleString('en-GB') },
];
// The flights by year, newest first: { year, flights, km }
const BY_YEAR = (() => {
  const years = new Map();
  for (const flight of SAMPLE_FLIGHTS) {
    const year = flight.flownOn.slice(0, 4);
    if (!years.has(year)) years.set(year, { year, flights: [], km: 0 });
    years.get(year).flights.push(flight);
    years.get(year).km += flight.distanceKm;
  }
  return [...years.values()];
})();
const SECTION_HEAD = 'font-travel text-lg uppercase tracking-wide text-colour9';

/**
 * The log's card as it opens over the map (Modal `wide`, 56rem; a phone's width with `narrow`),
 * its title strip with the close stamp (which does nothing here), navy in dark mode as on the map.
 */
function Frame({ design, narrow, children }) {
  const titleId = useId();
  return (
    <div
      role='group'
      aria-labelledby={titleId}
      data-keep-navy=''
      data-lab-flight-log={design}
      className={`atlas-card atlas-fields grid w-full overflow-hidden text-colour4 ${narrow ? 'max-w-[21rem]' : 'max-w-4xl'}`}
    >
      <PaperStripHeader titleId={titleId} title='Flight log' onClose={NOTHING} closeLabel='Close Flight log' headingLevel={4} />
      <div className='grid min-w-0 content-start gap-5 px-5 py-4'>{children}</div>
    </div>
  );
}

// The round plus that opens the ways to add flights (the form itself isn't drawn here)
const AddPlus = () => (
  <MapIconButton quiet small label='Add flights'>
    <FaPlus aria-hidden='true' />
  </MapIconButton>
);
const Bin = ({ flight }) => (
  <MapIconButton danger small label={`Delete the flight ${flight.from} to ${flight.to}, ${dayWords(flight.flownOn)}`}>
    <FaTrashAlt aria-hidden='true' />
  </MapIconButton>
);

// The airports as the log's stamps, each said in words too; `size` the smallest a stamp may be
function Stamps({ size = '6.5rem' }) {
  const first = useMemo(() => firstFlownByAirport(SAMPLE_FLIGHTS), []);
  return (
    <ul className='grid gap-x-3 gap-y-4 p-2' style={{ gridTemplateColumns: `repeat(auto-fill, minmax(${size}, 1fr))` }}>
      {STAMPS.map((airport) => (
        <li key={airport.code} title={airport.name}>
          <AirportStamp airport={airport} firstFlownOn={first.get(airport.code)} />
          <span className='sr-only'>
            {airport.name} ({airport.code}), first flown {dayWords(first.get(airport.code))}
          </span>
        </li>
      ))}
    </ul>
  );
}

// A heading that folds its section away, as the log's (FoldSection in FlightLogDialog.jsx)
function Fold({ title, children, extra = null }) {
  const [open, setOpen] = useState(true);
  const id = useId();
  return (
    <section className='grid gap-2' aria-labelledby={id}>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 border-b-2 border-dashed border-poster-brown/40'>
        <h5 id={id} className={`grid ${SECTION_HEAD}`}>
          <button type='button' aria-expanded={open} onClick={() => setOpen(!open)} className='grid min-h-9 w-full grid-cols-[minmax(0,1fr)_auto] items-center gap-2 pb-1 text-left uppercase'>
            <span>{title}</span>
            <FaChevronDown aria-hidden='true' className={`text-sm transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`} />
          </button>
        </h5>
        {extra}
      </div>
      <div hidden={!open} className='grid gap-2'>
        {children}
      </div>
    </section>
  );
}

// 1. As it is now (components/flights/FlightLogDialog.jsx)
function NowDesign({ narrow }) {
  return (
    <>
      <dl className={`grid gap-3 ${narrow ? 'grid-cols-2' : 'grid-cols-4'}`}>
        {NUMBERS.map((n) => (
          <StatTile key={n.label} label={n.label} value={n.value} unit={n.unit} note={n.note} />
        ))}
      </dl>
      <section className='grid gap-3'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 border-b-2 border-dashed border-poster-brown/40 pb-1'>
          <h5 className={SECTION_HEAD}>Add flights</h5>
          <AddPlus />
        </div>
      </section>
      <Fold title='Airports collected'>
        <Stamps />
      </Fold>
      <Fold title='Flights taken'>
        <ol className='grid gap-2'>
          {SAMPLE_FLIGHTS.map((flight) => (
            <li key={flight.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 border-b border-dashed border-poster-brown/40 pb-2 text-sm'>
              <span className='grid'>
                <span className='font-semibold'>
                  {flight.from} → {flight.to} · {flightCode(flight)}
                </span>
                <span className='text-xs'>
                  {dayWords(flight.flownOn)} · {airportOf(flight.from).city} to {airportOf(flight.to).city} · {distanceWords(flight.distanceKm, UNIT)}
                </span>
              </span>
              <Bin flight={flight} />
            </li>
          ))}
        </ol>
      </Fold>
    </>
  );
}

// The four numbers in one band, gold rules between them (two by two on a phone), the Moon line under
function NumberBand({ narrow }) {
  return (
    <div className='grid gap-2'>
      <dl className={`grid gap-px overflow-hidden rounded-lg border border-atlas-gold-muted bg-atlas-gold-muted/60 ${narrow ? 'grid-cols-2' : 'grid-cols-4'}`}>
        {NUMBERS.map((n) => (
          <div key={n.label} className='grid content-start justify-items-center gap-1 bg-atlas-deep px-2 py-3 text-center'>
            <dt className={TICKET_LABEL}>{n.label}</dt>
            <dd className='font-atlas text-3xl leading-none text-atlas-gold-bright'>
              {n.value}
              {n.unit ? <span className='font-main text-sm text-atlas-muted'> {n.unit}</span> : null}
            </dd>
          </div>
        ))}
      </dl>
      <p className='text-center text-sm italic text-atlas-muted'>{LIKE}.</p>
    </div>
  );
}

const AddButton = () => (
  <MapActionButton>
    <FaPlus aria-hidden='true' className='self-center' />
    <span>Add flights</span>
  </MapActionButton>
);

// 2. Pilot's logbook: a ruled table by year
function LogbookDesign({ narrow }) {
  const cols = narrow ? 'grid-cols-[minmax(0,1fr)_auto]' : 'grid-cols-[6.5rem_minmax(0,1fr)_5rem_7rem_2rem]';
  return (
    <>
      <NumberBand narrow={narrow} />
      <div className={`grid ${narrow ? '' : 'justify-self-start'}`}>
        <AddButton />
      </div>
      <section className='grid gap-2'>
        <h5 className={SECTION_HEAD}>Flights taken</h5>
        <div className='grid overflow-hidden rounded-lg border border-atlas-gold-muted'>
          {narrow ? null : (
            <p aria-hidden='true' className={`grid ${cols} items-center gap-3 border-b border-atlas-gold-muted bg-atlas-deep px-3 py-2 ${TICKET_LABEL}`}>
              <span>Date</span>
              <span>Route</span>
              <span>Flight</span>
              <span className='text-right'>Distance</span>
              <span />
            </p>
          )}
          {BY_YEAR.map((year) => (
            <div key={year.year} className='grid'>
              <p className='border-b border-atlas-gold-muted/50 bg-atlas-raised/60 px-3 py-1 font-travel text-base tracking-wide text-atlas-gold'>{year.year}</p>
              <ol className='grid'>
                {year.flights.map((flight) => (
                  <li key={flight.id} className={`grid ${cols} items-center gap-3 border-b border-dashed border-atlas-gold-muted/40 px-3 py-2 text-sm odd:bg-atlas-deep/40`}>
                    {narrow ? (
                      <>
                        <span className='grid'>
                          <span className='font-semibold'>
                            {flight.from} → {flight.to} <span className='font-normal text-atlas-muted'>· {flightCode(flight)}</span>
                          </span>
                          <span className='text-xs text-atlas-muted'>
                            {shortDay(flight.flownOn)} · {distanceWords(flight.distanceKm, UNIT)}
                          </span>
                        </span>
                        <Bin flight={flight} />
                      </>
                    ) : (
                      <>
                        <span className='tabular-nums text-atlas-muted'>{shortDay(flight.flownOn)}</span>
                        <span className='grid min-w-0'>
                          <span className='font-semibold'>
                            {flight.from} → {flight.to}
                          </span>
                          <span className='truncate text-xs text-atlas-muted'>
                            {airportOf(flight.from).city} to {airportOf(flight.to).city}
                          </span>
                        </span>
                        <span>{flightCode(flight)}</span>
                        <span className='text-right tabular-nums'>{distanceWords(flight.distanceKm, UNIT)}</span>
                        <Bin flight={flight} />
                      </>
                    )}
                  </li>
                ))}
              </ol>
            </div>
          ))}
        </div>
      </section>
      <section className='grid gap-2'>
        <h5 className={SECTION_HEAD}>Airports collected · {STAMPS.length}</h5>
        <Stamps size='5.5rem' />
      </section>
    </>
  );
}

// The airports' stamps on a cream passport page, in a cream card's colours (atlas-tokens-cream), so
// the stamps' inks are the passport's own darker ones, not the navy's pale ones
function PassportPage({ children, title }) {
  return (
    <section className='atlas-tokens-cream grid gap-3 rounded-lg border border-atlas-gold-muted bg-atlas-paper p-4 text-atlas-deep shadow-md'>
      <h5 className='font-travel text-lg uppercase tracking-wide text-(--atlas-red)'>{title}</h5>
      {children}
    </section>
  );
}

// 3. Boarding passes
const TICKET = 'relative grid overflow-hidden rounded-xl border border-atlas-gold-muted bg-linear-to-br from-atlas-raised to-atlas-deep';
const NOTCH = 'stub-ticket-notch absolute z-[2] size-5 rounded-full';

function Pass({ flight, narrow }) {
  const stub = narrow ? '4.75rem' : '6rem';
  const from = airportOf(flight.from);
  const to = airportOf(flight.to);
  return (
    <li className={`${TICKET} items-center`} style={{ gridTemplateColumns: `${stub} minmax(0,1fr) auto` }}>
      <span className='grid h-full content-center justify-items-center gap-0.5 border-r-2 border-dashed border-atlas-gold-muted px-1 py-3 text-center text-atlas-gold'>
        <span className='text-2xs font-bold uppercase tracking-xl'>Flight</span>
        <span className='font-travel text-lg leading-none'>{flightCode(flight)}</span>
        <span className='text-2xs text-atlas-muted'>{dayWords(flight.flownOn)}</span>
      </span>
      <span className='grid grid-cols-[auto_minmax(1.5rem,1fr)_auto] items-center gap-2 px-3 py-3'>
        <span className='grid'>
          <span className={`font-travel leading-none text-atlas-cream ${narrow ? 'text-xl' : 'text-3xl'}`}>{flight.from}</span>
          <span className='text-2xs text-atlas-muted'>{from.city}</span>
        </span>
        <span className='grid justify-items-center gap-0.5'>
          <span className='grid w-full grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-1 text-atlas-gold'>
            <span className='border-t border-dashed border-atlas-gold-muted' />
            <FaPlane aria-hidden='true' />
            <span className='border-t border-dashed border-atlas-gold-muted' />
          </span>
          {narrow ? null : <span className='text-2xs text-atlas-muted'>{distanceWords(flight.distanceKm, UNIT)}</span>}
        </span>
        <span className='grid text-right'>
          <span className={`font-travel leading-none text-atlas-cream ${narrow ? 'text-xl' : 'text-3xl'}`}>{flight.to}</span>
          <span className='text-2xs text-atlas-muted'>{to.city}</span>
        </span>
      </span>
      <span className='pr-3'>
        <Bin flight={flight} />
      </span>
      <span aria-hidden='true' className={NOTCH} style={{ left: `calc(${stub} - 1px - 0.625rem)`, top: '-0.625rem' }} />
      <span aria-hidden='true' className={NOTCH} style={{ left: `calc(${stub} - 1px - 0.625rem)`, bottom: '-0.625rem' }} />
    </li>
  );
}

// Design 3's numbers, four ticket stubs
function PassNumbers({ narrow }) {
  return (
    <dl className={`grid gap-3 ${narrow ? 'grid-cols-2' : 'grid-cols-4'}`}>
        {NUMBERS.map((n) => (
          <div key={n.label} className={`${TICKET} content-start gap-1 px-4 py-3 outline-1 -outline-offset-4 outline-dashed outline-atlas-gold-muted/60`}>
            <dt className={TICKET_LABEL}>{n.label}</dt>
            <dd className='font-travel text-2xl leading-none text-atlas-gold-bright'>
              {n.value}
              {n.unit ? <span className='font-main text-sm text-atlas-muted'> {n.unit}</span> : null}
            </dd>
            {n.note ? <dd className='text-xs text-atlas-muted'>{n.note}</dd> : null}
          </div>
        ))}
    </dl>
  );
}

// Design 3's flights: "Flights taken" with the round plus, each flight a boarding pass
function PassFlights({ narrow }) {
  return (
    <section className='grid gap-3'>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 border-b-2 border-dashed border-poster-brown/40 pb-1'>
        <h5 className={SECTION_HEAD}>Flights taken</h5>
        <AddPlus />
      </div>
      <ol className={`grid gap-3 ${narrow ? '' : 'grid-cols-2'}`}>
        {SAMPLE_FLIGHTS.map((flight) => (
          <Pass key={flight.id} flight={flight} narrow={narrow} />
        ))}
      </ol>
    </section>
  );
}

function PassesDesign({ narrow }) {
  return (
    <>
      <PassNumbers narrow={narrow} />
      <PassFlights narrow={narrow} />
      <PassportPage title={`Airports collected · ${STAMPS.length}`}>
        <Stamps size={narrow ? '5rem' : '6rem'} />
      </PassportPage>
    </>
  );
}

// 4. Side by side: the numbers and Add flights down the left, the flights on the right
function SplitDesign({ narrow }) {
  return (
    <>
      <div className={`grid gap-5 ${narrow ? '' : 'grid-cols-[14rem_minmax(0,1fr)] items-start'}`}>
        <div className='grid gap-3'>
          <dl className='grid divide-y divide-dashed divide-atlas-gold-muted/60 rounded-lg border-2 border-dashed border-poster-brown/60 px-4 paper-aged'>
            {NUMBERS.map((n) => (
              <div key={n.label} className='grid gap-0.5 py-3'>
                <span className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2'>
                  <dt className='font-travel text-sm uppercase tracking-wide text-colour9'>{n.label}</dt>
                  <dd className='font-travel text-2xl leading-none text-atlas-gold-bright'>
                    {n.value}
                    {n.unit ? <span className='font-main text-xs text-atlas-muted'> {n.unit}</span> : null}
                  </dd>
                </span>
                {n.note ? <dd className='text-right text-xs italic text-atlas-muted'>{n.note}</dd> : null}
              </div>
            ))}
          </dl>
          <AddButton />
        </div>
        <section className='grid gap-2'>
          <h5 className={`border-b-2 border-dashed border-poster-brown/40 pb-1 ${SECTION_HEAD}`}>Flights taken</h5>
          <ol className='grid divide-y divide-dashed divide-atlas-gold-muted/50'>
            {SAMPLE_FLIGHTS.map((flight) => (
              <li key={flight.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 py-2.5'>
                <span className='grid gap-1'>
                  <span className='grid grid-cols-[auto_minmax(1rem,1fr)_auto] items-center gap-2'>
                    <span className='font-travel text-lg leading-none'>{flight.from}</span>
                    <span className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-1 text-xs text-atlas-gold'>
                      <span className='border-t border-atlas-gold-muted' />
                      <FaPlane aria-hidden='true' />
                      <span className='border-t border-atlas-gold-muted' />
                    </span>
                    <span className='font-travel text-lg leading-none'>{flight.to}</span>
                  </span>
                  <span className='text-xs text-atlas-muted'>
                    {dayWords(flight.flownOn)} · {flightCode(flight)} · {airportOf(flight.from).city} to {airportOf(flight.to).city} · {distanceWords(flight.distanceKm, UNIT)}
                  </span>
                </span>
                <Bin flight={flight} />
              </li>
            ))}
          </ol>
        </section>
      </div>
      <section className='grid gap-2'>
        <h5 className={`border-b-2 border-dashed border-poster-brown/40 pb-1 ${SECTION_HEAD}`}>Airports collected</h5>
        <Stamps size='5.5rem' />
      </section>
    </>
  );
}

// 5. Year by year, the numbers as the passport's back page's
function YearsDesign({ narrow }) {
  const [allStamps, setAllStamps] = useState(false);
  const first = useMemo(() => firstFlownByAirport(SAMPLE_FLIGHTS), []);
  const shown = allStamps ? STAMPS : STAMPS.slice(0, narrow ? 4 : 6);
  return (
    <>
      <div className='grid gap-2'>
        <dl className={`grid gap-3 ${narrow ? 'grid-cols-2' : 'grid-cols-4'}`}>
          {NUMBERS.map((n) => (
            <StatTile key={n.label} large label={n.label} value={n.value} unit={n.unit} />
          ))}
        </dl>
        <p className='text-sm italic text-atlas-muted'>{LIKE}.</p>
      </div>
      <section className='grid gap-3'>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 border-b-2 border-dashed border-poster-brown/40 pb-1'>
          <h5 className={SECTION_HEAD}>Flights taken</h5>
          <AddPlus />
        </div>
        {BY_YEAR.map((year) => (
          <section key={year.year} className='grid gap-1' aria-label={year.year}>
            <p className='grid grid-flow-col items-baseline justify-start gap-3'>
              <span className='font-atlas text-2xl leading-none text-atlas-title'>{year.year}</span>
              <span className='text-xs text-atlas-muted'>
                {count(year.flights.length, 'flight', 'flights')} · {distanceWords(year.km, UNIT)}
              </span>
            </p>
            <ol className='grid divide-y divide-dashed divide-atlas-gold-muted/40'>
              {year.flights.map((flight) => (
                <li key={flight.id} className='grid grid-cols-[3.75rem_minmax(0,1fr)_auto] items-center gap-3 py-1.5 text-sm'>
                  <span className='tabular-nums text-atlas-muted'>{shortDay(flight.flownOn)}</span>
                  <span className='grid min-w-0'>
                    <span className='font-semibold'>
                      {flight.from} <FaPlane aria-hidden='true' className='inline text-xs text-atlas-gold' />
                      <span className='sr-only'> to </span> {flight.to}
                      <span className='font-normal text-atlas-muted'> · {flightCode(flight)}</span>
                    </span>
                    {narrow ? null : (
                      <span className='truncate text-xs text-atlas-muted'>
                        {airportOf(flight.from).city} to {airportOf(flight.to).city} · {distanceWords(flight.distanceKm, UNIT)}
                      </span>
                    )}
                  </span>
                  <Bin flight={flight} />
                </li>
              ))}
            </ol>
          </section>
        ))}
      </section>
      <PassportPage title='Airports collected'>
        <ul className='grid gap-x-3 gap-y-4 p-1' style={{ gridTemplateColumns: `repeat(auto-fill, minmax(${narrow ? '5rem' : '6rem'}, 1fr))` }}>
          {shown.map((airport) => (
            <li key={airport.code} title={airport.name}>
              <AirportStamp airport={airport} firstFlownOn={first.get(airport.code)} />
              <span className='sr-only'>
                {airport.name} ({airport.code})
              </span>
            </li>
          ))}
        </ul>
        <span className='grid justify-self-center'>
          <MapActionButton quiet small onClick={() => setAllStamps(!allStamps)}>
            {allStamps ? 'Show fewer' : `Show all ${STAMPS.length}`}
          </MapActionButton>
        </span>
      </PassportPage>
    </>
  );
}

// 6. The user's mix (22 Dec 2026, the user's wish: "the flights taken section from number 3, the
// airports collected from number 1 and the stats section from number 3"): design 3's numbers and
// boarding passes, then design 1's folding "Airports collected", its stamps on the navy
function MixedDesign({ narrow }) {
  return (
    <>
      <PassNumbers narrow={narrow} />
      <PassFlights narrow={narrow} />
      <Fold title='Airports collected'>
        <Stamps />
      </Fold>
    </>
  );
}

const DESIGNS = { now: NowDesign, logbook: LogbookDesign, passes: PassesDesign, split: SplitDesign, years: YearsDesign, mixed: MixedDesign };

/**
 * The map's Flight log drawn on the design lab's page (22 Dec 2026, the user's wish: "and do the
 * flight log and the plan a trip panels"; utils/designLab/flightLogOptions.js): `design` one of
 * FLIGHT_LOG_DESIGNS' ids, with made-up flights and airports and the user's own numbers; `narrow`
 * a phone's width. The folds and "Show all" work; the plus, Add flights and the bins do nothing.
 */
function FlightLogSample({ design, narrow = false }) {
  const Design = DESIGNS[design] ?? NowDesign;
  return (
    <Frame design={design} narrow={narrow}>
      <Design narrow={narrow} />
    </Frame>
  );
}

export default FlightLogSample;
