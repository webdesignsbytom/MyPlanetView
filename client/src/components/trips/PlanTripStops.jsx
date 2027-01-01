import React, { useEffect, useId, useMemo, useRef, useState } from 'react';
// Icons
import { FaHome, FaPlus, FaSuitcaseRolling } from 'react-icons/fa';
// Hooks
import useLandmarks from '@/hooks/useLandmarks';
// Components
import Button from '@/components/common/Button';
import PlanTripRouteStop from './PlanTripRouteStop';
import { Disc } from './PlanTripSteps';
import TripStopForm from './TripStopForm';
// Utils
import { STOP_FORM_BOX, plannedStop } from '@/utils/trips/plannedStops';
import { stopDays } from '@/utils/trips/planTripFacts';
import { plural } from '@/utils/functions/plural';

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
  // Opening the form scrolls the card so its top is a tenth of the way down the card's scrolling
  // part (23 Dec 2026, the user's wish), after the focus has gone to its first field, which scrolls
  // too; gently, or at once for someone who asks for less motion
  useEffect(() => {
    if (!adding) return undefined;
    const frame = requestAnimationFrame(() => {
      const form = document.getElementById(formId);
      const body = form?.closest('[data-modal-body]');
      if (!form || !body) return;
      const top = form.getBoundingClientRect().top - body.getBoundingClientRect().top;
      const reduced = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
      body.scrollTo({ top: body.scrollTop + top - body.clientHeight * 0.1, behavior: reduced ? 'auto' : 'smooth' });
    });
    return () => cancelAnimationFrame(frame);
  }, [adding, formId]);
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

  // Every row of the route as tall as a stop's ticket, so the circles on the line are evenly spaced
  const node = 'relative grid min-h-14 grid-cols-[2rem_minmax(0,1fr)_auto] items-center gap-3';
  const planned = stops.reduce((sum, stop) => sum + stopDays(stop), 0);
  return (
    <section aria-labelledby={headingId} className='grid gap-2' data-plan-trip-stops=''>
      <h3 id={headingId} className='grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2 text-left font-travel text-lg tracking-wide text-colour9 uppercase'>
        <span>Plan the route</span>
        {planned ? <span className='font-main text-xs tracking-normal text-atlas-muted normal-case'>{plural(planned, 'day')} of stops</span> : null}
      </h3>
      <ol className='relative grid gap-3' data-plan-trip-stop-list=''>
        <span aria-hidden='true' className='absolute top-4 bottom-4 left-[0.9375rem] w-0.5 bg-atlas-gold-muted/70' />
        <li className={node}>
          <Disc>
            <FaHome />
          </Disc>
          <span className='text-sm text-atlas-muted'>Home</span>
        </li>
        {shown.map((stop, index) => (
          <PlanTripRouteStop
            key={stop.id}
            stop={stop}
            index={index}
            count={stops.length}
            onMove={(direction) => move(index, direction)}
            onSave={(body) => save(index, body)}
            onRemove={() => remove(index)}
          />
        ))}
        <li className={node}>
          <Disc dashed>{/* The trip's suitcase while the form is open, in place of the plus (the user's wish) */}
          {adding ? <FaSuitcaseRolling /> : <FaPlus />}</Disc>
          {adding ? (
            // The delete red, as every cancel
            <span className='grid justify-self-start'>
              <Button small danger ref={addRef} ariaExpanded ariaControls={formId} onClick={closeAdding}>
                Cancel the new stop
              </Button>
            </span>
          ) : (
            <button
              ref={addRef}
              type='button'
              aria-expanded='false'
              onClick={() => setAdding(true)}
              className='justify-self-start font-semibold text-atlas-gold underline underline-offset-2 hover:text-atlas-gold-bright'
            >
              Add a stop
            </button>
          )}
        </li>
        {adding ? (
          <li>
            <section id={formId} aria-label='Add a stop' className={`${STOP_FORM_BOX} ml-11`} data-plan-stop-adding=''>
              <TripStopForm
                idPrefix='plan-stop'
                planner
                // Starts in the country of the stop before it, the day that one ends (23 Dec 2026, the user's wish)
                initial={{ countryCode: stops.at(-1)?.countryCode || '', arriveOn: stops.at(-1)?.leaveOn || '' }}
                submitLabel='Add stop'
                onCancel={closeAdding}
                onSubmit={async (body) => {
                  onChange([...stops, plannedStop(body)]);
                  closeAdding();
                }}
              />
            </section>
          </li>
        ) : null}
        <li className={node}>
          <Disc>
            <FaHome />
          </Disc>
          <span className='text-sm text-atlas-muted'>Home again</span>
        </li>
      </ol>
    </section>
  );
}

export default PlanTripStops;
