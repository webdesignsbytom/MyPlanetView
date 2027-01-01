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

// Maintenance: a spanner, its open jaw up and to the right
function SpannerIcon({ className }) {
  return (
    <svg viewBox='0 0 48 32' className={className} aria-hidden='true' focusable='false'>
      <g fill='none' stroke='currentColor' strokeLinecap='round'>
        <path d='M36.91 10.04 A6 6 0 1 1 32.04 3.09' strokeWidth='4' />
        <path d='M26.76 13.24 L13 27' strokeWidth='5' />
      </g>
    </svg>
  );
}

// The flight path under the sign, the plane in its middle: a bumpy one that it jolts along
// (turbulence), a calm, straight one it sways on (offline), or the calm one with the plane parked
// still on it (maintenance). Each path crosses y 24 at x 160, where the plane sits
const PATHS = {
  bumpy:
    'M0 24 Q10 12 20 24 Q30 34 40 24 Q50 8 60 24 Q70 38 80 24 Q90 16 100 24 Q110 34 120 24 Q130 6 140 24 Q150 32 160 24 Q170 10 180 24 Q190 38 200 24 Q210 14 220 24 Q230 36 240 24 Q250 12 260 24 Q270 30 280 24 Q290 10 300 24 Q310 32 320 24',
  calm: 'M0 24 H320',
};

// How the plane moves on each path
const MOTION = {
  bumpy: 'motion-safe:animate-turbulence',
  calm: 'motion-safe:animate-plane-sway',
  parked: '',
};

function FlightPath({ path }) {
  const bumpy = path === 'bumpy';
  return (
    <div data-flight-path={path} className='relative h-12 w-full'>
      <svg viewBox='0 0 320 48' preserveAspectRatio='none' className='absolute inset-0 h-full w-full text-atlas-gold-muted' aria-hidden='true' focusable='false'>
        <path d={bumpy ? PATHS.bumpy : PATHS.calm} fill='none' stroke='currentColor' strokeWidth='1.5' strokeDasharray='5 5' vectorEffect='non-scaling-stroke' />
      </svg>
      <span className='absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2'>
        <span className={`block ${MOTION[path]}`}>
          <LoadingVehicle kind='plane' className='h-6 w-14 text-atlas-gold' />
        </span>
      </span>
    </div>
  );
}

// The pictogram beside the words; or over them, centred, below the width where they fit side by
// side ("Maintenance" can't wrap: it fits beside the pictogram from a 386px screen)
const SIDE_BY_SIDE = { row: 'grid-cols-[auto_auto]', words: 'text-left' };
const STACKED_BELOW_386 = { row: 'justify-items-center min-[386px]:grid-cols-[auto_auto]', words: 'text-center min-[386px]:text-left' };

// The signs: the seat belt sign for something gone wrong, no signal for offline, the spanner
// while the site is down for maintenance
const SIGNS = {
  turbulence: { Icon: SeatBeltIcon, words: ['Fasten', 'seat belt'], path: 'bumpy', layout: SIDE_BY_SIDE },
  offline: { Icon: NoSignalIcon, words: ['No', 'signal'], path: 'calm', layout: SIDE_BY_SIDE },
  maintenance: { Icon: SpannerIcon, words: ['Maintenance', 'in progress'], path: 'parked', layout: STACKED_BELOW_386 },
};

/**
 * The app's error screen's picture (AppErrorScreen; 15 Dec 2026, the user's wish: the fun look of
 * the map's "can't be opened" screens): an aircraft cabin's overhead sign, lit (flickering on as
 * a lamp does, motion-safe only), its pictogram beside its words, over the flight path with the
 * plane on it. `kind` is 'turbulence' (the seat belt sign, the plane jolting along a bumpy path),
 * 'offline' (no signal, the plane swaying on a calm one) or 'maintenance' (the maintenance page:
 * a spanner, "Maintenance in progress", the plane parked still on the calm path). Decoration: the
 * screen's words say it. The sign stays navy in dark mode too (data-keep-navy), where its card is
 * cream: with the cream card's colours its lit words were the sign's own navy (1 Jan 2027).
 */
export default function CabinSign({ kind }) {
  const { Icon, words, path, layout } = SIGNS[kind];
  return (
    <div aria-hidden='true' data-cabin-sign={kind} data-keep-navy='' className='grid w-full max-w-sm gap-3 rounded-lg border border-atlas-gold-muted bg-atlas-deep px-4 pb-3 pt-4'>
      <div data-sign-row='' className={`grid items-center justify-center gap-4 ${layout.row}`}>
        <span className='grid h-16 w-24 place-items-center rounded-md border border-atlas-gold-muted bg-atlas-raised shadow-[inset_0_0_14px_var(--atlas-shadow)]'>
          <Icon className={`w-14 motion-safe:animate-sign-on ${LIT}`} />
        </span>
        <span className={`grid ${layout.words} text-lg font-bold uppercase leading-tight tracking-widest motion-safe:animate-sign-on ${LIT}`}>
          {words.map((word) => (
            <span key={word}>{word}</span>
          ))}
        </span>
      </div>
      <FlightPath path={path} />
    </div>
  );
}
