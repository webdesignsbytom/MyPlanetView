import React, { memo, useEffect, useMemo, useState } from 'react';
// Utils
import { REFERENCE_PX_PER_UNIT } from '@/utils/map/projection';
import { LABEL, PIN, layoutStopMarks } from '@/utils/trips/tripStopSpots';

// The pin's outline in screen pixels, its tip on the spot: the head's circle, and its sides
// as tangents from the tip (PIN in tripStopSpots.js)
const SIDE = Math.acos(PIN.HEAD_R / -PIN.HEAD_Y);
const TANGENT_X = PIN.HEAD_R * Math.sin(SIDE);
const TANGENT_Y = PIN.HEAD_Y + PIN.HEAD_R * Math.cos(SIDE);
const PIN_PATH = `M0 0L${-TANGENT_X} ${TANGENT_Y}A${PIN.HEAD_R} ${PIN.HEAD_R} 0 1 1 ${TANGENT_X} ${TANGENT_Y}Z`;

// How far a leg of the route bows out, a share of its length, always to its left
const BOW = 0.12;
// The labels move to the side with room once the map has stopped moving this long
const SETTLE_MS = 150;

// The map's view once it has settled after a move (null without a viewport), so a label near
// the edge goes to the side that stays on the map
function useSettledView(viewport) {
  const [view, setView] = useState(() => viewport?.getView?.() || null);
  useEffect(() => {
    if (!viewport?.subscribeView) return undefined;
    let timer;
    const settle = () => setView({ ...viewport.getView() });
    const later = () => {
      clearTimeout(timer);
      timer = setTimeout(settle, SETTLE_MS);
    };
    settle();
    const unsubscribe = viewport.subscribeView(later);
    return () => {
      clearTimeout(timer);
      unsubscribe();
    };
  }, [viewport]);
  return view;
}

// One leg from a stop's spot to the next one's, as a gentle curve, with its middle and heading
// for the arrow on it; none between two stops on the same spot
function legsOf(marks) {
  const legs = [];
  for (let i = 1; i < marks.length; i++) {
    const [a, b] = [marks[i - 1], marks[i]];
    const [dx, dy] = [b.x - a.x, b.y - a.y];
    const length = Math.hypot(dx, dy);
    if (length < 0.01) continue;
    const control = { x: (a.x + b.x) / 2 + dy * BOW, y: (a.y + b.y) / 2 - dx * BOW };
    legs.push({
      key: `${a.id}-${b.id}`,
      d: `M${a.x} ${a.y}Q${control.x} ${control.y} ${b.x} ${b.y}`,
      middle: { x: 0.25 * a.x + 0.5 * control.x + 0.25 * b.x, y: 0.25 * a.y + 0.5 * control.y + 0.25 * b.y },
      angle: (Math.atan2(dy, dx) * 180) / Math.PI,
    });
  }
  return legs;
}

/**
 * A trip's stops on its map (15 Dec 2026, the user's wishes: "the red dots look terrible", and
 * labels for the trip): `marks` from tripStopMarks, each a navy pin with a gold edge and its
 * number, its tip on the stop's spot, its place and days beside it in navy with a cream halo,
 * the pins joined in order by a curved dashed line with an arrow on each leg. Everything is
 * drawn in screen pixels, the same size at every zoom (scaled by `zoom`, useViewportZoom's);
 * a pin that would cover another steps aside, a dot marking its spot, and a label with no clear
 * room on either side, on the map (`viewport`'s view once it settles), is left off
 * (layoutStopMarks). Hidden from screen readers: the stops' list says the same.
 */
function StopMarkers({ marks, zoom, viewport = null }) {
  const pxPerUnit = zoom * REFERENCE_PX_PER_UNIT;
  const view = useSettledView(viewport);
  const laid = useMemo(() => layoutStopMarks(marks, pxPerUnit, view), [marks, pxPerUnit, view]);
  const legs = useMemo(() => legsOf(marks), [marks]);
  if (!marks.length) return null;
  const scale = 1 / pxPerUnit;

  return (
    <g aria-hidden='true' className='pointer-events-none' data-trip-stops=''>
      {legs.map((leg) => (
        <path key={`${leg.key}-under`} d={leg.d} className='fill-none stroke-atlas-cream stroke-[5] opacity-80 [stroke-linecap:round]' />
      ))}
      {legs.map((leg) => (
        <g key={leg.key} data-trip-leg=''>
          <path d={leg.d} className='fill-none stroke-atlas-night stroke-2 [stroke-dasharray:7_5] [stroke-linecap:round]' />
          <g transform={`translate(${leg.middle.x} ${leg.middle.y}) rotate(${leg.angle}) scale(${scale})`}>
            <path d='M-4 -5L3 0L-4 5' className='fill-none stroke-atlas-night stroke-[2.5] [stroke-linecap:round] [stroke-linejoin:round]' />
          </g>
        </g>
      ))}
      {laid.map((mark) => (
        <g key={mark.id} transform={`translate(${mark.x} ${mark.y}) scale(${scale})`} data-trip-stop-mark={mark.number}>
          {mark.dx ? <circle r={3} className='fill-atlas-night stroke-atlas-cream stroke-[1.5]' /> : null}
          <g transform={mark.dx ? `translate(${mark.dx} 0)` : undefined}>
            <ellipse cy={1} rx={6} ry={2} className='fill-atlas-night opacity-30' />
            <path d={PIN_PATH} className='fill-atlas-night stroke-atlas-gold stroke-[1.5]' />
            <text y={PIN.HEAD_Y} dy='0.36em' fontSize={mark.number > 9 ? 11 : 13} textAnchor='middle' className='fill-atlas-cream font-atlas font-bold'>
              {mark.number}
            </text>
            {mark.side ? (
              <text
                x={mark.side === 'right' ? LABEL.GAP : -LABEL.GAP}
                y={LABEL.NAME_Y}
                fontSize={LABEL.NAME_PX}
                strokeWidth={3.5}
                textAnchor={mark.side === 'right' ? 'start' : 'end'}
                className='fill-atlas-night stroke-atlas-cream font-atlas font-bold [paint-order:stroke] [stroke-linejoin:round]'
                data-trip-stop-label={mark.side}
              >
                {mark.label}
                {mark.days ? (
                  <tspan x={mark.side === 'right' ? LABEL.GAP : -LABEL.GAP} y={LABEL.DAYS_Y} fontSize={LABEL.DAYS_PX} className='font-semibold'>
                    {mark.days}
                  </tspan>
                ) : null}
              </text>
            ) : null}
          </g>
        </g>
      ))}
    </g>
  );
}

export default memo(StopMarkers);
