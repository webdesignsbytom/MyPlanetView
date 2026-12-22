import React, { useId, useMemo, useRef, useState } from 'react';
// Icons
import { FaHome, FaMinus, FaPlane, FaPlus } from 'react-icons/fa';
import { FiX } from 'react-icons/fi';
// Components
import Button from '@/components/common/Button';
import CountryFlag from '@/components/countryMap/CountryFlag';
import MapIconButton from '@/components/map/MapIconButton';
import FormField from '@/components/ui/FormField';
import PlainOptionSelect from '@/components/ui/PlainOptionSelect';
import TextAreaInput from '@/components/ui/TextAreaInput';
import TextInput from '@/components/ui/TextInput';
import PlanTripHero from '@/components/trips/PlanTripHero';
import PlanTripStops from '@/components/trips/PlanTripStops';
import TripDateInput from '@/components/trips/TripDateInput';
import TripForm from '@/components/trips/TripForm';
import { LabDialogFrame, TICKET_LABEL } from './shareDialog/labParts';
// Hooks
import usePlanTripPicture from '@/hooks/usePlanTripPicture';
// Utils
import { COUNTRY_SHAPES } from '@/utils/map/countryShapes';
import { countryName } from '@/utils/map/countries';
import { projectToMap } from '@/utils/map/projection';
import { pastelFill, pastelNumberFor } from '@/utils/map/visitStatus';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
import { firstStopFor } from '@/utils/trips/plannedTrips';
import { STOP_FORM_BOX, plannedStop } from '@/utils/trips/plannedStops';
import { TRIP_STATUSES } from '@/utils/trips/tripStatus';
import { FIRST_SAMPLE_STOPS, SAMPLE_STOPS } from '@/utils/designLab/planTripOptions';

const NOTHING = () => {};
const SAVE_NOTHING = async () => {};
// The site's buttons at their usual size: the blue secondary one, the chosen one burgundy
const CHOICE_SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.5rem] [--btn-pad-y:0.5rem] [--btn-size:1rem]';
const choice = (on) => `${on ? 'btn-poster' : 'btn-paper'} ${CHOICE_SIZE}`;
// On a phone, smaller, so "On the trip" stays on one line in its third
const NARROW_CHOICE = 'whitespace-nowrap [--btn-pad-x:0.25rem] [--btn-size:0.8125rem]';
// A field's label over it
const STACKED = 'grid grid-cols-1 gap-y-2';
// The planner is 28rem wide; a phone's screen across
const SIZES = '(max-width: 28rem) 100vw, 28rem';
// A title over the dialog's top left, clear of the close stamp
const PLAIN_TITLE = 'font-atlas text-2xl font-bold leading-tight text-atlas-cream';
const DAY_MS = 86400000;
const daysWords = (n) => `${n} ${n === 1 ? 'day' : 'days'}`;
const stopsWords = (n) => `${n} ${n === 1 ? 'stop' : 'stops'}`;
// The days from the first to the last, both counted, or 0 without both
const tripDays = (from, to) => (from && to && to >= from ? Math.round((Date.parse(to) - Date.parse(from)) / DAY_MS) + 1 : 0);
const onDate = (iso, parts) => new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', { ...parts, timeZone: 'UTC' });

/** "4 – 18 May 2027", "28 May – 3 Jun 2027", "30 Dec 2027 – 2 Jan 2028", or '' without both days. */
function dateRange(from, to) {
  if (!tripDays(from, to)) return '';
  const sameYear = from.slice(0, 4) === to.slice(0, 4);
  const sameMonth = sameYear && from.slice(5, 7) === to.slice(5, 7);
  const end = onDate(to, { day: 'numeric', month: 'short', year: 'numeric' });
  if (sameMonth) return `${onDate(from, { day: 'numeric' })} – ${end}`;
  return `${onDate(from, sameYear ? { day: 'numeric', month: 'short' } : { day: 'numeric', month: 'short', year: 'numeric' })} – ${end}`;
}

// The new designs' trip, filled in as far as a first go would: its name, days, two stops
function useSampleTrip() {
  const [trip, setTrip] = useState({ title: 'Peru and Bolivia', status: 'PLANNED', from: '2027-05-04', to: '2027-05-18', notes: '' });
  const next = useRef(FIRST_SAMPLE_STOPS);
  const [stops, setStops] = useState(() => SAMPLE_STOPS.slice(0, FIRST_SAMPLE_STOPS).map((stop, i) => ({ ...stop, id: i })));
  const set = (key) => (e) => setTrip((prev) => ({ ...prev, [key]: e.target.value }));
  // "Add a stop" adds the next made-up one, in turn (the real one opens the stop form)
  const add = () => {
    const i = next.current++;
    setStops((prev) => [...prev, { ...SAMPLE_STOPS[i % SAMPLE_STOPS.length], id: i }]);
  };
  const remove = (id) => setStops((prev) => prev.filter((stop) => stop.id !== id));
  // A stop's days, one more or one less, from 1 to 30
  const changeDays = (id, by) => setStops((prev) => prev.map((stop) => (stop.id === id ? { ...stop, days: Math.min(Math.max(stop.days + by, 1), 30) } : stop)));
  const days = tripDays(trip.from, trip.to);
  return { trip, set, setTrip, stops, add, remove, changeDays, days, when: dateRange(trip.from, trip.to) };
}

// The dialog, a planner's width or a phone's, with its top (`hero`, given the title's id)
function Frame({ design, narrow, hero, children }) {
  return (
    <LabDialogFrame title='Plan a trip' width={narrow ? 'max-w-[21rem]' : 'max-w-md'} hero={hero} data-lab-plan-trip={design}>
      <div className='grid content-start gap-4'>{children}</div>
    </LabDialogFrame>
  );
}

// The first round's designs and the dialog as it is, under the planner's own top (PlanTripHero:
// Peru's picture, "First stop: Peru")
function HeroFrame({ design, narrow, children }) {
  const picture = usePlanTripPicture('PE');
  return (
    <Frame design={design} narrow={narrow} hero={(titleId) => <PlanTripHero titleId={titleId} picture={picture} firstStop={countryName('PE')} />}>
      {children}
    </Frame>
  );
}

// Cancel and Create trip, as the planner's (Create saves nothing here); `back` and `next` in their
// place for the three steps
function Buttons({ back = null, next = null }) {
  return (
    <div className='grid grid-cols-2 gap-3'>
      {back ?? (
        <Button quiet onClick={NOTHING}>
          Cancel
        </Button>
      )}
      {next ?? <Button onClick={NOTHING}>Create trip</Button>}
    </div>
  );
}

