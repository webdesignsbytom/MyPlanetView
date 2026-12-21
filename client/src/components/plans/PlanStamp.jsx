import React from 'react';
// Components
import WavyPostmark, { POSTMARK_MIDDLE as MIDDLE } from '@/components/common/WavyPostmark';
// Data
import { PLANE_ICON } from '@/utils/data/svgIcons';
// Utils
import { planStampWords } from '@/utils/plans/planStamp';

// A five-pointed star of radius 7 round (0, 0), point up
const STAR = Array.from({ length: 10 }, (_, i) => {
  const angle = (Math.PI / 5) * i - Math.PI / 2;
  const r = i % 2 ? 3 : 7;
  return `${(Math.cos(angle) * r).toFixed(2)},${(Math.sin(angle) * r).toFixed(2)}`;
}).join(' ');
const STAR_GAP = 17;

/**
 * The map's plan as a passport postmark (19 Dec 2026, the user's wish: "a stamp for your plan
 * level. a cool stamp like we have in the stats panel"), in the World coverage stamp's look
 * (`WavyPostmark`): "My Planet View" over its top and "Travel class" under it, and in the middle
 * a star for each step up (Economy one, Business two, First Class three), the class in large
 * capitals over "CLASS", and a plane. `planId`: the map's plan (`map.plan.id`). One picture,
 * named by its class.
 */
function PlanStamp({ planId }) {
  const { id, name, word, stars } = planStampWords(planId);
  // A long word a little smaller, so it stays inside the inner ring
  const wordSize = word.length > 7 ? 16 : 18;
  return (
    <div role='img' aria-label={`Travel class: ${name}`} className='mx-auto w-full max-w-[20rem]' data-plan-stamp={id}>
      <WavyPostmark top='MY PLANET VIEW' bottom='TRAVEL CLASS'>
        {/* A star for each step up, in a row over the class */}
        <g fill='currentColor' data-plan-stars={stars}>
          {Array.from({ length: stars }, (_, i) => (
            <polygon key={i} points={STAR} transform={`translate(${MIDDLE + (i - (stars - 1) / 2) * STAR_GAP} 64)`} />
          ))}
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
      </WavyPostmark>
    </div>
  );
}

export default PlanStamp;
