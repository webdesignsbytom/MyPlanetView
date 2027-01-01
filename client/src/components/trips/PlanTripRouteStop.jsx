import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
// Icons
import { FaPen } from 'react-icons/fa';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import MapIconButton from '@/components/map/MapIconButton';
import { Disc } from './PlanTripSteps';
// Utils
import { countryName } from '@/utils/map/countries';
import { formatDayRange } from '@/utils/functions/dates';
import { stopDays } from '@/utils/trips/planTripFacts';
import { STOP_FORM_BOX } from '@/utils/trips/plannedStops';
import '@/styles/stubTicket.css';
import { pluralWord } from '@/utils/functions/plural';

const TripStopForm = lazy(() => import('./TripStopForm'));

/**
 * One stop on the planner's route (23 Dec 2026, the user's design "Route, cover and steps"): its
 * number on the gold line and a small ticket, the place and its country on the left, and once
 * it has both days a stub with how many past a dashed perforation, its notches punched in the
 * edge. Beside it the buttons a stop has on its trip's page: up, down, edit and remove; Edit
 * opens the stop form (TripStopForm `planner`) under it, in the moment form's dashed box.
 * Closing the form hands focus back to Edit, and a stop moved from the keyboard keeps focus.
 */
function PlanTripRouteStop({ stop, index, count, onMove, onSave, onRemove }) {
  const [editing, setEditing] = useState(false);
  const name = countryName(stop.countryCode);
  const where = [stop.landmarkName, stop.placeName].filter(Boolean).join(', ');
  const label = `stop ${index + 1}, ${name}`;
  const days = stopDays(stop);

  const editRef = useRef(null);
  const refocusEditRef = useRef(false);
  useEffect(() => {
    if (!editing && refocusEditRef.current) {
      refocusEditRef.current = false;
      editRef.current?.focus();
    }
  }, [editing]);
  const closeEditing = () => {
    refocusEditRef.current = true;
    setEditing(false);
  };

  // The arrows, found in the row of buttons by their data-stop-move
  const movesRef = useRef(null);
  const directionRef = useRef(0);
  useEffect(() => {
    const direction = directionRef.current;
    if (!direction) return;
    directionRef.current = 0;
    const up = movesRef.current?.querySelector('[data-stop-move="up"]');
    const down = movesRef.current?.querySelector('[data-stop-move="down"]');
    const target = direction < 0 ? (index === 0 ? down : up) : index === count - 1 ? up : down;
    target?.focus();
  }, [index, count]);
  const move = (direction, e) => {
    // From the keyboard (`detail` 0) focus follows the stop; a click lets go of focus
    if (e.detail === 0) directionRef.current = direction;
    Promise.resolve(onMove(direction)).catch(() => {
      directionRef.current = 0;
    });
  };

  return (
    <li className='grid gap-2' data-trip-stop=''>
      <div className='relative grid min-h-14 grid-cols-[2rem_minmax(0,1fr)_auto] items-center gap-3'>
        <Disc on>{index + 1}</Disc>
        {/* A small ticket: the place, then a stub with its days past a dashed perforation */}
        <span className='relative grid min-w-0 grid-cols-[minmax(0,1fr)_auto] overflow-hidden rounded-lg border border-atlas-gold-muted/70 bg-atlas-raised'>
          <span className='grid min-w-0 px-3 py-1.5'>
            <span className='truncate font-semibold' data-stop-country=''>
              <span className='sr-only'>Stop {index + 1}: </span>
              {where || name}
            </span>
            <span className='truncate text-xs text-atlas-muted'>{where ? name : stop.arriveOn || stop.leaveOn ? formatDayRange(stop.arriveOn, stop.leaveOn) : 'No days yet'}</span>
          </span>
          {/* The stub is there with no days too (the user's wish), its number a dash */}
          <span className='relative grid min-w-14 content-center justify-items-center border-l-2 border-dashed border-atlas-gold-muted/70 px-3 text-center' data-stop-days=''>
              <span className='stub-ticket-notch absolute -top-1.5 -left-[0.4375rem] size-3 rounded-full' aria-hidden='true' />
              <span className='stub-ticket-notch absolute -bottom-1.5 -left-[0.4375rem] size-3 rounded-full' aria-hidden='true' />
              <span className='font-atlas text-lg leading-none font-bold text-atlas-gold'>{days || '–'}</span>
              <span className='text-[0.625rem] tracking-wide text-atlas-muted uppercase'>{pluralWord(days, 'day')}</span>
            </span>
        </span>
        <div ref={movesRef} className={`grid gap-1 ${count > 1 ? 'grid-cols-2' : ''}`} data-stop-actions=''>
          {/* An arrow only where the stop can go that way */}
          {index > 0 ? (
            <MapIconButton quiet small label={`Move ${label} up`} onClick={(e) => move(-1, e)} data-stop-move='up'>
              <PlaneArrow way='up' className='size-[1.1em]' />
            </MapIconButton>
          ) : null}
          {index < count - 1 ? (
            <MapIconButton quiet small label={`Move ${label} down`} onClick={(e) => move(1, e)} data-stop-move='down'>
              <PlaneArrow way='down' className='size-[1.1em]' />
            </MapIconButton>
          ) : null}
          {editing ? null : (
            <MapIconButton quiet small buttonRef={editRef} label={`Edit ${label}`} onClick={() => setEditing(true)} data-stop-edit=''>
              <FaPen aria-hidden='true' />
            </MapIconButton>
          )}
        </div>
      </div>
      {editing ? (
        <section aria-label={`Edit stop ${index + 1}`} className={`${STOP_FORM_BOX} ml-11`} data-stop-editing=''>
          <Suspense fallback={null}>
            <TripStopForm
              idPrefix={`stop-${stop.id}`}
              planner
              // The bin is in here, not on the row, which has little room (the user's wish)
              onRemove={onRemove}
              removeLabel={`Remove ${label}`}
              initial={stop}
              submitLabel='Save stop'
              onCancel={closeEditing}
              onSubmit={async (body) => {
                await onSave(body);
                closeEditing();
              }}
            />
          </Suspense>
        </section>
      ) : null}
    </li>
  );
}

export default PlanTripRouteStop;
