import React, { useId } from 'react';
// Data
import { PLANE_ICON } from '@/utils/data/svgIcons';
// Utils
import { planStampWords } from '@/utils/plans/planStamp';

// The ring's middle in the drawing's units (its box is -70 to 270 across, 0 to 200 down, the
// waves' room either side), as the statistics' World coverage stamp is drawn
const MIDDLE = 100;
// The outer ring's outside edge, and the gap a wave leaves before it
const RING_EDGE = 95.5;
const WAVE_GAP = 2;
// Four wavy cancellation lines from the ring's edge, drawn again mirrored on the left
const WAVES = [78, 92, 106, 120].map((y) => {
  const start = MIDDLE + Math.sqrt(RING_EDGE ** 2 - (y - MIDDLE) ** 2) + WAVE_GAP;
  return `M ${start.toFixed(2)} ${y} q 5.5 -5 11 0 t 11 0 t 11 0 t 11 0 t 11 0 t 11 0`;
});

// A five-pointed star of radius 7 round (0, 0), point up
const STAR = Array.from({ length: 10 }, (_, i) => {
  const angle = (Math.PI / 5) * i - Math.PI / 2;
  const r = i % 2 ? 3 : 7;
  return `${(Math.cos(angle) * r).toFixed(2)},${(Math.sin(angle) * r).toFixed(2)}`;
}).join(' ');
const STAR_GAP = 17;

/**
 * The map's plan as a passport postmark (19 Dec 2026, the user's wish: "a stamp for your plan
 * level. a cool stamp like we have in the stats panel"), in the World coverage stamp's look: a
 * double ring with "My Planet View" over its top and "Travel class" under it, a dot either side,
 * wavy cancellation lines either side, and in the middle a star for each step up (Economy one,
 * Business two, First Class three), the class in large capitals over "CLASS", and a plane.
 * `planId`: the map's plan (`map.plan.id`). One picture, named by its class.
 */
function PlanStamp({ planId }) {
  const uid = useId();
  const { id, name, word, stars } = planStampWords(planId);
  // A long word a little smaller, so it stays inside the inner ring
  const wordSize = word.length > 7 ? 16 : 18;
  return (
    <div role='img' aria-label={`Travel class: ${name}`} className='mx-auto w-full max-w-[20rem]' data-plan-stamp={id}>
      <svg viewBox='-70 0 340 200' aria-hidden='true' focusable='false' className='block w-full text-atlas-gold'>
        <defs>
          <path id={`${uid}-top`} d={`M 30 ${MIDDLE} A 70 70 0 0 1 170 ${MIDDLE}`} />
          <path id={`${uid}-bottom`} d={`M 18 ${MIDDLE} A 82 82 0 0 0 182 ${MIDDLE}`} />
        </defs>
        <g fill='none' stroke='currentColor'>
          <circle cx={MIDDLE} cy={MIDDLE} r='94' strokeWidth='3' />
          <circle cx={MIDDLE} cy={MIDDLE} r='89' strokeWidth='1' />
          <circle cx={MIDDLE} cy={MIDDLE} r='64' strokeWidth='1.5' />
          <circle cx={MIDDLE} cy={MIDDLE} r='60' strokeWidth='0.75' strokeDasharray='2 2.5' />
          {[null, `translate(${2 * MIDDLE} 0) scale(-1 1)`].map((flip) => (
            <g key={flip || 'right'} transform={flip || undefined} strokeWidth='1.75' strokeLinecap='round' opacity='0.7' data-stamp-waves=''>
              {WAVES.map((d) => (
                <path key={d} d={d} />
              ))}
            </g>
          ))}
        </g>
        <g fill='currentColor' className='font-atlas' fontSize='13' fontWeight='700' letterSpacing='2.2'>
          <text>
            <textPath href={`#${uid}-top`} startOffset='50%' textAnchor='middle'>
              MY PLANET VIEW
            </textPath>
          </text>
          <text>
            <textPath href={`#${uid}-bottom`} startOffset='50%' textAnchor='middle'>
              TRAVEL CLASS
            </textPath>
          </text>
          <circle cx={MIDDLE - 76.5} cy={MIDDLE} r='2.6' />
          <circle cx={MIDDLE + 76.5} cy={MIDDLE} r='2.6' />
          {/* A star for each step up, in a row over the class */}
          <g data-plan-stars={stars}>
            {Array.from({ length: stars }, (_, i) => (
              <polygon key={i} points={STAR} transform={`translate(${MIDDLE + (i - (stars - 1) / 2) * STAR_GAP} 64)`} />
            ))}
          </g>
        </g>
        {/* The class, cream on the gold's ring */}
        <g fill='currentColor' className='font-atlas text-atlas-cream' fontWeight='700' textAnchor='middle'>
          <text x={MIDDLE} y='100' fontSize={wordSize} letterSpacing='1.2' data-plan-word=''>
            {word}
          </text>
          <text x={MIDDLE} y='117' fontSize='11' letterSpacing='4.5' className='text-atlas-gold'>
            CLASS
          </text>
        </g>
        {/* A plane under the class, at the foot of the inner ring */}
        <svg x='89' y='126' width='22' height='20' viewBox={PLANE_ICON.viewBox} fill='currentColor'>
          {PLANE_ICON.paths.map((d) => (
            <path key={d} d={d} />
          ))}
        </svg>
      </svg>
    </div>
  );
}

export default PlanStamp;
