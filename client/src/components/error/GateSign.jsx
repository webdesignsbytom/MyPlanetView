import React from 'react';
// Components
import LoadingVehicle from '@/components/map/LoadingVehicle';

// The gate number's lit lettering: the bright gold, glowing as a sign lit from behind (CabinSign's)
const LIT = 'text-atlas-gold-bright [filter:drop-shadow(0_0_5px_var(--atlas-gold))]';

// An arrow on the sign, pointing left or right (drawn, as the site's font has no arrows)
function Arrow({ left = false }) {
  return (
    <svg viewBox='0 0 24 16' className={`h-3 w-5 ${left ? '-scale-x-100' : ''}`} aria-hidden='true' focusable='false'>
      <path d='M1 8 H21 M15 2 L22 8 L15 14' fill='none' stroke='currentColor' strokeWidth='2.5' strokeLinecap='round' strokeLinejoin='round' />
    </svg>
  );
}

/**
 * The 404 page's picture (Error404; 19 Dec 2026, the user's wish: the 404 page in the look of
 * the map's "can't be opened" screens, components/map/cantOpen/): an airport's overhead gate
 * sign, "Departures" over gate 404 lit up (flickering on as the cabin sign does) and stamped
 * "No such gate" beside it (under it on phones), the real gates pointed to either side under a
 * dashed line. Navy in both modes, as an airport's signs are (data-keep-navy: on dark mode's
 * cream card too). Decoration: the page's words say it.
 */
export default function GateSign() {
  return (
    <div aria-hidden='true' data-keep-navy='' data-gate-sign='' className='grid w-full max-w-sm gap-4 rounded-lg border border-atlas-gold-muted bg-atlas-deep px-4 pb-3 pt-4'>
      <p className='grid grid-cols-[auto_1fr] items-center gap-2 text-left text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
        <LoadingVehicle kind='plane' className='h-3 w-7 text-atlas-gold' />
        Departures
      </p>
      <div className='grid items-center justify-center justify-items-center gap-x-6 gap-y-4 pb-2 sm:grid-cols-[auto_auto] sm:pb-0'>
        <span data-gate-number='' className='grid h-20 w-28 content-center justify-items-center gap-1 rounded-md border border-atlas-gold-muted bg-atlas-raised shadow-[inset_0_0_14px_var(--atlas-shadow)]'>
          <span className='text-2xs uppercase tracking-xl text-atlas-gold'>Gate</span>
          <span className={`pl-[0.1em] text-4xl font-bold leading-none tracking-[0.1em] motion-safe:animate-sign-on ${LIT}`}>404</span>
        </span>
        <span
          data-gate-stamp=''
          className='-rotate-12 rounded-lg border-[5px] border-double border-atlas-alert px-2 py-0.5 text-lg font-bold uppercase tracking-widest text-atlas-alert opacity-90 motion-safe:animate-stamp-slam'
        >
          No such gate
        </span>
      </div>
      <div className='grid grid-cols-2 border-t border-dashed border-atlas-gold-muted pt-3 text-sm font-bold uppercase tracking-widest text-atlas-muted'>
        <span className='grid grid-cols-[auto_auto] items-center gap-2 justify-self-start'>
          <Arrow left />
          A1–A40
        </span>
        <span className='grid grid-cols-[auto_auto] items-center gap-2 justify-self-end'>
          B1–B20
          <Arrow />
        </span>
      </div>
    </div>
  );
}