const RemoveStop = ({ stop, onRemove }) => (
  <MapIconButton danger small label={`Take ${stop.place} off the trip`} onClick={() => onRemove(stop.id)}>
    <FiX aria-hidden='true' />
  </MapIconButton>
);

const AddStop = ({ onAdd }) => (
  <span className='grid justify-self-start'>
    <Button quiet small onClick={onAdd}>
      <FaPlus aria-hidden='true' className='self-center' />
      <span>Add a stop</span>
    </Button>
  </span>
);

// A stop's place over its country
const StopName = ({ stop, extra = null }) => (
  <span className='grid min-w-0'>
    <span className='truncate font-semibold'>{stop.place}</span>
    <span className='truncate text-xs text-atlas-muted'>
      {countryName(stop.code)}
      {extra ? ` · ${extra}` : null}
    </span>
  </span>
);

function TitleField({ uid, trip, set, label = 'Trip name' }) {
  return (
    <FormField id={`${uid}-title`} label={label} required align='start' className={STACKED}>
      <TextInput value={trip.title} onChange={set('title')} />
    </FormField>
  );
}

// From and To side by side, or one under the other on a phone (two side by side ran out of the card)
function DateFields({ uid, trip, set, narrow }) {
  return (
    <div className={`grid gap-3 ${narrow ? '' : 'grid-cols-2'}`}>
      <FormField id={`${uid}-from`} label='From' align='start' className={STACKED}>
        <TripDateInput value={trip.from} onChange={set('from')} placeholder='Start date' />
      </FormField>
      <FormField id={`${uid}-to`} label='To' align='start' className={STACKED}>
        <TripDateInput value={trip.to} onChange={set('to')} min={trip.from || undefined} placeholder='End date' />
      </FormField>
    </div>
  );
}

// The status as three choice buttons, the chosen one burgundy
function StatusChoices({ trip, setTrip, narrow }) {
  return (
    <fieldset className='grid gap-2'>
      <legend className='pb-2 text-sm font-medium'>Status</legend>
      <div className='grid grid-cols-3 gap-2'>
        {TRIP_STATUSES.map((status) => (
          <button
            key={status.value}
            type='button'
            aria-pressed={trip.status === status.value}
            onClick={() => setTrip((prev) => ({ ...prev, status: status.value }))}
            className={`${choice(trip.status === status.value)} ${narrow ? NARROW_CHOICE : ''}`}
          >
            {status.label}
          </button>
        ))}
      </div>
    </fieldset>
  );
}

function StatusSelect({ uid, trip, set }) {
  return (
    <FormField id={`${uid}-status`} label='Status' align='start' className={STACKED}>
      <PlainOptionSelect value={trip.status} onChange={set('status')} options={TRIP_STATUSES} />
    </FormField>
  );
}

// Notes folded away under "+ Add notes" until asked for
function NotesFold({ uid, trip, set }) {
  const [open, setOpen] = useState(Boolean(trip.notes));
  if (open) {
    return (
      <FormField id={`${uid}-notes`} label='Notes' align='start' className={STACKED}>
        <TextAreaInput value={trip.notes} onChange={set('notes')} rows={3} placeholder='Notes (optional)' />
      </FormField>
    );
  }
  return (
    <button type='button' onClick={() => setOpen(true)} className='justify-self-start text-sm font-semibold text-atlas-gold underline underline-offset-2 hover:text-atlas-gold-bright'>
      + Add notes
    </button>
  );
}

// The first stop's photo filling its box (the planner's own choice, usePlanTripPicture); nothing
// while it's chosen or when there's none, so the box's own colour shows
function StopPhoto({ picture, sizes = SIZES }) {
  if (!picture || picture.world) return null;
  return (
    <picture>
      {picture.avif ? <source type='image/avif' srcSet={picture.avif} sizes={sizes} /> : null}
      {picture.webp ? <source type='image/webp' srcSet={picture.webp} sizes={sizes} /> : null}
      <img src={picture.src} alt={picture.alt} decoding='async' className='absolute inset-0 size-full object-cover' />
    </picture>
  );
}

// The photo's credit, which its licence asks for
function Credit({ picture, className = '' }) {
  const credit = picture && !picture.world ? picture.credit : null;
  if (!credit) return null;
  const link = 'underline underline-offset-2 hover:text-atlas-gold';
  return (
    <p className={`text-[0.65rem] leading-snug [overflow-wrap:anywhere] ${className}`}>
      Photo:{' '}
      <a href={credit.source} target='_blank' rel='noopener noreferrer' className={link}>
        {credit.author}
      </a>
      {credit.licence ? ', ' : null}
      {credit.licence && credit.licenceUrl ? (
        <a href={credit.licenceUrl} target='_blank' rel='noopener noreferrer' className={link}>
          {credit.licence}
        </a>
      ) : (
        credit.licence
      )}
    </p>
  );
}

// 1. As it is now (components/trips/PlanTripPanel.jsx), opened from Peru's ticket
function NowDesign() {
  const [stops, setStops] = useState(() => [plannedStop(firstStopFor('PE', 'Peru'), 'PE')]);
  return (
    <TripForm
      planner
      submitLabel='Create trip'
      initial={{ title: 'Trip to Peru' }}
      onCancel={NOTHING}
      beforeButtons={<PlanTripStops stops={stops} onChange={setStops} />}
      onSubmit={SAVE_NOTHING}
    />
  );
}

// The first round (22 Dec 2026), each under the planner's own top: the user found they kept too
// much of it, and asked for more designs, keeping these
// The days side by side, or one under the other on a phone, where two date fields side by side ran
// out of the card (as the planner's own do now)
const DATE_COLUMNS = (narrow) => (narrow ? '' : 'grid-cols-2');
const HEAD = 'font-travel text-lg uppercase tracking-wide text-colour9';

// A numbered disc, gold on the navy (`on`: burgundy)
const Disc = ({ children, on = false, dashed = false }) => (
  <span
    aria-hidden='true'
    className={`relative z-[1] grid size-8 place-items-center rounded-full border-2 font-travel text-sm leading-none ${
      on ? 'month-best' : dashed ? 'border-dashed border-atlas-gold-muted bg-atlas-deep text-atlas-gold' : 'border-atlas-gold-muted bg-atlas-deep text-atlas-gold'
    }`}
  >
    {children}
  </span>
);

