import React from 'react';
import { Link } from 'react-router-dom';
// Icons
import { FaPlane } from 'react-icons/fa';
import { FiArrowRight } from 'react-icons/fi';
// Components
import { ChecklistIcon, MapIcon, PhotoIcon, PlusIcon } from './bucketIcons';
// Utils
import { heroStats } from '@/utils/bucketList/bucketHero';

// Each stamp pressed at its own slight angle, as by hand
const TILTS = ['-rotate-6', 'rotate-3', '-rotate-2'];
const GOLD =
  'grid grid-flow-col items-center justify-center gap-3 whitespace-nowrap rounded-[0.7rem] bg-linear-to-b from-atlas-gold-bright to-atlas-gold px-6 py-3.5 text-lg font-bold leading-tight text-atlas-deep shadow-[0_6px_16px_var(--atlas-shadow)] transition hover:brightness-110 active:scale-[0.98] motion-reduce:transition-none';
// A way on from the card: a slim row, its icon, its words and an arrow that nudges on a hover
const WAY =
  'group grid w-full grid-cols-[2.25rem_minmax(0,1fr)_auto] items-center gap-3 py-3 text-left text-lg leading-tight text-atlas-cream transition-colors hover:text-atlas-gold-bright';
const WAY_ICON = 'h-6 w-auto justify-self-center text-atlas-gold';
const WAY_ARROW = 'size-5 text-atlas-gold transition-transform group-hover:translate-x-1 motion-reduce:transition-none';

/**
 * The bucket list page's card under its hero, redesigned (16 Dec 2026, the user's wish: "not
 * happy with this section", on /bucket-list; its navy copy keeps BucketStats, to compare): the
 * list's three numbers as gold rubber stamps, each tilted, its words under it; a flight path
 * from Someday to Done with a plane as far along it as the list is ticked off (a progressbar);
 * and beside them from `lg` (under them before) "Add an experience" (the map's editors: `onAdd`)
 * and the ways on as slim rows: "View on map" (the map with the bucket list's panel open), "My
 * photos" (with its photo album open) and "Manage list" (`onShowList`). The same props and
 * data-* as BucketStats.
 */
function BucketJourney({ progress, yours, ownMap, mapHref, onAdd = null, onShowList }) {
  const stats = heroStats(progress || {}, { yours });
  const items = progress?.items ?? 0;
  const done = Math.min(progress?.done ?? 0, items);
  return (
    <div
      data-bucket-stats=''
      data-bucket-journey=''
      data-bucket-progress={progress?.done ?? 0}
      className='atlas-card grid w-full gap-8 justify-self-center px-6 py-7 text-atlas-cream sm:px-10 lg:w-3/4 lg:grid-cols-[minmax(0,1fr)_19rem] lg:gap-0'
    >
      <div className='grid content-center gap-7 lg:pr-10'>
        <ul aria-label='The list in numbers' className='grid grid-cols-3 gap-3 sm:gap-6'>
          {stats.map((stat, index) => (
            <li key={stat.id} data-bucket-stat={stat.id} className='grid content-start justify-items-center gap-3 text-center'>
              <span className={`relative grid size-20 place-items-center sm:size-28 ${TILTS[index]}`}>
                <StampRings className='absolute inset-0 size-full text-atlas-gold' />
                <strong className='relative text-3xl font-bold leading-none tabular-nums lining-nums text-atlas-gold sm:text-5xl'>{stat.count}</strong>
              </span>{' '}
              <span className='text-sm leading-snug sm:text-base'>
                <span className='block'>{stat.lines[0]}</span> <span className='block'>{stat.lines[1]}</span>
              </span>
            </li>
          ))}
        </ul>
        <FlightPath done={done} items={items} />
      </div>

      <div className='grid content-center gap-4 lg:border-l lg:border-atlas-gold/30 lg:pl-8' data-bucket-actions=''>
        {onAdd ? (
          <button type='button' className={GOLD} onClick={onAdd} data-bucket-add=''>
            <PlusIcon className='size-5 shrink-0' />
            Add an experience
          </button>
        ) : null}
        <ul className='grid'>
          {/* The map opens with that panel (MapExperience reads `openPanel`) */}
          <li className='border-b border-atlas-gold/25'>
            <Link to={mapHref} state={{ openPanel: 'bucket' }} className={WAY} data-bucket-map-link=''>
              <MapIcon className={WAY_ICON} />
              View on map
              <FiArrowRight aria-hidden='true' className={WAY_ARROW} />
            </Link>
          </li>
          <li className='border-b border-atlas-gold/25'>
            <Link to={mapHref} state={{ openPanel: 'photos' }} className={WAY} data-bucket-photos-link=''>
              <PhotoIcon className={WAY_ICON} />
              {ownMap ? 'My photos' : 'Photos'}
              <FiArrowRight aria-hidden='true' className={WAY_ARROW} />
            </Link>
          </li>
          <li>
            <button type='button' className={WAY} onClick={onShowList} data-bucket-show-list=''>
              <ChecklistIcon className={WAY_ICON} />
              {yours ? 'Manage list' : 'See the list'}
              <FiArrowRight aria-hidden='true' className={WAY_ARROW} />
            </button>
          </li>
        </ul>
      </div>
    </div>
  );
}

