import React, { useMemo } from 'react';
// Components
import StopMarkers from '@/components/map/StopMarkers';
// Utils
import { REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';
import { pastelFill } from '@/utils/map/visitStatus';
import { worldByPastel } from '@/utils/trips/planTripWorld';
import { tripMapFrame, tripPlanMarks } from '@/utils/plans/houseTrip';

/**
 * The trips advert's ground (HouseTripFill): the trip planner's world, each country in the pastel
 * the map gives it, on the sea (utils/trips/planTripWorld.js, PlanTripHero's picture), drawn to the
 * box's edges, and the example trip's stops on it as the trip page's map marks them (StopMarkers:
 * numbered navy pins, their names and days, joined by the dashed route), in the map's open part
 * (`area`; none while the card covers it all). Loaded on its own, with the map's outlines, once the
 * advert has measured its box. Decorative: the advert's link says what it is.
 */
function HouseTripMap({ width, height, area = null, stops, pinScale = 1 }) {
  const land = useMemo(() => worldByPastel(), []);
  const marks = useMemo(() => tripPlanMarks(stops), [stops]);
  const frame = tripMapFrame(marks, width, height, area, pinScale);
  const { x, y, w, h } = frame?.view ?? {};
  // StopMarkers keeps the names inside the map's view (a map page's viewport): here the open part, which never moves
  const viewport = useMemo(() => (w ? { getView: () => ({ x, y, w, h }), subscribeView: () => () => {} } : null), [x, y, w, h]);
  if (!frame) return null;
  // The pins' size in CSS pixels at StopMarkers' zoom (its pins are drawn in screen pixels)
  const zoom = 1 / (frame.unitsPerPx * pinScale * REFERENCE_PX_PER_UNIT);
  return (
    <svg
      viewBox={frame.viewBox}
      preserveAspectRatio='none'
      aria-hidden='true'
      focusable='false'
      className='poster-look absolute inset-0 size-full bg-map-sea [&_circle]:[vector-effect:non-scaling-stroke] [&_path]:[vector-effect:non-scaling-stroke]'
      data-house-trip-map=''
    >
      {land.map(({ pastel, d }) => (
        <path key={pastel} d={d} className={`${pastelFill(pastel)} stroke-map-edge`} strokeWidth={0.6} />
      ))}
      {area ? <StopMarkers marks={marks} zoom={zoom} viewport={viewport} /> : null}
    </svg>
  );
}

export default HouseTripMap;