// 2. Boarding pass: the trip as a ticket being filled in
function TicketDesign({ narrow }) {
  const uid = useId();
  const { trip, set, setTrip, stops, add, remove } = useSampleTrip();
  const notch = 'stub-ticket-notch absolute top-[-0.6875rem] z-[2] size-5 rounded-full';
  return (
    <>
      <div className='relative grid overflow-hidden rounded-xl border border-atlas-gold-muted bg-linear-to-br from-atlas-raised to-atlas-deep'>
        <div className='grid gap-3 px-4 pb-4 pt-3'>
          <FormField id={`${uid}-title`} label='Trip name' required align='start' className='grid grid-cols-1 gap-y-2'>
            <TextInput value={trip.title} onChange={set('title')} className='font-atlas text-xl!' />
          </FormField>
          <div className={`grid items-end gap-2 ${narrow ? '' : 'grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)]'}`}>
            <FormField id={`${uid}-from`} label='Depart' align='start' className='grid grid-cols-1 gap-y-2'>
              <TripDateInput value={trip.from} onChange={set('from')} placeholder='Start date' />
            </FormField>
            {narrow ? null : (
              <span aria-hidden='true' className='grid h-11 place-items-center text-atlas-gold'>
                <FaPlane />
              </span>
            )}
            <FormField id={`${uid}-to`} label='Return' align='start' className='grid grid-cols-1 gap-y-2'>
              <TripDateInput value={trip.to} onChange={set('to')} min={trip.from || undefined} placeholder='End date' />
            </FormField>
          </div>
          <fieldset className='grid gap-2'>
            <legend className='pb-2 text-sm font-semibold'>Status</legend>
            <div className='grid grid-cols-3 gap-2'>
              {TRIP_STATUSES.map((status) => (
                <button
                  key={status.value}
                  type='button'
                  aria-pressed={trip.status === status.value}
                  onClick={() => setTrip((prev) => ({ ...prev, status: status.value }))}
                  className={`${choice(trip.status === status.value)} ${narrow ? NARROW_CHOICE : ''}`}
                >
                  {status.label}
                </button>
              ))}
            </div>
          </fieldset>
        </div>
        {/* The perforation, punched at both ends */}
        <div className='relative border-t-2 border-dashed border-atlas-gold-muted'>
          <span aria-hidden='true' className={`${notch} left-[-0.6875rem]`} />
          <span aria-hidden='true' className={`${notch} right-[-0.6875rem]`} />
        </div>
        <section className='grid gap-2 px-4 pb-4 pt-3' aria-labelledby={`${uid}-stops`}>
          <h5 id={`${uid}-stops`} className={TICKET_LABEL}>
            Itinerary · {stops.length} {stops.length === 1 ? 'stop' : 'stops'}
          </h5>
          <ol className='grid gap-2'>
            {stops.map((stop, i) => (
              <li key={stop.id} className='grid grid-cols-[auto_minmax(0,1fr)_auto_auto] items-center gap-3'>
                <Disc>{i + 1}</Disc>
                <span className='grid min-w-0'>
                  <span className='truncate font-semibold'>{stop.place}</span>
                  <span className='text-xs text-atlas-muted'>{countryName(stop.code)}</span>
                </span>
                <span className='text-sm text-atlas-muted'>{daysWords(stop.days)}</span>
                <RemoveStop stop={stop} onRemove={remove} />
              </li>
            ))}
          </ol>
          <button
            type='button'
            onClick={add}
            className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-3 rounded-lg border-2 border-dashed border-atlas-gold-muted px-2 py-1.5 text-left font-semibold text-atlas-gold transition-colors hover:border-atlas-gold hover:text-atlas-gold-bright'
          >
            <FaPlus aria-hidden='true' className='mx-2' />
            Add a stop
          </button>
        </section>
      </div>
      <FormField id={`${uid}-notes`} label='Notes' align='start'>
        <TextAreaInput value={trip.notes} onChange={set('notes')} rows={2} placeholder='Notes (optional)' />
      </FormField>
      <Buttons />
    </>
  );
}

// 3. Three steps: where, when, name it
const STEPS = ['Where', 'When', 'Name it'];

function StepsDesign({ narrow }) {
  const uid = useId();
  const { trip, set, stops, add, remove } = useSampleTrip();
  const [step, setStep] = useState(0);
  const last = step === STEPS.length - 1;
  return (
    <>
      <ol className='relative grid grid-cols-3' aria-label='Steps'>
        <span aria-hidden='true' className='absolute left-[16.6%] right-[16.6%] top-4 border-t-2 border-dashed border-atlas-gold-muted' />
        {STEPS.map((name, i) => (
          <li key={name} className='grid justify-items-center gap-1' aria-current={i === step ? 'step' : undefined}>
            <span className={i === step ? 'rounded-full outline-2 outline-offset-2 outline-atlas-gold-bright' : ''}>
              <Disc on={i < step} dashed={i > step}>
                {i + 1}
              </Disc>
            </span>
            <span className={`text-xs font-semibold uppercase tracking-wide ${i === step ? 'text-atlas-gold-bright' : 'text-atlas-muted'}`}>{name}</span>
          </li>
        ))}
      </ol>

      {step === 0 ? (
        <section className='grid gap-2' aria-labelledby={`${uid}-where`}>
          <h5 id={`${uid}-where`} className={HEAD}>
            Where are you going?
          </h5>
          <ol className='grid divide-y divide-dashed divide-atlas-gold-muted/50'>
            {stops.map((stop, i) => (
              <li key={stop.id} className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3 py-2'>
                <Disc>{i + 1}</Disc>
                <span className='grid min-w-0'>
                  <span className='truncate font-semibold'>{stop.place}</span>
                  <span className='text-xs text-atlas-muted'>
                    {countryName(stop.code)} · {daysWords(stop.days)}
                  </span>
                </span>
                <RemoveStop stop={stop} onRemove={remove} />
              </li>
            ))}
          </ol>
          <span className='grid justify-self-start'>
            <Button quiet small onClick={add}>
              <FaPlus aria-hidden='true' className='self-center' />
              <span>Add a stop</span>
            </Button>
          </span>
        </section>
      ) : step === 1 ? (
        <section className='grid gap-3' aria-labelledby={`${uid}-when`}>
          <h5 id={`${uid}-when`} className={HEAD}>
            When?
          </h5>
          <div className={`grid gap-3 ${DATE_COLUMNS(narrow)}`}>
            <FormField id={`${uid}-from`} label='From' align='start' className='grid grid-cols-1 gap-y-2'>
              <TripDateInput value={trip.from} onChange={set('from')} placeholder='Start date' />
            </FormField>
            <FormField id={`${uid}-to`} label='To' align='start' className='grid grid-cols-1 gap-y-2'>
              <TripDateInput value={trip.to} onChange={set('to')} min={trip.from || undefined} placeholder='End date' />
            </FormField>
          </div>
          <FormField id={`${uid}-status`} label='Status' align='start' className='grid grid-cols-1 gap-y-2'>
            <PlainOptionSelect value={trip.status} onChange={set('status')} options={TRIP_STATUSES} />
          </FormField>
        </section>
      ) : (
        <section className='grid gap-3' aria-labelledby={`${uid}-name`}>
          <h5 id={`${uid}-name`} className={HEAD}>
            Name it
          </h5>
          <FormField id={`${uid}-title`} label='Title' required align='start' className='grid grid-cols-1 gap-y-2'>
            <TextInput value={trip.title} onChange={set('title')} />
          </FormField>
          <FormField id={`${uid}-notes`} label='Notes' align='start'>
            <TextAreaInput value={trip.notes} onChange={set('notes')} rows={3} placeholder='Notes (optional)' />
          </FormField>
        </section>
      )}

      <Buttons
        back={
          step ? (
            <Button quiet onClick={() => setStep(step - 1)}>
              Back
            </Button>
          ) : null
        }
        next={last ? null : <Button onClick={() => setStep(step + 1)}>Next</Button>}
      />
    </>
  );
}

