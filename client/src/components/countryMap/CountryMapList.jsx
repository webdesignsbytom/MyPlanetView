import React from 'react';
import { FaCheck, FaChevronRight, FaHome } from 'react-icons/fa';
// Components
import { MomentSpotIcon } from '@/components/map/MomentSpotPins';
import LandmarkKindIcon from './LandmarkKindIcon';
// Utils
import { VISIT_STATUS_LABELS } from '@/utils/map/visitStatus';

// A row of the list: the panel's whole width, thin gold lines between rows (the list's `divide-y`)
const ROW =
  'grid w-full cursor-pointer items-center gap-3 px-2 py-2 text-left text-base font-semibold leading-snug text-atlas-cream transition hover:bg-atlas-gold/10 focus-visible:outline-offset-[-3px] motion-reduce:transition-none';
const LIST = 'grid divide-y divide-atlas-gold-muted/30 border-b border-atlas-gold-muted/30';

const been = (status) => status === 'VISITED' || status === 'LIVED';

/**
 * A section's heading in gold capitals over a gold line, with a note on the right (the states'
 * "2/9 visited").
 */
function ListHeading({ children, note = null }) {
  return (
    <div className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-3 border-b border-atlas-gold pb-1.5'>
      <h3 className='text-lg uppercase tracking-wide text-atlas-title'>{children}</h3>
      {note}
    </div>
  );
}

/**
 * How the map stands with a state, as a ring on the right: empty when not been, dashed for
 * "want to go", filled gold with a tick when visited and with a house when lived there. The
 * words are the button's, for screen readers; the ring's tooltip says them too.
 */
function StatusRing({ status }) {
  const filled = been(status);
  const Mark = status === 'LIVED' ? FaHome : FaCheck;
  return (
    <span
      aria-hidden='true'
      title={status ? VISIT_STATUS_LABELS[status] : 'Not been yet'}
      data-state-mark={status ?? 'none'}
      className={`grid h-5 w-5 place-items-center rounded-full border-[1.5px] border-atlas-gold ${filled ? 'bg-atlas-gold text-atlas-deep' : ''} ${
        status === 'WANT_TO_GO' ? 'border-dashed' : ''
      }`}
    >
      {filled ? <Mark className='h-2.5 w-2.5' /> : null}
    </span>
  );
}

/**
 * A country map's states, landmarks and pins as a list (19 Nov 2026, the audit): the way in from
 * the keyboard or a screen reader, as the country list is for the world map, since the shapes and
 * pins on the map answer only a press. The content of a panel in the middle of the screen,
 * opened from the map's list stamp (CountryMapView), headed by the country's outline and name
 * (18 Dec 2026, the user's design). Each state is a row with how the map stands with it as a ring
 * on the right, and opens its card (`onOpenState(code, button)`, the card beside the button);
 * each landmark model drawn (`models`) a row with its icon and an arrow, opening its card
 * (`onOpenModel(id, button)`); each pin its panel (`onOpenPin(id)`). `word` is the country's
 * `[one, many]` ("state", "states").
 */
function CountryMapList({ areas, statuses, pins, word, models = [], onOpenState, onOpenModel, onOpenPin }) {
  const states = areas.filter((area) => area.code).sort((a, b) => a.name.localeCompare(b.name));
  const landmarks = [...models].sort((a, b) => a.name.localeCompare(b.name));
  const many = word?.[1] || 'states';
  const visited = states.filter((area) => been(statuses.get(area.code))).length;

  return (
    <>
      <section className='grid gap-1'>
        <ListHeading
          note={
            <p className='text-sm text-atlas-cream' data-list-state-count=''>
              <span aria-hidden='true'>
                {visited}/{states.length} visited
              </span>
              <span className='sr-only'>
                {visited} of {states.length} {many} visited
              </span>
            </p>
          }
        >
          {`${many[0].toUpperCase()}${many.slice(1)}`}
        </ListHeading>
        <ul className={LIST}>
          {states.map((area) => {
            const status = statuses.get(area.code);
            return (
              <li key={area.code} className='grid'>
                <button type='button' onClick={(e) => onOpenState(area.code, e.currentTarget)} className={`${ROW} grid-cols-[minmax(0,1fr)_auto]`}>
                  <span className='break-words'>{area.name}</span>
                  <span className='sr-only'>{status ? VISIT_STATUS_LABELS[status] : 'Not been yet'}</span>
                  <StatusRing status={status} />
                </button>
              </li>
            );
          })}
        </ul>
      </section>
      {landmarks.length && onOpenModel ? (
        <section className='grid gap-1'>
          <ListHeading>Landmarks</ListHeading>
          <ul className={LIST}>
            {landmarks.map((model) => (
              <li key={model.id} className='grid'>
                <button
                  type='button'
                  data-list-model={model.id}
                  onClick={(e) => onOpenModel(model.id, e.currentTarget)}
                  className={`${ROW} grid-cols-[2rem_minmax(0,1fr)_auto]`}
                >
                  <LandmarkKindIcon model={model} className='h-7 w-7 justify-self-center text-atlas-gold' />
                  <span className='break-words'>{model.name}</span>
                  <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' />
                </button>
              </li>
            ))}
          </ul>
        </section>
      ) : null}
      <section className='grid gap-1'>
        <ListHeading>Pins</ListHeading>
        {pins.length ? (
          <ul className={LIST}>
            {pins.map((pin) => (
              <li key={pin.id} className='grid'>
                <button type='button' onClick={() => onOpenPin(pin.id)} className={`${ROW} grid-cols-[2rem_minmax(0,1fr)_auto]`}>
                  <MomentSpotIcon className='h-5 w-5 justify-self-center' />
                  <span className='break-words'>{pin.name}</span>
                  <FaChevronRight aria-hidden='true' className='text-sm text-atlas-gold' />
                </button>
              </li>
            ))}
          </ul>
        ) : (
          <p className='px-2 pt-1 text-base text-atlas-cream'>No pins yet.</p>
        )}
      </section>
    </>
  );
}

export default CountryMapList;
