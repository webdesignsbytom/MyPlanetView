import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
// Icons
import { FaPen, FaTrashAlt } from 'react-icons/fa';
import { FiCalendar } from 'react-icons/fi';
// Components
import TripStopFormCard from './TripStopFormCard';
import PlaneArrow from '@/components/common/PlaneArrow';
import MapIconButton from '@/components/map/MapIconButton';
// Utils
import { countryName } from '@/utils/map/countries';
import { formatDayRange } from '@/utils/functions/dates';
// Styles: the slim ticket's (the stub, its perforation and notches)
import '@/styles/stubTicket.css';

// The editors' form, loaded when editing starts: share links never download it (19 Nov 2026, the audit)
const TripStopForm = lazy(() => import('./TripStopForm'));

// A punched notch at each end of the stub's perforation, showing the card's own colour (the
// challenge leaderboard's slim tickets, styles/stubTicket.css)
const NOTCH = 'stub-ticket-notch absolute -right-2.5 size-5 rounded-full';

// One stop in the list, on one slim row: its number as a small rubber stamp, where and when,
// then the editors' buttons side by side, small round icons: up, down, a pencil and a bin
// (15 Dec 2026, the user's wish: the arrows stood one above the other, the words "Edit" and
// "Remove" on a row of their own, so each stop was tall). Moving is by buttons, not dragging,
// so it works on any device and from the keyboard; editing opens its own form card in place.
// On a phone the buttons go under the words, at the right.
// Keyboard focus survives the changes: nothing focused is disabled while saving (a click
// then is ignored), a moved stop's arrow keeps focus in its new place (or its other
// arrow, once at an end of the list), and `focusEdit` (after a neighbouring stop is
// removed) puts focus on its pencil. `planner`: the trip planner's stop, in a dashed box, edited in
// the moment form's look with no title strip (TripStopForm `planner`), under a dashed rule in it.
// On the trip page (19 Dec 2026, the user's wish: "Stops need restyling in the ticket theme") each
// stop is a slim ticket, as a challenge's leaderboard rows are (stub-ticket-slim): its number
// stamped in gold on a stub, "Stop" under it, behind a dashed perforation punched at both ends;
// then its country in bold capitals, where, its days with a calendar, its notes and the buttons.
function TripStopItem({ stop, index, count, canEdit, busy, onMove, onSave, onRemove, focusEdit = false, onFocused, planner = false }) {
  const [editing, setEditing] = useState(false);
  const where = [stop.landmarkName, stop.placeName].filter(Boolean).join(', ');
  const name = countryName(stop.countryCode);
  const label = `stop ${index + 1}, ${name}`;
  // Closing the form hands focus back to its Edit button
  const editButtonRef = useRef(null);
  const refocusEditRef = useRef(false);
  useEffect(() => {
    if (!editing && refocusEditRef.current) {
      refocusEditRef.current = false;
      editButtonRef.current?.focus();
    }
  }, [editing]);
  const closeEditing = () => {
    refocusEditRef.current = true;
    setEditing(false);
  };

  useEffect(() => {
    if (!focusEdit) return;
    editButtonRef.current?.focus();
    onFocused?.();
  }, [focusEdit, onFocused]);

  // The arrows, found in the row of buttons by their data-stop-move
  const movesRef = useRef(null);
  const moveDirectionRef = useRef(0);
  useEffect(() => {
    const direction = moveDirectionRef.current;
    if (!direction) return;
    moveDirectionRef.current = 0;
    const up = movesRef.current?.querySelector('[data-stop-move="up"]');
    const down = movesRef.current?.querySelector('[data-stop-move="down"]');
    const atTop = index === 0;
    const atBottom = index === count - 1;
    const target = direction < 0 ? (atTop ? down : up) : atBottom ? up : down;
    target?.focus();
  }, [index, count]);

  const move = (direction, e) => {
    if (busy) return;
    // From the keyboard (Enter or Space: `detail` 0) focus follows the stop; a click lets
    // go of focus, as every round stamp does
    const fromKeyboard = e.detail === 0;
    if (fromKeyboard) moveDirectionRef.current = direction;
    Promise.resolve(onMove(direction)).catch(() => {
      moveDirectionRef.current = 0;
    });
  };

  const details = (
    <div className={`grid min-w-0 ${planner ? '' : 'gap-0.5'}`}>
      <p className='font-semibold leading-snug'>
        <span className='sr-only'>Stop {index + 1}: </span>
        {planner ? (
          <span className='font-travel text-lg uppercase tracking-wide text-poster-red-deep'>{name}</span>
        ) : (
          <span className='font-bold uppercase tracking-wide text-atlas-title' data-stop-country=''>
            {name}
          </span>
        )}
        {where ? <span className='font-normal'> — {where}</span> : null}
      </p>
      {stop.arriveOn || stop.leaveOn ? (
        planner ? (
          <p className='text-sm opacity-80'>{formatDayRange(stop.arriveOn, stop.leaveOn)}</p>
        ) : (
          <p className='grid grid-flow-col items-center justify-start gap-1.5 text-sm' data-stop-days=''>
            <FiCalendar aria-hidden='true' className='text-atlas-gold' />
            <span>{formatDayRange(stop.arriveOn, stop.leaveOn)}</span>
          </p>
        )
      ) : null}
      {stop.notes ? <p className='text-sm'>{stop.notes}</p> : null}
    </div>
  );

  const buttons = canEdit ? (
    <div ref={movesRef} className={`grid grid-flow-col justify-end gap-1.5 ${planner ? 'col-span-2 sm:col-span-1' : ''}`} data-stop-actions=''>
      <MapIconButton quiet small label={`Move ${label} up`} onClick={(e) => move(-1, e)} disabled={index === 0} data-stop-move='up'>
        <PlaneArrow way='up' className='size-[1.1em]' />
      </MapIconButton>
      <MapIconButton quiet small label={`Move ${label} down`} onClick={(e) => move(1, e)} disabled={index === count - 1} data-stop-move='down'>
        <PlaneArrow way='down' className='size-[1.1em]' />
      </MapIconButton>
      {editing ? null : (
        <>
          <MapIconButton quiet small buttonRef={editButtonRef} label={`Edit ${label}`} onClick={() => setEditing(true)} data-stop-edit=''>
            <FaPen aria-hidden='true' />
          </MapIconButton>
          <MapIconButton danger small label={`Remove ${label}`} onClick={busy ? undefined : onRemove} data-stop-remove=''>
            <FaTrashAlt aria-hidden='true' />
          </MapIconButton>
        </>
      )}
    </div>
  ) : null;

  const form = (
    <Suspense fallback={null}>
      <TripStopForm
        idPrefix={`stop-${stop.id}`}
        planner={planner}
        initial={stop}
        submitLabel='Save stop'
        onCancel={closeEditing}
        onSubmit={async (body) => {
          await onSave(body);
          closeEditing();
        }}
      />
    </Suspense>
  );

  if (planner) {
    return (
      <li className='grid gap-3 rounded-lg border-2 border-dashed border-poster-brown/60 bg-paper-cream px-3 py-2' data-trip-stop=''>
        <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-3 gap-y-1.5 sm:grid-cols-[auto_minmax(0,1fr)_auto]'>
          <span
            aria-hidden='true'
            className='grid size-8 -rotate-6 place-items-center rounded-full border-4 border-double border-poster-red bg-poster-paper font-travel text-base text-poster-red-deep'
          >
            {index + 1}
          </span>
          {details}
          {buttons}
        </div>
        {editing ? (
          // In the stop's own dashed box, under a dashed rule: a box of its own there was one too many
          <section aria-label={`Edit stop ${index + 1}`} className='grid border-t-2 border-dashed border-poster-brown/40 pt-3' data-stop-editing=''>
            {form}
          </section>
        ) : null}
      </li>
    );
  }

  return (
    <li className='stub-ticket stub-ticket-slim relative grid grid-cols-[4rem_minmax(0,1fr)] overflow-hidden sm:grid-cols-[5rem_minmax(0,1fr)]' data-trip-stop=''>
      <span aria-hidden='true' className='stub-ticket-stub relative grid content-center justify-items-center gap-1.5 border-r-2 border-dashed px-2 py-3' data-stop-stub=''>
        <span className='grid size-10 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-base font-bold text-atlas-gold'>
          {index + 1}
        </span>
        <span className='text-2xs font-bold uppercase leading-none tracking-xl text-atlas-gold'>Stop</span>
        <span className={`${NOTCH} -top-2.5`} />
        <span className={`${NOTCH} -bottom-2.5`} />
      </span>
      <div className='grid min-w-0 content-center gap-3 px-4 py-3 sm:px-5'>
        <div className='grid grid-cols-[minmax(0,1fr)] items-center gap-x-3 gap-y-2 sm:grid-cols-[minmax(0,1fr)_auto]'>
          {details}
          {buttons}
        </div>
        {editing ? (
          <TripStopFormCard title={`Edit stop ${index + 1}`} closeLabel={`Stop editing ${label}`} onClose={closeEditing} autoFocus>
            {form}
          </TripStopFormCard>
        ) : null}
      </div>
    </li>
  );
}

export default TripStopItem;
