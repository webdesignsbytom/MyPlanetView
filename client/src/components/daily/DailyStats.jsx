import React from 'react';
import { FaFire, FaMedal, FaTrophy } from 'react-icons/fa';
import { FiGlobe } from 'react-icons/fi';

// The record's four figures, two to a row: the days on the navy, the runs on the burgundy
const STAT_ITEMS = [
  { key: 'played', label: 'Played', Icon: FiGlobe },
  { key: 'won', label: 'Won', Icon: FaTrophy },
  { key: 'streak', label: 'Streak', Icon: FaFire },
  { key: 'best', label: 'Best streak', Icon: FaMedal },
];
const NAVY_ROW = 'bg-(--atlas-panel)';
// The drawing's deep plum burgundy: the passport's burgundy leather over the box's dark navy
const BURGUNDY_ROW = 'bg-(--cover-burgundy)/75';
// The gold line between a row's two figures, short of its top and foot
const ROW_LINE = 'before:absolute before:inset-y-3 before:left-0 before:w-px before:bg-(--atlas-gold)';

/**
 * This browser's record: days played and won, the run of days won and the best (19 Dec 2026, the
 * user's drawing): one box with a gold edge, Played and Won on the navy, Streak and Best streak
 * on the burgundy, each figure its gold icon, its name in capitals and its number on the right,
 * a gold line between the two in a row. Shown while the day is played too (the same day, the
 * user's wish), counting the days finished. In the raw colours, so the same navy and burgundy in
 * light and dark mode (a navy box on dark mode's cream card). Narrower than 360px, as a figure's
 * room is then about 125px, each icon stands over its name.
 */
function DailyStats({ stats }) {
  return (
    <dl
      className='grid grid-cols-2 overflow-hidden rounded-xl border-[1.5px] border-(--atlas-gold) bg-(--atlas-deep) shadow-[0_4px_12px_var(--atlas-shadow)]'
      aria-label='Your record'
      data-daily-stats=''
    >
      {STAT_ITEMS.map((item, index) => (
        <div
          key={item.key}
          className={`relative grid grid-cols-[minmax(0,1fr)_auto] items-center gap-2 px-2.5 py-3 min-[380px]:px-3 sm:gap-3 sm:px-5 sm:py-4 ${index < 2 ? NAVY_ROW : BURGUNDY_ROW} ${
            index % 2 ? ROW_LINE : ''
          }`}
          data-daily-stat={item.key}
        >
          <dt className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-xs uppercase leading-tight tracking-wide text-(--atlas-cream) max-[359px]:grid-cols-1 max-[359px]:gap-1 min-[380px]:text-sm sm:gap-3 sm:text-base'>
            <item.Icon aria-hidden='true' className='h-5 w-5 text-(--atlas-gold) min-[380px]:h-6 min-[380px]:w-6 sm:h-7 sm:w-7' />
            <span>{item.label}</span>
          </dt>
          <dd className='text-2xl font-bold leading-none tabular-nums text-(--atlas-title) min-[380px]:text-3xl sm:text-4xl'>{stats[item.key]}</dd>
        </div>
      ))}
    </dl>
  );
}

export default DailyStats;
