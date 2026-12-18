import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
// Icons
import { FaPen, FaTrashAlt } from 'react-icons/fa';
import { FiArrowDown, FiArrowUp } from 'react-icons/fi';
// Components
import TripStopFormCard from './TripStopFormCard';
import MapIconButton from '@/components/map/MapIconButton';
// Utils
import { countryName } from '@/utils/map/countries';
import { formatDayRange } from '@/utils/functions/dates';

// The editors' form, loaded when editing starts: share links never download it (19 Nov 2026, the audit)
const TripStopForm = lazy(() => import('./TripStopForm'));

// One stop in the list, on one slim row: its number as a small rubber stamp, where and when,
// then the editors' buttons side by side, small round icons: up, down, a pencil and a bin
// (15 Dec 2026, the user's wish: the arrows stood one above the other, the words "Edit" and
// "Remove" on a row of their own, so each stop was tall). Moving is by buttons, not dragging,
// so it works on any device and from the keyboard; editing opens its own form card in place.
// On a phone the buttons go under the words, at the right.
// Keyboard focus survives the changes: nothing focused is disabled while saving (a click
// then is ignored), a moved stop's arrow keeps focus in its new place (or its other
// arrow, once at an end of the list), and `focusEdit` (after a neighbouring stop is
// removed) puts focus on its pencil. `planner`: the trip planner's stop, edited in the moment
// form's look with no title strip (TripStopForm `planner`), under a dashed rule in the stop's box.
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

  return (
    <li className='grid gap-3 rounded-lg border-2 border-dashed border-poster-brown/60 bg-paper-cream px-3 py-2' data-trip-stop=''>
      <div className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-x-3 gap-y-1.5 sm:grid-cols-[auto_minmax(0,1fr)_auto]'>
        <span
          aria-hidden='true'
          className='grid size-8 -rotate-6 place-items-center rounded-full border-4 border-double border-poster-red bg-poster-paper font-travel text-base text-poster-red-deep'
        >
          {index + 1}
        </span>
        <div className='grid min-w-0'>
          <p className='font-semibold leading-snug'>
            <span className='sr-only'>Stop {index + 1}: </span>
            <span className='font-travel text-lg uppercase tracking-wide text-poster-red-deep'>{name}</span>
            {where ? <span className='font-normal'> — {where}</span> : null}
          </p>
          {stop.arriveOn || stop.leaveOn ? <p className='text-sm opacity-80'>{formatDayRange(stop.arriveOn, stop.leaveOn)}</p> : null}
          {stop.notes ? <p className='text-sm'>{stop.notes}</p> : null}
        </div>
        {canEdit ? (
          <div ref={movesRef} className='col-span-2 grid grid-flow-col justify-end gap-1.5 sm:col-span-1' data-stop-actions=''>
            <MapIconButton quiet small label={`Move ${label} up`} onClick={(e) => move(-1, e)} disabled={index === 0} data-stop-move='up'>
              <FiArrowUp aria-hidden='true' />
            </MapIconButton>
            <MapIconButton quiet small label={`Move ${label} down`} onClick={(e) => move(1, e)} disabled={index === count - 1} data-stop-move='down'>
              <FiArrowDown aria-hidden='true' />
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
        ) : null}
      </div>

      {editing && planner ? (
        // In the stop's own dashed box, under a dashed rule: a box of its own there was one too many
        <section aria-label={`Edit stop ${index + 1}`} className='grid border-t-2 border-dashed border-poster-brown/40 pt-3' data-stop-editing=''>
          <Suspense fallback={null}>
            <TripStopForm
              idPrefix={`stop-${stop.id}`}
              planner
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
      ) : editing ? (
        <TripStopFormCard title={`Edit stop ${index + 1}`} closeLabel={`Stop editing ${label}`} onClose={closeEditing} autoFocus>
          <Suspense fallback={null}>
            <TripStopForm
              idPrefix={`stop-${stop.id}`}
              initial={stop}
              submitLabel='Save stop'
              onCancel={closeEditing}
              onSubmit={async (body) => {
                await onSave(body);
                closeEditing();
              }}
            />
          </Suspense>
        </TripStopFormCard>
      ) : null}
    </li>
  );
}

export default TripStopItem;