// 4. The route first: Home, each stop, Add a stop, Home, on a gold line
function RouteDesign({ narrow }) {
  const uid = useId();
  const { trip, set, stops, add, remove } = useSampleTrip();
  const days = stops.reduce((sum, stop) => sum + stop.days, 0);
  const node = 'relative grid grid-cols-[2rem_minmax(0,1fr)_auto] items-center gap-3';
  return (
    <>
      <section className='grid gap-2' aria-labelledby={`${uid}-route`}>
        <h5 id={`${uid}-route`} className={`grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2 ${HEAD}`}>
          <span>The route</span>
          <span className='font-main text-xs normal-case tracking-normal text-atlas-muted'>{daysWords(days)} of stops</span>
        </h5>
        <ol className='relative grid gap-3'>
          <span aria-hidden='true' className='absolute bottom-4 left-[0.9375rem] top-4 w-0.5 bg-atlas-gold-muted/70' />
          <li className={node}>
            <Disc>
              <FaHome />
            </Disc>
            <span className='text-sm text-atlas-muted'>Home</span>
          </li>
          {stops.map((stop, i) => (
            <li key={stop.id} className={node}>
              <Disc on>{i + 1}</Disc>
              <span className='grid min-w-0 rounded-lg border border-atlas-gold-muted/70 bg-atlas-raised px-3 py-1.5'>
                <span className='truncate font-semibold'>{stop.place}</span>
                <span className='text-xs text-atlas-muted'>
                  {countryName(stop.code)} · {daysWords(stop.days)}
                </span>
              </span>
              <RemoveStop stop={stop} onRemove={remove} />
            </li>
          ))}
          <li className={node}>
            <Disc dashed>
              <FaPlus />
            </Disc>
            <button type='button' onClick={add} className='justify-self-start font-semibold text-atlas-gold underline underline-offset-2 hover:text-atlas-gold-bright'>
              Add a stop
            </button>
          </li>
          <li className={node}>
            <Disc>
              <FaHome />
            </Disc>
            <span className='text-sm text-atlas-muted'>Home again</span>
          </li>
        </ol>
      </section>
      <div className='grid gap-3 border-t-2 border-dashed border-poster-brown/40 pt-4'>
        <FormField id={`${uid}-title`} label='Title' required align='start' className='grid grid-cols-1 gap-y-2'>
          <TextInput value={trip.title} onChange={set('title')} />
        </FormField>
        <div className={`grid gap-3 ${DATE_COLUMNS(narrow)}`}>
          <FormField id={`${uid}-from`} label='From' align='start' className='grid grid-cols-1 gap-y-2'>
            <TripDateInput value={trip.from} onChange={set('from')} placeholder='Start date' />
          </FormField>
          <FormField id={`${uid}-to`} label='To' align='start' className='grid grid-cols-1 gap-y-2'>
            <TripDateInput value={trip.to} onChange={set('to')} min={trip.from || undefined} placeholder='End date' />
          </FormField>
        </div>
        <FormField id={`${uid}-notes`} label='Notes' align='start'>
          <TextAreaInput value={trip.notes} onChange={set('notes')} rows={2} placeholder='Notes (optional)' />
        </FormField>
      </div>
      <Buttons />
    </>
  );
}

// 5. Numbered sections, in the moment form's dashed boxes
function SectionBox({ number, title, extra = null, children }) {
  const id = useId();
  return (
    <section className={`${STOP_FORM_BOX} gap-3`} aria-labelledby={id}>
      <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-2'>
        <Disc>{number}</Disc>
        <h5 id={id} className={HEAD}>
          {title}
        </h5>
        {extra}
      </div>
      {children}
    </section>
  );
}

function SectionsDesign({ narrow }) {
  const uid = useId();
  const { trip, set, stops, add, remove } = useSampleTrip();
  const [notes, setNotes] = useState(false);
  const days = tripDays(trip.from, trip.to);
  return (
    <>
      <SectionBox number={1} title='The trip'>
        <FormField id={`${uid}-title`} label='Title' required align='start' className='grid grid-cols-1 gap-y-2'>
          <TextInput value={trip.title} onChange={set('title')} />
        </FormField>
        <FormField id={`${uid}-status`} label='Status' align='start' className='grid grid-cols-1 gap-y-2'>
          <PlainOptionSelect value={trip.status} onChange={set('status')} options={TRIP_STATUSES} />
        </FormField>
      </SectionBox>
      <SectionBox number={2} title='When' extra={days ? <span className='text-sm text-atlas-muted'>{daysWords(days)}</span> : null}>
        <div className={`grid gap-3 ${DATE_COLUMNS(narrow)}`}>
          <FormField id={`${uid}-from`} label='From' align='start' className='grid grid-cols-1 gap-y-2'>
            <TripDateInput value={trip.from} onChange={set('from')} placeholder='Start date' />
          </FormField>
          <FormField id={`${uid}-to`} label='To' align='start' className='grid grid-cols-1 gap-y-2'>
            <TripDateInput value={trip.to} onChange={set('to')} min={trip.from || undefined} placeholder='End date' />
          </FormField>
        </div>
      </SectionBox>
      <SectionBox
        number={3}
        title='Stops'
        extra={
          <MapIconButton quiet small label='Add a stop' onClick={add}>
            <FaPlus aria-hidden='true' />
          </MapIconButton>
        }
      >
        <ol className='grid divide-y divide-dashed divide-atlas-gold-muted/50'>
          {stops.map((stop) => (
            <li key={stop.id} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 py-2'>
              <span className='grid min-w-0'>
                <span className='truncate font-semibold'>{stop.place}</span>
                <span className='text-xs text-atlas-muted'>
                  {countryName(stop.code)} · {daysWords(stop.days)}
                </span>
              </span>
              <RemoveStop stop={stop} onRemove={remove} />
            </li>
          ))}
        </ol>
      </SectionBox>
      {notes ? (
        <FormField id={`${uid}-notes`} label='Notes' align='start'>
          <TextAreaInput value={trip.notes} onChange={set('notes')} rows={3} placeholder='Notes (optional)' />
        </FormField>
      ) : (
        <button type='button' onClick={() => setNotes(true)} className='justify-self-start text-sm font-semibold text-atlas-gold underline underline-offset-2 hover:text-atlas-gold-bright'>
          + Add notes
        </button>
      )}
      <Buttons />
    </>
  );
}

