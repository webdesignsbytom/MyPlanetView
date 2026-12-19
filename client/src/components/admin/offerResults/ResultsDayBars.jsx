import React from 'react';
// Utils
import { shortDay } from '@/utils/offers/offerAdmin';
import { count } from '@/utils/offers/offerResultsView';

const HEIGHT = 96;

/**
 * One measure per day (`measure`: 'views' or 'clicks') as a row of thin bars rising from a
 * faint baseline, oldest on the left, in the theme's blue: one series, so no legend; the
 * heading names it. Each day's column answers a hover with its date and number; the label
 * sums it up for screen readers, and the page has the days as a table too. Bars are placed
 * in percentages, so 7 days or 365 fill the width without stretching their rounded ends.
 */
function ResultsDayBars({ days, measure, title }) {
  const n = days.length || 1;
  const max = Math.max(1, ...days.map((d) => d[measure]));
  const total = days.reduce((sum, d) => sum + d[measure], 0);
  const busiest = days.reduce((best, d) => (d[measure] > best[measure] ? d : best), days[0]);
  const column = 100 / n;
  const bar = column * 0.7;
  const word = measure === 'views' ? 'views' : 'clicks';
  const label = days.length
    ? `${title}, ${shortDay(days[0].day)} to ${shortDay(days[days.length - 1].day)}: ${count(total)} in all${
        busiest[measure] ? `, most on ${shortDay(busiest.day)}, ${count(busiest[measure])}` : ''
      }.`
    : `${title}: none.`;

  return (
    <figure className='grid min-w-0 gap-1' data-results-chart={measure}>
      <figcaption className='text-sm font-semibold'>{title}</figcaption>
      <svg role='img' aria-label={label} width='100%' height={HEIGHT} className='block overflow-visible'>
        <line x1='0' x2='100%' y1={HEIGHT - 0.5} y2={HEIGHT - 0.5} className='stroke-poster-brown/40' strokeWidth='1' />
        {days.map((d, i) => {
          const h = d[measure] ? Math.max(3, (d[measure] / max) * (HEIGHT - 4)) : 0;
          return (
            <g key={d.day}>
              <title>{`${shortDay(d.day)}: ${count(d[measure])} ${d[measure] === 1 ? word.slice(0, -1) : word}`}</title>
              {/* The whole column answers the hover, not only the bar */}
              <rect x={`${i * column}%`} y='0' width={`${column}%`} height={HEIGHT} className='fill-transparent' />
              {h ? <rect x={`${i * column + (column - bar) / 2}%`} y={HEIGHT - h} width={`${bar}%`} height={h} rx='2' className='fill-colour7' /> : null}
            </g>
          );
        })}
      </svg>
      {days.length ? (
        <div className='grid grid-cols-[auto_minmax(0,1fr)_auto] gap-2 text-xs opacity-80' aria-hidden='true'>
          <span>{shortDay(days[0].day)}</span>
          <span className='text-center'>most {count(busiest[measure])} a day</span>
          <span>{shortDay(days[days.length - 1].day)}</span>
        </div>
      ) : null}
    </figure>
  );
}

export default ResultsDayBars;
