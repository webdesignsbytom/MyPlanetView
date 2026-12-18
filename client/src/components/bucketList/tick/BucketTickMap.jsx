import React, { useMemo } from 'react';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';
// Utils
import { tickMapPin, tickMapView } from '@/utils/bucketList/tickMap';

// The pin: a teardrop with a hole, its point at 0,0, one unit tall (scaled to the picture)
const PIN = 'M0 0C-.2-.28-.36-.48-.36-.68A.36.36 0 1 1 .36-.68C.36-.48.2-.28 0 0Z';

/**
 * The tick form's small map (18 Dec 2026, the user's design): the chosen country (`countryCode`)
 * close up in burgundy with a gold edge and its name in gold capitals, its neighbours in their
 * pastels, dimmed, on the navy sea, and the tick's pin (`spot`) once one is set. A picture only:
 * "Choose on map" opens the big map to place the pin (the user's choice). With no country chosen
 * yet, a dashed box the same size says to choose one. It fills the room its row gives it.
 */
function BucketTickMap({ countryCode, spot }) {
  const splitUk = useSplitUk();
  const view = useMemo(() => tickMapView(countryCode, { splitUk }), [countryCode, splitUk]);
  const pin = tickMapPin(spot, view);
  // At least 11rem tall, and as tall as its row gives it: on a wide screen the rest of the form's
  // right column, however tall the left one grows (19 Dec 2026, the user's wish). The picture
  // lies over the frame (absolute), so its own shape never makes the column taller
  const frame = 'relative grid h-full min-h-44 overflow-hidden rounded-md border';

  if (!view) {
    return (
      <div className={`${frame} place-items-center border-dashed border-atlas-gold-muted/60 p-4 text-center text-sm text-atlas-muted`} data-tick-map='empty'>
        Choose the country, and it shows here.
      </div>
    );
  }
  const { label } = view;
  return (
    <div className={`${frame} border-atlas-gold-muted bg-atlas-deep`} data-tick-map={countryCode}>
      <svg viewBox={view.viewBox} preserveAspectRatio='xMidYMid meet' className='absolute inset-0 h-full w-full' aria-hidden='true' focusable='false'>
        {view.places.map((place) =>
          place.chosen ? (
            <path
              key={place.code}
              d={place.d}
              className='fill-(--atlas-red-top) stroke-(--atlas-gold)'
              strokeWidth={1.5}
              strokeLinejoin='round'
              vectorEffect='non-scaling-stroke'
              data-tick-map-place={place.code}
              data-chosen=''
            />
          ) : (
            <path
              key={place.code}
              d={place.d}
              style={{ fill: `var(--map-visit-${place.colour})` }}
              fillOpacity={0.32}
              className='stroke-(--atlas-gold-muted)'
              strokeOpacity={0.45}
              strokeWidth={0.75}
              vectorEffect='non-scaling-stroke'
              data-tick-map-place={place.code}
            />
          ),
        )}
        {view.dot ? (
          <circle
            cx={view.dot.x}
            cy={view.dot.y}
            r={view.dot.r}
            className='fill-(--atlas-red-top) stroke-(--atlas-gold)'
            strokeWidth={1.5}
            vectorEffect='non-scaling-stroke'
            data-tick-map-place={countryCode}
            data-chosen=''
          />
        ) : null}
        <text
          x={label.x}
          y={label.y}
          fontSize={label.size}
          textAnchor='middle'
          className='fill-(--atlas-gold) stroke-(--atlas-deep) font-atlas font-semibold'
          strokeWidth={label.size * 0.18}
          paintOrder='stroke'
          letterSpacing={label.size * 0.12}
          data-tick-map-label=''
        >
          {label.text}
        </text>
        {pin ? (
          <g transform={`translate(${pin.x} ${pin.y}) scale(${pin.height})`} data-tick-map-pin=''>
            <path d={PIN} className='fill-(--atlas-gold) stroke-(--atlas-deep)' strokeWidth={1.25} vectorEffect='non-scaling-stroke' />
            <circle cy={-0.68} r={0.14} className='fill-(--atlas-red-top)' />
          </g>
        ) : null}
      </svg>
    </div>
  );
}

export default BucketTickMap;
