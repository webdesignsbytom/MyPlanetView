import React, { useEffect, useId, useMemo, useRef, useState } from 'react';
// Icons
import { FaPlus } from 'react-icons/fa';
import { IoClose } from 'react-icons/io5';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
// Components
import MapIconButton from '@/components/map/MapIconButton';
import TripStopItem from './TripStopItem';
import TripStopForm from './TripStopForm';
// Utils
import { STOP_FORM_BOX, plannedStop } from '@/utils/trips/plannedStops';

/**
 * The trip planner's stops (19 Dec 2026, the user's wish: "we dont have anywhere to add a new
 * location or stop … you can have multiple stops in a country or stops in many countries"): the
 * trip page's own rows (TripStopItem: up, down, a pencil and a bin) and its stop form (country,
 * landmark, town or place, days and notes), as many as wanted, in many countries or several in
 * one, kept here (`stops`, `onChange`) until "Create trip" saves them after the trip, in order.
 * Drawn as a country ticket's Moments (the same day, the user: "this plan form doesnt match my
 * other form styles. like the moments form"): a round plus level with the heading, "Add a stop",
 * which while the form is open is a red cross, "Cancel the new stop"; the form under the heading
 * in the moment form's dashed box, with no title strip (STOP_FORM_BOX, TripStopForm `planner`).
 * Adding one or cancelling closes it, the focus back on the round button.
 */
function PlanTripStops({ stops, onChange }) {
  const headingId = useId();
  const [adding, setAdding] = useState(false);
  // The landmarks' names for the rows (the map has the list already)
  const { landmarks } = useLandmarks(null);
  const names = useMemo(() => new Map(landmarks.map((l) => [l.id, l.name])), [landmarks]);
  const shown = stops.map((stop) => ({ ...stop, landmarkName: stop.landmarkId ? names.get(stop.landmarkId) || null : null }));

  const formId = useId();
  // Closing the form, or a stop going, hands focus back to the round button
  const addRef = useRef(null);
  const refocusRef = useRef(false);
  useEffect(() => {
    if (!adding && refocusRef.current) {
      refocusRef.current = false;
      addRef.current?.focus();
    }
  }, [adding, stops.length]);
  const closeAdding = () => {
    refocusRef.current = true;
    setAdding(false);
  };

  const move = (index, direction) => {
    const target = index + direction;
    if (target < 0 || target >= stops.length) return Promise.resolve();
    const next = [...stops];
    [next[index], next[target]] = [next[target], next[index]];
    onChange(next);
    return Promise.resolve();
  };
  // A stop moved to another country is no longer the place it was planned from
  const save = (index, body) => {
    onChange(stops.map((stop, i) => (i === index ? { ...stop, ...body, placeCode: body.countryCode === stop.countryCode ? stop.placeCode : null } : stop)));
    return Promise.resolve();
  };
  const remove = (index) => {
    refocusRef.current = true;
    onChange(stops.filter((_, i) => i !== index));
  };

  return (
    <section aria-labelledby={headingId} className='grid gap-2' data-plan-trip-stops=''>
      <div className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2'>
        <h3 id={headingId} className='text-left text-sm font-medium'>
          Stops{stops.length ? ` (${stops.length})` : ''}
        </h3>
        <MapIconButton
          small
          quiet={!adding}
          danger={adding}
          buttonRef={addRef}
          label={adding ? 'Cancel the new stop' : 'Add a stop'}
          expanded={adding}
          controls={adding ? formId : undefined}
          onClick={() => (adding ? closeAdding() : setAdding(true))}
          data-add-stop={adding ? 'cancel' : ''}
        >
          {adding ? <IoClose aria-hidden='true' /> : <FaPlus aria-hidden='true' />}
        </MapIconButton>
      </div>
      {adding ? (
        <section id={formId} aria-label='Add a stop' className={STOP_FORM_BOX} data-plan-stop-adding=''>
          <TripStopForm
            idPrefix='plan-stop'
            planner
            submitLabel='Add stop'
            onCancel={closeAdding}
            onSubmit={async (body) => {
              onChange([...stops, plannedStop(body)]);
              closeAdding();
            }}
          />
        </section>
      ) : null}
      {stops.length ? (
        <ol className='grid gap-2' data-plan-trip-stop-list=''>
          {shown.map((stop, index) => (
            <TripStopItem
              key={stop.id}
              stop={stop}
              index={index}
              count={stops.length}
              canEdit
              planner
              busy={false}
              onMove={(direction) => move(index, direction)}
              onSave={(body) => save(index, body)}
              onRemove={() => remove(index)}
            />
          ))}
        </ol>
      ) : null}
    </section>
  );
}

export default PlanTripStops;