const tripFacts = (when, days, stopCount) => [when, days ? daysWords(days) : '', stopsWords(stopCount)].filter(Boolean).join(' · ');

// The live cover's top: the photo, dark only under the words, which fill in with the trip
const coverHero =
  ({ picture, trip, narrow, facts }) =>
  (titleId) => (
    <div
      className={`relative mx-2 mt-2 grid overflow-hidden rounded-t-[10px] border-b border-atlas-gold-muted bg-atlas-deep ${narrow ? 'aspect-[5/4]' : 'aspect-[16/11]'}`}
    >
      <StopPhoto picture={picture} />
      <span aria-hidden='true' className='absolute inset-x-0 bottom-0 h-3/5 bg-linear-to-t from-photo-stage/95 via-photo-stage/60 to-transparent' />
      <Credit picture={picture} className='absolute left-3 right-16 top-2 text-atlas-cream [text-shadow:0_1px_4px_var(--photo-stage)]' />
      <div className='relative grid content-end gap-1 px-4 pb-4 text-left'>
        <h2 id={titleId} className={TICKET_LABEL}>
          Plan a trip
        </h2>
        <p className='font-atlas text-3xl font-bold leading-tight text-atlas-cream [overflow-wrap:anywhere]'>{trip.title.trim() || 'Your trip'}</p>
        <p className='text-sm text-atlas-cream'>{facts}</p>
      </div>
    </div>
  );

// 6. Live cover: the photo, sharp to its edge, filling in with the trip as it's typed
function CoverDesign({ narrow }) {
  const uid = useId();
  const picture = usePlanTripPicture('PE');
  const { trip, set, setTrip, stops, add, remove, days, when } = useSampleTrip();
  const hero = coverHero({ picture, trip, narrow, facts: tripFacts(when, days, stops.length) });
  return (
    <Frame design='cover' narrow={narrow} hero={hero}>
      <TitleField uid={uid} trip={trip} set={set} />
      <DateFields uid={uid} trip={trip} set={set} narrow={narrow} />
      <StatusChoices trip={trip} setTrip={setTrip} narrow={narrow} />
      <section className='grid gap-2' aria-labelledby={`${uid}-stops`}>
        <h3 id={`${uid}-stops`} className='text-sm font-medium'>
          Stops
        </h3>
        {stops.length ? (
          <ol className='grid divide-y divide-atlas-gold-muted/30 rounded-lg border border-atlas-gold-muted/40'>
            {stops.map((stop) => (
              <li key={stop.id} className='grid grid-cols-[auto_minmax(0,1fr)_auto_auto] items-center gap-3 py-2 pl-3 pr-2'>
                <CountryFlag code={stop.code} className='h-4 w-[1.3333rem] rounded-xs' />
                <StopName stop={stop} />
                <span className='text-sm text-atlas-muted'>{daysWords(stop.days)}</span>
                <RemoveStop stop={stop} onRemove={remove} />
              </li>
            ))}
          </ol>
        ) : null}
        <AddStop onAdd={add} />
      </section>
      <NotesFold uid={uid} trip={trip} set={set} />
      <Buttons />
    </Frame>
  );
}

// 7. Route map: the stops' corner of the world, their route drawn on it
const MAP_ASPECT = 3 / 2;
// In map units (projection.js): at least about 33° of longitude across, and room round the pins
const MAP_MIN_WIDTH = 190;
const MAP_PAD = 34;
// Peru's middle, for a trip with no stops yet
const NO_STOPS = { lat: -9.2, lng: -75 };
let land = null;
// Every country but Antarctica, its pieces as one path, worked out once
const allLand = () => {
  land ||= Object.entries(COUNTRY_SHAPES)
    .filter(([code]) => code !== 'AQ')
    .map(([code, pieces]) => ({ code, d: pieces.join(' ') }));
  return land;
};

/** The map box round the stops (`viewBox`, in MAP_ASPECT), the route's points, and each pin's place in the box in percent. */
function routeBox(stops) {
  const points = (stops.length ? stops : [NO_STOPS]).map((stop) => projectToMap(stop.lat, stop.lng));
  const xs = points.map((p) => p.x);
  const ys = points.map((p) => p.y);
  const [minX, maxX, minY, maxY] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
  const width = Math.max(maxX - minX + 2 * MAP_PAD, (maxY - minY + 2 * MAP_PAD) * MAP_ASPECT, MAP_MIN_WIDTH);
  const height = width / MAP_ASPECT;
  const x = (minX + maxX) / 2 - width / 2;
  const y = (minY + maxY) / 2 - height / 2;
  return {
    viewBox: `${x} ${y} ${width} ${height}`,
    route: stops.length > 1 ? points.map((p) => `${p.x},${p.y}`).join(' ') : '',
    pins: stops.map((stop, i) => ({ id: stop.id, left: ((points[i].x - x) / width) * 100, top: ((points[i].y - y) / height) * 100 })),
  };
}

function RouteMap({ stops }) {
  const { viewBox, route, pins } = useMemo(() => routeBox(stops), [stops]);
  const codes = new Set(stops.map((stop) => stop.code));
  return (
    <div className='relative aspect-[3/2] overflow-hidden rounded-lg border border-atlas-gold-muted/60 bg-map-sea' data-lab-route-map=''>
      <svg viewBox={viewBox} preserveAspectRatio='xMidYMid slice' aria-hidden='true' focusable='false' className='absolute inset-0 size-full'>
        {allLand().map(({ code, d }) => (
          <path
            key={code}
            d={d}
            className={`${codes.has(code) ? pastelFill(pastelNumberFor(code)) : 'fill-map-land'} stroke-map-edge`}
            strokeWidth={0.75}
            vectorEffect='non-scaling-stroke'
          />
        ))}
        {route ? (
          <polyline
            points={route}
            fill='none'
            className='stroke-atlas-gold'
            strokeWidth={2.5}
            strokeDasharray='5 4'
            strokeLinecap='round'
            strokeLinejoin='round'
            vectorEffect='non-scaling-stroke'
          />
        ) : null}
      </svg>
      {pins.map((pin, i) => (
        <span
          key={pin.id}
          aria-hidden='true'
          style={{ left: `${pin.left}%`, top: `${pin.top}%` }}
          className='absolute grid size-6 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-full border-2 border-atlas-gold bg-(--atlas-red) text-xs font-bold leading-none text-atlas-cream'
        >
          {i + 1}
        </span>
      ))}
    </div>
  );
}

