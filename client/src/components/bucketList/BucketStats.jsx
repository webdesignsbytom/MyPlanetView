import React from 'react';
import { Link } from 'react-router-dom';
// Utils
import { heroStats } from '@/utils/bucketList/bucketHero';

const BUTTON =
  'grid grid-flow-col items-center justify-center gap-3 rounded-[0.7rem] px-6 py-3 text-lg leading-tight transition lg:py-3.5 lg:text-xl active:scale-[0.98] motion-reduce:transition-none';
// An outline button: a clear gold edge on the card, cream words, its icon gold
const OUTLINE = `${BUTTON} border-[1.5px] border-atlas-gold text-atlas-cream hover:bg-atlas-gold/10 hover:text-atlas-gold-bright`;
const GOLD = `${BUTTON} bg-linear-to-b from-atlas-gold-bright to-atlas-gold font-bold text-atlas-deep shadow-[0_6px_16px_var(--atlas-shadow)] hover:brightness-110`;
const ICON = 'h-8 w-auto shrink-0 text-atlas-gold lg:h-9';

/**
 * The bucket list page's card under its hero (16 Dec 2026, the user's design): the list's three
 * numbers (on it, done, still to do), each after its gold line icon, then a thin rule and the
 * page's buttons, filling a row from `lg` (the gold one a little wider). Three quarters of the
 * page's width from `lg`, centred (the user's wish): "Add an experience" (the map's editors:
 * `onAdd`), "View on map" (the map with the bucket list's panel open), "My photos" (the map with
 * its photo album open) and "Manage list" (`onShowList`, to the list below).
 */
function BucketStats({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const stats = heroStats(progress || {}, { yours });
  return (
    <div
      data-bucket-stats=''
      data-bucket-progress={progress?.done ?? 0}
      className='grid w-full gap-5 justify-self-center rounded-[1.25rem] border-[1.5px] border-atlas-gold bg-linear-to-br from-atlas-raised to-atlas-deep px-6 py-5 shadow-[0_12px_32px_var(--atlas-shadow)] sm:px-8 lg:w-3/4'
    >
      <ul aria-label='The list in numbers' className='grid gap-4 sm:grid-cols-3 sm:gap-0'>
        {stats.map((stat, index) => {
          const Icon = STAT_ICONS[stat.id];
          return (
            <li
              key={stat.id}
              data-bucket-stat={stat.id}
              className={`grid grid-cols-[auto_auto_auto] items-center justify-start gap-5 sm:justify-center sm:px-3 ${
                index ? 'sm:border-l sm:border-atlas-gold/70' : ''
              }`}
            >
              <Icon className='h-12 w-auto text-atlas-gold lg:h-14' />
              <strong className='text-5xl font-semibold leading-none tabular-nums lining-nums text-atlas-gold'>{stat.count}</strong>{' '}
              <span className='text-lg leading-snug'>
                <span className='block'>{stat.lines[0]}</span> <span className='block'>{stat.lines[1]}</span>
              </span>
            </li>
          );
        })}
      </ul>
      <span aria-hidden='true' className='h-px bg-atlas-gold/50' />
      <div className={`grid gap-3 sm:grid-cols-2 lg:gap-4 ${onAdd ? 'lg:grid-cols-[1.3fr_1fr_1fr_1fr]' : 'lg:grid-cols-3'}`} data-bucket-actions=''>
        {onAdd ? (
          <button type='button' className={GOLD} onClick={onAdd} data-bucket-add=''>
            <PlusIcon className='size-5 shrink-0' />
            Add an experience
          </button>
        ) : null}
        {/* The map opens with that panel (MapExperience reads `openPanel`) */}
        <Link to={mapHref} state={{ openPanel: 'bucket' }} className={OUTLINE} data-bucket-map-link=''>
          <MapIcon className={ICON} />
          View on map
        </Link>
        <Link to={mapHref} state={{ openPanel: 'photos' }} className={OUTLINE} data-bucket-photos-link=''>
          <PhotoIcon className={ICON} />
          {ownMap ? 'My photos' : 'Photos'}
        </Link>
        <button type='button' className={OUTLINE} onClick={onShowList} data-bucket-show-list=''>
          <ChecklistIcon className={ICON} />
          {yours ? 'Manage list' : 'See the list'}
        </button>
      </div>
    </div>
  );
}

// The card's icons, drawn in thin gold lines as the design's. Decorative.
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
function MountainFlagIcon({ className }) {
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
function CheckCircleIcon({ className }) {
  return (
    <svg viewBox='0 0 32 32' className={className} {...LINE}>
      <circle cx='16' cy='16' r='14' />
      <path d='M9.5 16.5 L14 21 L22.5 11.5' />
    </svg>
  );
}

// Binoculars: two round lenses under their barrels
function BinocularsIcon({ className }) {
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
function MapIcon({ className }) {
  return (
    <svg viewBox='0 0 32 28' className={className} {...LINE}>
      <path d='M2 5 L11 2 L21 5 L30 2 V23 L21 26 L11 23 L2 26 Z' />
      <path d='M11 2 V23' />
      <path d='M21 5 V26' />
    </svg>
  );
}

// A photo: a frame with a sun and hills
function PhotoIcon({ className }) {
  return (
    <svg viewBox='0 0 34 28' className={className} {...LINE}>
      <rect x='2' y='2' width='30' height='24' rx='1.5' />
      <circle cx='11' cy='9.5' r='2.5' />
      <path d='M2 22 L11 15 L16 19 L23 12 L32 20' />
    </svg>
  );
}

// A checklist: three ticks, each with its line
function ChecklistIcon({ className }) {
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
function PlusIcon({ className }) {
  return (
    <svg viewBox='0 0 20 20' className={className} {...LINE} strokeWidth={2.2}>
      <path d='M10 2 V18 M2 10 H18' />
    </svg>
  );
}

const STAT_ICONS = { items: MountainFlagIcon, done: CheckCircleIcon, left: BinocularsIcon };

export default BucketStats;
