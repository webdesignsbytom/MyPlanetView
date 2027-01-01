import React from 'react';
import { Link } from 'react-router-dom';
// Utils
import { heroStats } from '@/utils/bucketList/bucketHero';
// Components
import { ChecklistIcon, MapIcon, PhotoIcon, PlusIcon } from './bucketIcons';
import { STAT_ICONS } from './cardOptions/cardData';

const BUTTON =
  'grid grid-flow-col items-center justify-center gap-3 rounded-[0.7rem] px-6 py-3 text-lg leading-tight transition lg:py-3.5 lg:text-xl active:scale-[0.98] motion-reduce:transition-none';
const GOLD = `${BUTTON} bg-linear-to-b from-atlas-gold-bright to-atlas-gold font-bold text-atlas-deep shadow-[0_6px_16px_var(--atlas-shadow)] hover:brightness-110`;

// Each look's card (the page's `look`): 'paper' a navy card on the cream page, cream words and
// gold; 'navy' (the colours flipped, 16 Dec 2026, the user's wish) a cream card on the navy page:
// its numbers, icons and words navy, and the buttons but "Add an experience" filled navy with
// yellow words and icons (the user's wish). `stat` the numbers' and their icons' colour, `icon`
// the buttons' icons'.
const STATS_LOOKS = {
  paper: {
    card: 'bg-linear-to-br from-atlas-raised to-atlas-deep',
    stat: 'text-atlas-gold',
    icon: 'text-atlas-gold',
    divider: 'sm:border-atlas-gold/70',
    rule: 'bg-atlas-gold/50',
    // An outline button: a clear gold edge on the card, cream words, its icon gold
    outline: `${BUTTON} border-[1.5px] border-atlas-gold text-atlas-cream hover:bg-atlas-gold/10 hover:text-atlas-gold-bright`,
  },
  navy: {
    card: 'bg-linear-to-br from-atlas-paper to-(--bucket-paper-shade) text-atlas-deep',
    stat: 'text-atlas-deep',
    icon: 'text-atlas-gold',
    divider: 'sm:border-atlas-gold-muted/70',
    rule: 'bg-atlas-gold-muted/60',
    outline: `${BUTTON} border-[1.5px] border-atlas-gold-muted bg-linear-to-b from-atlas-raised to-atlas-deep text-atlas-gold shadow-[0_6px_16px_var(--atlas-shadow)] hover:border-atlas-gold hover:text-atlas-gold-bright`,
  },
};

/**
 * The bucket list page's card under its hero (16 Dec 2026, the user's design): the list's three
 * numbers (on it, done, still to do), each after its gold line icon, then a thin rule and the
 * page's buttons, filling a row from `lg` (the gold one a little wider). Three quarters of the
 * page's width from `lg`, centred (the user's wish): "Add an experience" (the map's editors:
 * `onAdd`), "View on map" (the map with the bucket list's panel open), "My photos" (the map with
 * its photo album open) and "Manage list" (`onShowList`, to the list below).
 */
function BucketStats({ progress, yours, ownMap, mapHref, onAdd = null, onShowList, look = 'paper' }) {
  const stats = heroStats(progress || {}, { yours });
  const { card, stat: statColour, icon, divider, rule, outline: OUTLINE } = STATS_LOOKS[look] || STATS_LOOKS.paper;
  const ICON = `h-8 w-auto shrink-0 lg:h-9 ${icon}`;
  return (
    <div
      data-bucket-stats=''
      data-bucket-progress={progress?.done ?? 0}
      className={`grid w-full gap-5 justify-self-center rounded-[1.25rem] border-[1.5px] border-atlas-gold px-6 py-5 shadow-[0_12px_32px_var(--atlas-shadow)] sm:px-8 lg:w-[calc(100%-4rem)] xl:w-3/4 ${card}`}
    >
      <ul aria-label='The list in numbers' className='grid gap-4 sm:grid-cols-3 sm:gap-0'>
        {stats.map((stat, index) => {
          const Icon = STAT_ICONS[stat.id];
          return (
            <li
              key={stat.id}
              data-bucket-stat={stat.id}
              className={`grid grid-cols-[auto_auto_auto] items-center justify-start gap-5 sm:justify-center sm:px-3 ${index ? `sm:border-l ${divider}` : ''}`}
            >
              <Icon className={`h-12 w-auto lg:h-14 ${statColour}`} />
              <strong className={`text-5xl font-semibold leading-none tabular-nums lining-nums ${statColour}`}>{stat.count}</strong>{' '}
              <span className='text-lg leading-snug'>
                <span className='block'>{stat.lines[0]}</span> <span className='block'>{stat.lines[1]}</span>
              </span>
            </li>
          );
        })}
      </ul>
      <span aria-hidden='true' className={`h-px ${rule}`} />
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

export default BucketStats;