// A stop's number, as its pin on the map
const PinNumber = ({ n }) => (
  <span aria-hidden='true' className='grid size-6 place-items-center rounded-full border-2 border-atlas-gold bg-(--atlas-red) text-xs font-bold leading-none text-atlas-cream'>
    {n}
  </span>
);

function MapDesign({ narrow }) {
  const uid = useId();
  const { trip, set, stops, add, remove, days, when } = useSampleTrip();
  const hero = (titleId) => (
    <div className='grid gap-3 px-5 pt-5'>
      <div className='grid gap-0.5 pr-14 text-left'>
        <h2 id={titleId} className={PLAIN_TITLE}>
          Plan a trip
        </h2>
        <p className='text-sm text-atlas-muted'>{when ? `${when} · ${daysWords(days)}` : 'No dates yet'}</p>
      </div>
      <RouteMap stops={stops} />
    </div>
  );
  return (
    <Frame design='map' narrow={narrow} hero={hero}>
      <section className='grid gap-2' aria-labelledby={`${uid}-stops`}>
        <h3 id={`${uid}-stops`} className={TICKET_LABEL}>
          The route · {stopsWords(stops.length)}
        </h3>
        {stops.length ? (
          <ol className='grid gap-2'>
            {stops.map((stop, i) => (
              <li key={stop.id} className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-3'>
                <PinNumber n={i + 1} />
                <StopName stop={stop} extra={daysWords(stop.days)} />
                <RemoveStop stop={stop} onRemove={remove} />
              </li>
            ))}
          </ol>
        ) : null}
        <AddStop onAdd={add} />
      </section>
      <div className='grid gap-4 border-t border-atlas-gold-muted/40 pt-4'>
        <TitleField uid={uid} trip={trip} set={set} />
        <DateFields uid={uid} trip={trip} set={set} narrow={narrow} />
        <StatusSelect uid={uid} trip={trip} set={set} />
        <NotesFold uid={uid} trip={trip} set={set} />
      </div>
      <Buttons />
    </Frame>
  );
}

// 8. Plain rows: no picture across the top, the fields and the stops as labelled rows
const PANEL = 'grid rounded-xl border border-atlas-gold-muted/40 bg-atlas-deep/50';
const PANEL_LINES = 'divide-y divide-atlas-gold-muted/30';
const row = (narrow, align = 'items-center') => `grid ${narrow ? 'grid-cols-[4.25rem_minmax(0,1fr)]' : 'grid-cols-[5.5rem_minmax(0,1fr)]'} ${align} gap-x-3 px-3 py-2.5`;

function RowsDesign({ narrow }) {
  const uid = useId();
  const picture = usePlanTripPicture('PE');
  const { trip, set, stops, add, remove, days } = useSampleTrip();
  const planned = stops.reduce((sum, stop) => sum + stop.days, 0);
  const hero = (titleId) => (
    <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4 px-5 pr-16 pt-5'>
      <span className={`relative grid size-16 overflow-hidden rounded-md border-2 ${PHOTO_FRAME}`}>
        <StopPhoto picture={picture} sizes='4rem' />
      </span>
      <div className='grid gap-1 text-left'>
        <h2 id={titleId} className={PLAIN_TITLE}>
          Plan a trip
        </h2>
        <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm text-atlas-muted'>
          <CountryFlag code='PE' className='h-3 w-4 rounded-xs' />
          <span>Starting in {countryName('PE')}</span>
        </p>
      </div>
    </div>
  );
  return (
    <Frame design='rows' narrow={narrow} hero={hero}>
      <div className={`${PANEL} ${PANEL_LINES}`}>
        <FormField id={`${uid}-title`} label='Name' required align='start' className={row(narrow)}>
          <TextInput value={trip.title} onChange={set('title')} />
        </FormField>
        <FormField id={`${uid}-from`} label='Leaving' align='start' className={row(narrow)}>
          <TripDateInput value={trip.from} onChange={set('from')} placeholder='Start date' />
        </FormField>
        <FormField id={`${uid}-to`} label='Back' align='start' className={row(narrow)}>
          <TripDateInput value={trip.to} onChange={set('to')} min={trip.from || undefined} placeholder='End date' />
        </FormField>
        <FormField id={`${uid}-status`} label='Status' align='start' className={row(narrow)}>
          <PlainOptionSelect value={trip.status} onChange={set('status')} options={TRIP_STATUSES} />
        </FormField>
        <FormField id={`${uid}-notes`} label='Notes' align='start' className={row(narrow, 'items-start')}>
          <TextAreaInput value={trip.notes} onChange={set('notes')} rows={2} placeholder='Optional' />
        </FormField>
      </div>

      <section className={PANEL} aria-labelledby={`${uid}-stops`}>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2 border-b border-atlas-gold-muted/30 px-3 py-2'>
          <h3 id={`${uid}-stops`} className={TICKET_LABEL}>
            Stops
          </h3>
          <span className='text-xs text-atlas-muted'>{days ? `${planned} of ${daysWords(days)} planned` : daysWords(planned)}</span>
        </div>
        {stops.length ? (
          <ol className={`grid ${PANEL_LINES}`}>
            {stops.map((stop, i) => (
              <li key={stop.id} className='grid grid-cols-[1.5rem_minmax(0,1fr)_auto_auto] items-center gap-3 py-2 pl-3 pr-2'>
                <span aria-hidden='true' className='text-center font-atlas text-lg font-bold text-atlas-gold'>
                  {i + 1}
                </span>
                <StopName stop={stop} />
                <span className='text-sm text-atlas-muted'>{daysWords(stop.days)}</span>
                <RemoveStop stop={stop} onRemove={remove} />
              </li>
            ))}
          </ol>
        ) : null}
        <button
          type='button'
          onClick={add}
          className={`grid grid-cols-[1.5rem_minmax(0,1fr)] items-center gap-3 rounded-b-xl px-3 py-2.5 text-left font-semibold text-atlas-gold transition-colors hover:text-atlas-gold-bright ${
            stops.length ? 'border-t border-atlas-gold-muted/30' : ''
          }`}
        >
          <FaPlus aria-hidden='true' className='justify-self-center' />
          Add a stop
        </button>
      </section>

      <Buttons />
      <Credit picture={picture} className='text-center text-atlas-muted' />
    </Frame>
  );
}

