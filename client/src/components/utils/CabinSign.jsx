import React from 'react';
// Components
import LoadingVehicle from '@/components/map/LoadingVehicle';

// The lit lettering and pictograms: the bright gold, glowing as a sign lit from behind
const LIT = 'text-atlas-gold-bright [filter:drop-shadow(0_0_5px_var(--atlas-gold))]';

// The seat belt sign's pictogram: a belt laid out straight, its two straps meeting in the buckle
function SeatBeltIcon({ className }) {
  return (
    <svg viewBox='0 0 48 32' className={className} aria-hidden='true' focusable='false'>
      <g fill='currentColor'>
        <rect x='1' y='12.5' width='14' height='7' rx='1' />
        <rect x='33' y='12.5' width='14' height='7' rx='1' />
        <rect x='20' y='14.5' width='8' height='3' rx='1' />
      </g>
      <rect x='15' y='8' width='18' height='16' rx='3' fill='none' stroke='currentColor' strokeWidth='3' />
    </svg>
  );
}

// No signal: the wifi fan, struck through
function NoSignalIcon({ className }) {
  return (
    <svg viewBox='0 0 48 32' className={className} aria-hidden='true' focusable='false'>
      <g fill='none' stroke='currentColor' strokeWidth='3.5' strokeLinecap='round'>
        <path d='M11.27 13.27 A18 18 0 0 1 36.73 13.27' />
        <path d='M15.51 17.51 A12 12 0 0 1 32.49 17.51' />
        <path d='M19.76 21.76 A6 6 0 0 1 28.24 21.76' />
        <path d='M10 3 L38 30' />
      </g>
      <circle cx='24' cy='26' r='2.5' fill='currentColor' />
    </svg>
  );
}

// The flight path under the sign, the plane in its middle: a bumpy one that it jolts along
// (turbulence), or a calm, straight one it sways on. Each path crosses y 24 at x 160, where the
// plane sits
const PATHS = {
  bumpy:
    'M0 24 Q10 12 20 24 Q30 34 40 24 Q50 8 60 24 Q70 38 80 24 Q90 16 100 24 Q110 34 120 24 Q130 6 140 24 Q150 32 160 24 Q170 10 180 24 Q190 38 200 24 Q210 14 220 24 Q230 36 240 24 Q250 12 260 24 Q270 30 280 24 Q290 10 300 24 Q310 32 320 24',
  calm: 'M0 24 H320',
};

function FlightPath({ bumpy }) {
  return (
    <div data-flight-path={bumpy ? 'bumpy' : 'calm'} className='relative h-12 w-full'>
      <svg viewBox='0 0 320 48' preserveAspectRatio='none' className='absolute inset-0 h-full w-full text-atlas-gold-muted' aria-hidden='true' focusable='false'>
        <path d={bumpy ? PATHS.bumpy : PATHS.calm} fill='none' stroke='currentColor' strokeWidth='1.5' strokeDasharray='5 5' vectorEffect='non-scaling-stroke' />
      </svg>
      <span className='absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2'>
        <span className={`block ${bumpy ? 'motion-safe:animate-turbulence' : 'motion-safe:animate-plane-sway'}`}>
          <LoadingVehicle kind='plane' className='h-6 w-14 text-atlas-gold' />
        </span>
      </span>
    </div>
  );
}

// The signs: the seat belt sign for something gone wrong, no signal for offline
const SIGNS = {
  turbulence: { Icon: SeatBeltIcon, words: ['Fasten', 'seat belt'], bumpy: true },
  offline: { Icon: NoSignalIcon, words: ['No', 'signal'], bumpy: false },
};

/**
 * The app's error screen's picture (AppErrorScreen; 15 Dec 2026, the user's wish: the fun look of
 * the map's "can't be opened" screens): an aircraft cabin's overhead sign, lit (flickering on as
 * a lamp does, motion-safe only), its pictogram beside its words, over the flight path with the
 * plane on it. `kind` is 'turbulence' (the seat belt sign, the plane jolting along a bumpy path)
 * or 'offline' (no signal, the plane swaying on a calm one). Decoration: the screen's words say it.
 */
export default function CabinSign({ kind }) {
  const { Icon, words, bumpy } = SIGNS[kind];
  return (
    <div aria-hidden='true' data-cabin-sign={kind} className='grid w-full max-w-sm gap-3 rounded-lg border border-atlas-gold-muted bg-atlas-deep px-4 pb-3 pt-4'>
      <div className='grid grid-cols-[auto_auto] items-center justify-center gap-4'>
        <span className='grid h-16 w-24 place-items-center rounded-md border border-atlas-gold-muted bg-atlas-raised shadow-[inset_0_0_14px_var(--atlas-shadow)]'>
          <Icon className={`w-14 motion-safe:animate-sign-on ${LIT}`} />
        </span>
        <span className={`grid text-left text-lg font-bold uppercase leading-tight tracking-widest motion-safe:animate-sign-on ${LIT}`}>
          {words.map((word) => (
            <span key={word}>{word}</span>
          ))}
        </span>
      </div>
      <FlightPath bumpy={bumpy} />
    </div>
  );
}
