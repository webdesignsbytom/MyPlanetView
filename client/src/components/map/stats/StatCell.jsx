import React from 'react';

// A thin gold line on its left, short of the row's top and foot, between it and the figure before
const DIVIDER = "before:absolute before:inset-y-1 before:left-0 before:w-px before:bg-atlas-gold/45 before:content-['']";

/**
 * One figure in the travel statistics' rows (18 Dec 2026, the user's design): its icon in gold
 * over its name, then its value ("3", "1 of 7", "26 days"), then a small `note` ("(completed
 * trips)", a trip's title). It takes four rows of its row's grid (StatsRow), so across a row the
 * icons, names, values and notes line up, whichever name runs to two lines. `outOf` adds the
 * most there can be ("of 7"), `unit` a word after the value ("miles"); `divider` draws the line
 * between it and the figure before it.
 */
function StatCell({ icon: Icon = null, label, value, outOf, unit, note, divider = false }) {
  return (
    <div
      className={`relative row-span-4 grid grid-rows-subgrid justify-items-center px-1.5 text-center ${divider ? DIVIDER : ''}`}
      data-stat-tile=''
    >
      {/* The icon over the name; the name at the foot of its row, beside its value */}
      <dt className='row-span-2 grid grid-rows-subgrid justify-items-center text-[length:clamp(0.8125rem,3.9vw,0.875rem)] font-semibold leading-tight text-colour4 nophone:text-base'>
        {Icon ? <Icon aria-hidden='true' className='size-7 text-atlas-gold' /> : <span />}
        <span className='self-end'>{label}</span>
      </dt>
      {/* On a narrow phone a long one breaks before its "of", never inside "of 1,366" */}
      <dd className='text-[length:clamp(1rem,4.7vw,1.125rem)] font-semibold leading-tight text-colour6 nophone:text-xl'>
        {value ?? 0}
        {outOf ? (
          <>
            {' '}
            <span className='whitespace-nowrap'>of {outOf}</span>
          </>
        ) : null}
        {unit ? ` ${unit}` : ''}
      </dd>
      {note ? <dd className='text-xs leading-snug text-colour4/80 nophone:text-sm'>{note}</dd> : null}
    </div>
  );
}

export default StatCell;