// 9. Days timeline: the trip's days, each stop's share marked in its own colour: a raised navy
// block with the map's pastel only as its thick left edge (whole pastel blocks shouted), and the
// same pastel as the stop's swatch in the list
const STOP_COLOURS = [
  { edge: 'border-map-visit-1', swatch: 'bg-map-visit-1' },
  { edge: 'border-map-visit-3', swatch: 'bg-map-visit-3' },
  { edge: 'border-map-visit-5', swatch: 'bg-map-visit-5' },
  { edge: 'border-map-visit-2', swatch: 'bg-map-visit-2' },
  { edge: 'border-map-visit-6', swatch: 'bg-map-visit-6' },
  { edge: 'border-map-visit-4', swatch: 'bg-map-visit-4' },
  { edge: 'border-map-visit-7', swatch: 'bg-map-visit-7' },
];
const stopColour = (i) => STOP_COLOURS[i % STOP_COLOURS.length];
// Past this many days the strip stops drawing more (a long trip's days would be slivers)
const MAX_DAYS_DRAWN = 42;

/** Each stop's share of the trip's first `days`, in turn, cut at its end: `[{ i, start, span }]`. */
function shares(stops, days) {
  const out = [];
  let start = 0;
  stops.forEach((stop, i) => {
    const span = Math.min(stop.days, days - start);
    if (span > 0) out.push({ i, start, span });
    start += stop.days;
  });
  return out;
}

function DayStrip({ from, days, stops }) {
  if (!days) {
    return <p className='rounded-lg border-2 border-dashed border-atlas-gold-muted/60 px-3 py-4 text-center text-sm text-atlas-muted'>Choose the trip’s days to see them here.</p>;
  }
  const drawn = Math.min(days, MAX_DAYS_DRAWN);
  const parts = shares(stops, drawn);
  const planned = stops.reduce((sum, stop) => sum + stop.days, 0);
  const free = drawn - parts.reduce((sum, part) => sum + part.span, 0);
  const start = Date.parse(`${from}T00:00:00Z`);
  // Every date under a short trip; under a long one, every seventh
  const dated = (d) => drawn <= 21 || d % 7 === 0;
  const columns = { gridTemplateColumns: `repeat(${drawn}, minmax(0, 1fr))` };
  return (
    <div className='grid gap-1.5' data-lab-day-strip=''>
      <div aria-hidden='true' className='grid gap-x-0.5 gap-y-1' style={columns}>
        {parts.map((part) => (
          <span
            key={stops[part.i].id}
            style={{ gridColumn: `${part.start + 1} / span ${part.span}` }}
            className={`grid h-10 min-w-0 items-center overflow-hidden rounded-md border-l-4 bg-atlas-raised px-1.5 text-xs font-semibold text-atlas-cream ${stopColour(part.i).edge}`}
          >
            <span className='truncate'>{stops[part.i].place}</span>
          </span>
        ))}
        {free > 0 ? (
          <span
            style={{ gridColumn: `${drawn - free + 1} / span ${free}` }}
            className='grid h-10 min-w-0 items-center overflow-hidden rounded-md border-2 border-dashed border-atlas-gold-muted/70 px-1.5 text-xs text-atlas-muted'
          >
            <span className='truncate'>{daysWords(free)} free</span>
          </span>
        ) : null}
        {Array.from({ length: drawn }, (_, d) => (
          <span key={d} style={{ gridRow: 2, gridColumn: d + 1 }} className='text-center text-[0.625rem] leading-none text-atlas-muted'>
            {dated(d) ? new Date(start + d * DAY_MS).getUTCDate() : ''}
          </span>
        ))}
      </div>
      <p className={`text-xs ${planned > days ? 'font-semibold text-atlas-alert' : 'text-atlas-muted'}`}>
        {planned > days
          ? `The stops need ${daysWords(planned - days)} more than the trip has.`
          : planned === days
            ? `All ${daysWords(days)} planned.`
            : `${planned} of ${daysWords(days)} planned.`}
      </p>
    </div>
  );
}

function DaysDesign({ narrow }) {
  const uid = useId();
  const { trip, set, stops, add, remove, changeDays, days, when } = useSampleTrip();
  const hero = (titleId) => (
    <div className='grid gap-3 px-5 pt-5'>
      <div className='grid gap-1 pr-14 text-left'>
        <h2 id={titleId} className={TICKET_LABEL}>
          Plan a trip
        </h2>
        <p className='font-atlas text-2xl font-bold leading-tight text-atlas-cream [overflow-wrap:anywhere]'>{trip.title.trim() || 'Your trip'}</p>
        <p className='text-sm text-atlas-muted'>{when ? `${when} · ${daysWords(days)}` : 'No dates yet'}</p>
      </div>
      <DayStrip from={trip.from} days={days} stops={stops} />
    </div>
  );
  return (
    <Frame design='days' narrow={narrow} hero={hero}>
      <section className='grid gap-2' aria-labelledby={`${uid}-stops`}>
        <h3 id={`${uid}-stops`} className={TICKET_LABEL}>
          Stops
        </h3>
        {stops.length ? (
          <ol className='grid gap-2'>
            {stops.map((stop, i) => (
              <li key={stop.id} className='grid grid-cols-[auto_minmax(0,1fr)_auto_auto] items-center gap-2'>
                <span aria-hidden='true' className={`size-3.5 rounded-sm ${stopColour(i).swatch}`} />
                <StopName stop={stop} />
                <span className='grid grid-cols-[auto_3.75rem_auto] items-center'>
                  <MapIconButton quiet small label={`One day less at ${stop.place}`} onClick={() => changeDays(stop.id, -1)}>
                    <FaMinus aria-hidden='true' />
                  </MapIconButton>
                  <span className='text-center text-sm'>{daysWords(stop.days)}</span>
                  <MapIconButton quiet small label={`One day more at ${stop.place}`} onClick={() => changeDays(stop.id, 1)}>
                    <FaPlus aria-hidden='true' />
                  </MapIconButton>
                </span>
                <RemoveStop stop={stop} onRemove={remove} />
              </li>
            ))}
          </ol>
        ) : null}
        <AddStop onAdd={add} />
      </section>
      <div className='grid gap-4 border-t border-atlas-gold-muted/40 pt-4'>
        <TitleField uid={uid} trip={trip} set={set} />
        <DateFields uid={uid} trip={trip} set={set} narrow={narrow} />
        <StatusSelect uid={uid} trip={trip} set={set} />
        <NotesFold uid={uid} trip={trip} set={set} />
      </div>
      <Buttons />
    </Frame>
  );
}

