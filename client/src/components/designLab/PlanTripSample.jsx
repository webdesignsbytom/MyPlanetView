import React, { useId, useRef, useState } from 'react';
// Icons
import { FaHome, FaPlus } from 'react-icons/fa';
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
import TripDateInput from '@/components/trips/TripDateInput';
import { LabDialogFrame, TICKET_LABEL } from './shareDialog/labParts';
// Hooks
import usePlanTripPicture from '@/hooks/usePlanTripPicture';
// Utils
import { countryName } from '@/utils/map/countries';
import { STOP_FORM_BOX } from '@/utils/trips/plannedStops';
import { TRIP_STATUSES } from '@/utils/trips/tripStatus';
import { FIRST_SAMPLE_STOPS, SAMPLE_STOPS } from '@/utils/designLab/planTripOptions';

const NOTHING = () => {};
// The site's buttons at their usual size: the blue secondary one, the chosen one burgundy
const CHOICE_SIZE = '[--btn-leading:1.25rem] [--btn-pad-x:0.5rem] [--btn-pad-y:0.5rem] [--btn-size:1rem]';
const choice = (on) => `${on ? 'btn-poster' : 'btn-paper'} ${CHOICE_SIZE}`;
// On a phone, smaller, so "On the trip" stays on one line in its third
const NARROW_CHOICE = 'whitespace-nowrap [--btn-pad-x:0.25rem] [--btn-size:0.8125rem]';
// A field's label over it
const STACKED = 'grid grid-cols-1 gap-y-2';
// The planner is 28rem wide; a phone's screen across
const SIZES = '(max-width: 28rem) 100vw, 28rem';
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

// The first round's designs, under the planner's own top (PlanTripHero:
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

// The three steps' names (the mix's: where, when, name it)
const STEPS = ['Where', 'When', 'Name it'];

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

// Under the planner's own top (HeroFrame): the first round's one left
const UNDER_HERO = { sections: SectionsDesign };
// Each with its own top
const OWN_TOP = { cover: CoverDesign, mix: MixDesign };

/**
 * The map's "Plan a trip" dialog drawn on the design lab's page (22 Dec 2026, the user's wish: "and
 * do the flight log and the plan a trip panels"; utils/designLab/planTripOptions.js): `design` one
 * of PLAN_TRIP_DESIGNS' ids, opened from Peru's ticket; `narrow` a phone's width. The fields and the
 * stops work; Cancel, Create trip and the close stamp do nothing, and nothing is saved.
 */
function PlanTripSample({ design, narrow = false }) {
  const Own = OWN_TOP[design];
  if (Own) return <Own narrow={narrow} />;
  const Body = UNDER_HERO[design] ?? SectionsDesign;
  return (
    <HeroFrame design={design} narrow={narrow}>
      <Body narrow={narrow} />
    </HeroFrame>
  );
}

export default PlanTripSample;
