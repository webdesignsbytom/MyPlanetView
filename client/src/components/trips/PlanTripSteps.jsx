import React from 'react';
// Icons
import { FaCheck } from 'react-icons/fa';

import { PLAN_STEPS } from '@/utils/trips/planTripFacts';

/** A numbered disc, gold on the navy (`on`: burgundy, a step done; `dashed`: one still to come). */
export const Disc = ({ children, on = false, dashed = false }) => (
  <span
    aria-hidden='true'
    className={`relative z-[1] grid size-8 place-items-center rounded-full border-2 font-travel text-sm leading-none ${
      on ? 'month-best' : dashed ? 'border-dashed border-atlas-gold-muted bg-atlas-deep text-atlas-gold' : 'border-atlas-gold-muted bg-atlas-deep text-atlas-gold'
    }`}
  >
    {children}
  </span>
);

// A step's disc: the one you are on solid gold with a ring, the ones done burgundy with a tick, the
// ones ahead dashed
const StepDisc = ({ i, step }) => {
  const now = i === step;
  const done = i < step;
  return (
    <span
      aria-hidden='true'
      className={`relative z-[1] grid size-8 place-items-center rounded-full border-2 font-travel text-sm leading-none nophone:size-9 nophone:text-base transition-colors ${
        now
          ? 'border-atlas-gold-bright bg-atlas-gold text-atlas-deep shadow-[0_0_0_3px_var(--poster-paper),0_0_0_5px_var(--atlas-gold-muted)]'
          : done
            ? 'month-best'
            : 'border-dashed border-atlas-gold-muted bg-atlas-deep text-atlas-gold'
      }`}
    >
      {done ? <FaCheck className='text-xs nophone:text-sm' /> : i + 1}
    </span>
  );
};

/**
 * The planner's three steps, Where, When and Name it (23 Dec 2026, the user's design), in a band of
 * the lighter blue the FAQ cards' headers have (paper-aged) under the cover, closed by a dashed line (the user's wish): the one you are on
 * solid gold, the ones behind burgundy with a tick and a solid line to them, the ones ahead dashed.
 * One size smaller on a phone. Not buttons: Back and Next move between them. Out over the body's padding, up against the cover.
 */
function PlanTripSteps({ step }) {
  return (
    <ol className='relative -mx-5 -mt-4 grid grid-cols-3 border-b-2 border-dashed border-atlas-gold-muted/70 paper-aged px-5 pt-4 pb-2.5 nophone:pt-5 nophone:pb-3' aria-label='Steps' data-plan-trip-steps=''>
      {[0, 1].map((i) => (
        <span
          key={i}
          aria-hidden='true'
          className={`absolute top-8 border-t-2 nophone:top-[2.375rem] ${i < step ? 'border-solid border-atlas-gold' : 'border-dashed border-atlas-gold-muted'}`}
          style={{ left: `calc(1.25rem + (100% - 2.5rem) * ${i * 2 + 1} / 6)`, width: 'calc((100% - 2.5rem) / 3)' }}
        />
      ))}
      {PLAN_STEPS.map((name, i) => (
        <li key={name} className='grid justify-items-center gap-2 nophone:gap-3' aria-current={i === step ? 'step' : undefined}>
          <StepDisc i={i} step={step} />
          <span className={`text-[0.6875rem] font-bold tracking-wider uppercase nophone:text-xs nophone:tracking-widest ${i === step ? 'text-atlas-gold-bright' : i < step ? 'text-atlas-cream' : 'text-atlas-muted'}`}>{name}</span>
        </li>
      ))}
    </ol>
  );
}

export default PlanTripSteps;
