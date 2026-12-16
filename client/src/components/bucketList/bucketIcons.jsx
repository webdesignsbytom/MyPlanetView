import React from 'react';

// The bucket list page's line icons (16 Dec 2026, the user's design), drawn in thin lines in the
// colour of their words (currentColor), for the numbers card (BucketStats) and its redesign
// (BucketJourney). Decorative.
const LINE = {
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.6,
  strokeLinecap: 'round',
  strokeLinejoin: 'round',
  'aria-hidden': true,
  focusable: false,
};

// A mountain with a flag on its peak
export function MountainFlagIcon({ className }) {
  return (
    <svg viewBox='0 0 44 32' className={className} {...LINE}>
      <path d='M2 30 L13 17 L17 21 L25 9 L42 30' />
      <path d='M22.2 13.2 L25 16.5 L27.4 13.6' />
      <path d='M25 9 V1.5' />
      <path d='M25 2 H31.5 L29.6 4.4 L31.5 6.8 H25' />
    </svg>
  );
}

// A tick in a circle
export function CheckCircleIcon({ className }) {
  return (
    <svg viewBox='0 0 32 32' className={className} {...LINE}>
      <circle cx='16' cy='16' r='14' />
      <path d='M9.5 16.5 L14 21 L22.5 11.5' />
    </svg>
  );
}

// Binoculars: two round lenses under their barrels
export function BinocularsIcon({ className }) {
  return (
    <svg viewBox='0 0 44 32' className={className} {...LINE}>
      <circle cx='10.5' cy='22' r='7.5' />
      <circle cx='33.5' cy='22' r='7.5' />
      <path d='M3.5 19 L8 6 A3 3 0 0 1 11 4 H14 A3 3 0 0 1 17 7 V18' />
      <path d='M40.5 19 L36 6 A3 3 0 0 0 33 4 H30 A3 3 0 0 0 27 7 V18' />
      <path d='M17 12 H27' />
    </svg>
  );
}

// A folded map
export function MapIcon({ className }) {
  return (
    <svg viewBox='0 0 32 28' className={className} {...LINE}>
      <path d='M2 5 L11 2 L21 5 L30 2 V23 L21 26 L11 23 L2 26 Z' />
      <path d='M11 2 V23' />
      <path d='M21 5 V26' />
    </svg>
  );
}

// A photo: a frame with a sun and hills
export function PhotoIcon({ className }) {
  return (
    <svg viewBox='0 0 34 28' className={className} {...LINE}>
      <rect x='2' y='2' width='30' height='24' rx='1.5' />
      <circle cx='11' cy='9.5' r='2.5' />
      <path d='M2 22 L11 15 L16 19 L23 12 L32 20' />
    </svg>
  );
}

// A checklist: three ticks, each with its line
export function ChecklistIcon({ className }) {
  return (
    <svg viewBox='0 0 34 28' className={className} {...LINE}>
      {[4, 14, 24].map((y) => (
        <React.Fragment key={y}>
          <path d={`M2 ${y} L4.5 ${y + 2.5} L9 ${y - 2.5}`} />
          <path d={`M14 ${y} H32`} />
        </React.Fragment>
      ))}
    </svg>
  );
}

// A thin plus, on the gold button
export function PlusIcon({ className }) {
  return (
    <svg viewBox='0 0 20 20' className={className} {...LINE} strokeWidth={2.2}>
      <path d='M10 2 V18 M2 10 H18' />
    </svg>
  );
}

