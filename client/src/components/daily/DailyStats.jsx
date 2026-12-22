import React from 'react';
// Components
import WavyPostmark, { POSTMARK_MIDDLE as MIDDLE } from '@/components/common/WavyPostmark';

// The record's four figures, each in its quarter of the stamp under its name on the ring:
// Played top left, Won top right, Streak bottom left, Best streak bottom right
const STAT_ITEMS = [
  { key: 'played', label: 'Played', across: -1, down: -1 },
  { key: 'won', label: 'Won', across: 1, down: -1 },
  { key: 'streak', label: 'Streak', across: -1, down: 1 },
  { key: 'best', label: 'Best streak', across: 1, down: 1 },
];
// A figure's middle, out from the stamp's middle, in the drawing's units (the inner dashed ring
// is 60 out): a little nearer the cross than the quarter's middle, where the ring is widest
const FIGURE_ACROSS = 26;
const FIGURE_DOWN = 24;
// A figure's size by its digits, so a long one stays inside its quarter
const figureSize =(value) => [34, 34, 30, 22, 17][Math.min(String(value).length, 4)];
// The cross between the four figures: from the star in the middle to just inside the dashed ring
const CROSS_FROM = 10;
const CROSS_TO = 56;
const CROSS = [
  [0, -1],
  [0, 1],
  [-1, 0],
  [1, 0],
].map(([x, y]) => `M ${MIDDLE + x * CROSS_FROM} ${MIDDLE + y * CROSS_FROM} L ${MIDDLE + x * CROSS_TO} ${MIDDLE + y * CROSS_TO}`);
// The four-pointed star of the statistics' rules, at the cross's middle
const STAR = 'M 0 -6 L 1.3 -1.3 L 6 0 L 1.3 1.3 L 0 6 L -1.3 1.3 L -6 0 L -1.3 -1.3 Z';

/**
 * This browser's record: days played and won, the run of days won and the best, as a passport
 * postmark (21 Dec 2026, the user's wish: "a stamp like at the top of the stats panel", in place
 * of the navy and burgundy box): the statistics' World coverage stamp (`WavyPostmark`) with
 * "Played" and "Won" over its top, "Streak" and "Best streak" under it, a dot at each of the
 * compass's points, and inside the inner ring a dashed cross with a star in its middle, each
 * figure large in its quarter under its name. Shown while the day is played too, counting the
 * days finished. In the card's own colours: gold on the navy card, and dark gold and navy on dark
 * mode's cream one. The picture is hidden from screen readers; the record is read as a list.
 */
function DailyStats({ stats }) {
  return (
    <div className='mx-auto w-full max-w-[25rem]' data-daily-stats=''>
      {/* The ring's words a little smaller than the statistics' stamp's, so "Best streak" keeps
          clear of the dots either end of its quarter */}
      <WavyPostmark top={['PLAYED', 'WON']} bottom={['STREAK', 'BEST STREAK']} dots='compass' wordSize={12} wordSpacing={1.5}>
        <g fill='none' stroke='currentColor' strokeWidth='1' strokeDasharray='2 2.5' opacity='0.75' data-stamp-cross=''>
          {CROSS.map((d) => (
            <path key={d} d={d} />
          ))}
        </g>
        <path d={STAR} transform={`translate(${MIDDLE} ${MIDDLE}) scale(1.15)`} fill='currentColor' />
        <g fill='currentColor' className='font-atlas text-atlas-title' fontWeight='700' textAnchor='middle' dominantBaseline='central'>
          {STAT_ITEMS.map((item) => (
            <text
              key={item.key}
              x={MIDDLE + item.across * FIGURE_ACROSS}
              y={MIDDLE + item.down * FIGURE_DOWN}
              fontSize={figureSize(stats[item.key])}
              className='[font-variant-numeric:lining-nums_tabular-nums]'
              data-stamp-figure={item.key}
            >
              {stats[item.key]}
            </text>
          ))}
        </g>
      </WavyPostmark>
      <dl className='sr-only' aria-label='Your record'>
        {STAT_ITEMS.map((item) => (
          <div key={item.key} data-daily-stat={item.key}>
            <dt>{item.label}</dt>
            <dd>{stats[item.key]}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

export default DailyStats;
