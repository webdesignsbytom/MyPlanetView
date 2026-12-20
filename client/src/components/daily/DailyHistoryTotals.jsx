import React from 'react';

// The figures, "Unfinished" only when a game was left
const TOTALS = [
  { key: 'games', label: 'Games' },
  { key: 'won', label: 'Won' },
  { key: 'lost', label: 'Lost' },
  { key: 'unfinished', label: 'Unfinished', onlyIfAny: true },
];

/**
 * The game history's totals (20 Dec 2026, the user's wish: "what my total score is"): the games
 * kept here, won, lost and (when any) left unfinished, as a boarding pass's fields, each name in
 * gold capitals over its number, a dashed line between them. `totals` is historyTotals()'s.
 */
function DailyHistoryTotals({ totals }) {
  const shown = TOTALS.filter((total) => !total.onlyIfAny || totals[total.key] > 0);
  return (
    <dl
      aria-label='Your totals'
      className={`grid divide-x divide-dashed divide-atlas-gold-muted rounded-lg border border-atlas-gold-muted ${shown.length === 4 ? 'grid-cols-4' : 'grid-cols-3'}`}
      data-daily-history-totals=''
    >
      {shown.map((total) => (
        <div key={total.key} className='grid content-start justify-items-center gap-1.5 px-1 py-2.5 text-center' data-daily-history-total={total.key}>
          {/* Spaced out only where there's room: "Unfinished" fills a quarter of a phone's card */}
          <dt className='text-[0.625rem] uppercase leading-tight tracking-normal text-atlas-gold min-[400px]:text-2xs min-[440px]:tracking-wide sm:tracking-wider'>{total.label}</dt>
          <dd className='text-2xl font-bold leading-none tabular-nums text-atlas-title'>{totals[total.key]}</dd>
        </div>
      ))}
    </dl>
  );
}

export default DailyHistoryTotals;