// The route from Someday to Done, as the add form's boarding pass has it: a dashed line, gold as
// far as the list is ticked off, and the plane there with the share done over it; read out as
// "2 of 8 ticked off" (a progressbar)
function FlightPath({ done, items }) {
  const share = items ? done / items : 0;
  const percent = Math.round(share * 100);
  const end = 'pb-1.5 text-2xs uppercase tracking-xl text-atlas-gold-muted';
  return (
    <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-end gap-3' data-bucket-flight-path={percent}>
      <span aria-hidden='true' className={end}>
        Someday
      </span>
      <div
        role='progressbar'
        aria-label='Ticked off'
        aria-valuemin={0}
        aria-valuemax={items}
        aria-valuenow={done}
        aria-valuetext={`${done} of ${items} ticked off`}
        className='relative h-12'
      >
        <span aria-hidden='true' className='absolute inset-x-0 bottom-2.5 border-t-2 border-dashed border-atlas-gold-muted' />
        <span aria-hidden='true' className='absolute bottom-2.5 left-0 h-0.5 rounded-full bg-atlas-gold' style={{ width: `${percent}%` }} />
        {/* The plane kept wholly on the line at either end */}
        <span aria-hidden='true' className='absolute bottom-0 grid w-10 justify-items-center gap-1' style={{ left: `calc(${percent}% - ${share} * 2.5rem)` }}>
          <span className='rounded-full bg-atlas-gold px-1.5 text-2xs font-bold leading-4 text-atlas-deep tabular-nums'>{percent}%</span>
          <FaPlane className='size-5 text-atlas-gold-bright' />
        </span>
      </div>
      <span aria-hidden='true' className={end}>
        Done
      </span>
    </div>
  );
}

// A stamp's double ring, with a small star above and below the number. Decorative, and with no
// words of its own, so the number and its words read alone
function StampRings({ className }) {
  return (
    <svg viewBox='0 0 100 100' className={className} aria-hidden='true' focusable='false' fill='none' stroke='currentColor'>
      <circle cx='50' cy='50' r='46.5' strokeWidth='3' />
      <circle cx='50' cy='50' r='40.5' strokeWidth='1.2' />
      <polygon points={starPoints(50, 19.5, 4)} fill='currentColor' stroke='none' />
      <polygon points={starPoints(50, 80.5, 4)} fill='currentColor' stroke='none' />
    </svg>
  );
}

// A five-pointed star's ten corners round (cx, cy)
function starPoints(cx, cy, outer) {
  const inner = outer * 0.45;
  return Array.from({ length: 10 }, (_, i) => {
    const r = i % 2 ? inner : outer;
    const angle = (Math.PI / 5) * i - Math.PI / 2;
    return `${(cx + r * Math.cos(angle)).toFixed(2)},${(cy + r * Math.sin(angle)).toFixed(2)}`;
  }).join(' ');
}

export default BucketJourney;
