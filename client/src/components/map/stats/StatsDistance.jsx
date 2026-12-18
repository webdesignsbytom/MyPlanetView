import React from 'react';
// Icons
import { FaRoute } from 'react-icons/fa';

/**
 * The travel statistics' last figure (18 Dec 2026, the user's design): the distance travelled,
 * in the middle under the rows, its icon on its left and its value under its name, with a small
 * `note` beside the value ("(home and back)").
 */
function StatsDistance({ value, unit, note }) {
  return (
    <dl className='grid justify-center py-3' data-stats-distance=''>
      <div className='relative grid gap-0.5 pl-10' data-stat-tile=''>
        <dt className='text-[length:clamp(0.8125rem,3.9vw,0.875rem)] font-semibold leading-tight text-colour4 nophone:text-base'>
          <FaRoute aria-hidden='true' className='absolute left-0 top-1/2 size-7 -translate-y-1/2 text-atlas-gold' />
          Distance travelled
        </dt>
        <dd className='text-[length:clamp(1rem,4.7vw,1.125rem)] font-semibold leading-tight text-colour6 nophone:text-xl'>
          {value} {unit}
          {note ? <span className='text-xs font-normal text-colour4/80 nophone:text-sm'> {note}</span> : null}
        </dd>
      </div>
    </dl>
  );
}

export default StatsDistance;