// 10. The route first (4) under the live cover's top (6), with the three steps (3) under the photo
function MixDesign({ narrow }) {
  const uid = useId();
  const picture = usePlanTripPicture('PE');
  const { trip, set, stops, add, remove, days, when } = useSampleTrip();
  const [step, setStep] = useState(0);
  const last = step === STEPS.length - 1;
  const totalDays = stops.reduce((sum, stop) => sum + stop.days, 0);
  const node = 'relative grid grid-cols-[2rem_minmax(0,1fr)_auto] items-center gap-3';
  const hero = coverHero({ picture, trip, narrow, facts: tripFacts(when, days, stops.length) });
  return (
    <Frame design='mix' narrow={narrow} hero={hero}>
      <ol className='relative grid grid-cols-3' aria-label='Steps'>
        <span aria-hidden='true' className='absolute left-[16.6%] right-[16.6%] top-4 border-t-2 border-dashed border-atlas-gold-muted' />
        {STEPS.map((name, i) => (
          <li key={name} className='grid justify-items-center gap-1' aria-current={i === step ? 'step' : undefined}>
            <span className={i === step ? 'rounded-full outline-2 outline-offset-2 outline-atlas-gold-bright' : ''}>
              <Disc on={i < step} dashed={i > step}>
                {i + 1}
              </Disc>
            </span>
            <span className={`text-xs font-semibold uppercase tracking-wide ${i === step ? 'text-atlas-gold-bright' : 'text-atlas-muted'}`}>{name}</span>
          </li>
        ))}
      </ol>

      {step === 0 ? (
        <section className='grid gap-2' aria-labelledby={`${uid}-route`}>
          <h5 id={`${uid}-route`} className={`grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2 ${HEAD}`}>
            <span>The route</span>
            <span className='font-main text-xs normal-case tracking-normal text-atlas-muted'>{daysWords(totalDays)} of stops</span>
          </h5>
          <ol className='relative grid gap-3'>
            <span aria-hidden='true' className='absolute bottom-4 left-[0.9375rem] top-4 w-0.5 bg-atlas-gold-muted/70' />
            <li className={node}>
              <Disc>
                <FaHome />
              </Disc>
              <span className='text-sm text-atlas-muted'>Home</span>
            </li>
            {stops.map((stop, i) => (
              <li key={stop.id} className={node}>
                <Disc on>{i + 1}</Disc>
                {/* A small ticket: the place, then a stub with its days past a dashed perforation */}
                <span className='relative grid min-w-0 grid-cols-[minmax(0,1fr)_auto] overflow-hidden rounded-lg border border-atlas-gold-muted/70 bg-atlas-raised'>
                  <span className='grid min-w-0 px-3 py-1.5'>
                    <span className='truncate font-semibold'>{stop.place}</span>
                    <span className='truncate text-xs text-atlas-muted'>{countryName(stop.code)}</span>
                  </span>
                  <span className='relative grid min-w-14 content-center justify-items-center border-l-2 border-dashed border-atlas-gold-muted/70 px-3 text-center'>
                    <span className='stub-ticket-notch absolute -top-1.5 -left-[0.4375rem] size-3 rounded-full' aria-hidden='true' />
                    <span className='stub-ticket-notch absolute -bottom-1.5 -left-[0.4375rem] size-3 rounded-full' aria-hidden='true' />
                    <span className='font-atlas text-lg font-bold leading-none text-atlas-gold'>{stop.days}</span>
                    <span className='text-[0.625rem] uppercase tracking-wide text-atlas-muted'>{stop.days === 1 ? 'day' : 'days'}</span>
                  </span>
                </span>
                <RemoveStop stop={stop} onRemove={remove} />
              </li>
            ))}
            <li className={node}>
              <Disc dashed>
                <FaPlus />
              </Disc>
              <button type='button' onClick={add} className='justify-self-start font-semibold text-atlas-gold underline underline-offset-2 hover:text-atlas-gold-bright'>
                Add a stop
              </button>
            </li>
            <li className={node}>
              <Disc>
                <FaHome />
              </Disc>
              <span className='text-sm text-atlas-muted'>Home again</span>
            </li>
          </ol>
        </section>
      ) : step === 1 ? (
        <section className='grid gap-3' aria-labelledby={`${uid}-when`}>
          <h5 id={`${uid}-when`} className={HEAD}>
            When?
          </h5>
          <DateFields uid={uid} trip={trip} set={set} narrow={narrow} />
          <StatusSelect uid={uid} trip={trip} set={set} />
        </section>
      ) : (
        <section className='grid gap-3' aria-labelledby={`${uid}-name`}>
          <h5 id={`${uid}-name`} className={HEAD}>
            Name it
          </h5>
          <TitleField uid={uid} trip={trip} set={set} label='Title' />
          <FormField id={`${uid}-notes`} label='Notes' align='start'>
            <TextAreaInput value={trip.notes} onChange={set('notes')} rows={3} placeholder='Notes (optional)' />
          </FormField>
        </section>
      )}

      <Buttons
        back={
          step ? (
            <Button quiet onClick={() => setStep(step - 1)}>
              Back
            </Button>
          ) : null
        }
        next={last ? null : <Button onClick={() => setStep(step + 1)}>Next</Button>}
      />
    </Frame>
  );
}

// Under the planner's own top (HeroFrame): the dialog as it is and the first round
const UNDER_HERO = { now: NowDesign, ticket: TicketDesign, steps: StepsDesign, route: RouteDesign, sections: SectionsDesign };
// Each with its own top
const OWN_TOP = { cover: CoverDesign, map: MapDesign, rows: RowsDesign, days: DaysDesign, mix: MixDesign };

/**
 * The map's "Plan a trip" dialog drawn on the design lab's page (22 Dec 2026, the user's wish: "and
 * do the flight log and the plan a trip panels"; utils/designLab/planTripOptions.js): `design` one
 * of PLAN_TRIP_DESIGNS' ids, opened from Peru's ticket; `narrow` a phone's width. The fields and the
 * stops work; Cancel, Create trip and the close stamp do nothing, and nothing is saved.
 */
function PlanTripSample({ design, narrow = false }) {
  const Own = OWN_TOP[design];
  if (Own) return <Own narrow={narrow} />;
  const Body = UNDER_HERO[design] ?? NowDesign;
  return (
    <HeroFrame design={design} narrow={narrow}>
      <Body narrow={narrow} />
    </HeroFrame>
  );
}

export default PlanTripSample;
