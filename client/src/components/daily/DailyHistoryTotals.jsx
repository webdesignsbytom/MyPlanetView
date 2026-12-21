import React, { useId } from 'react';
// Utils
import { star } from '@/utils/layout/roundStamp';

// The figures, "Unfinished" only when a game was left
const TOTALS = [
  { key: 'games', label: 'Games' },
  { key: 'won', label: 'Won' },
  { key: 'lost', label: 'Lost' },
  { key: 'unfinished', label: 'Unfinished', onlyIfAny: true },
];

// The stamp is drawn 340 across and 132 down: a thick frame and a thin one, a band at the top,
// and the figures in columns across the room under it, a dashed line between them
const WIDTH = 340;
const HEIGHT = 132;
const MIDDLE = WIDTH / 2;
const COLUMNS_FROM = 18;
const COLUMNS_TO = WIDTH - 18;
// The band and the lines either side of it, out to a star by each end
const BAND = { x: 95, y: 17, width: WIDTH - 190, height: 26 };
const BAND_LINE_Y = BAND.y + BAND.height / 2;
// A label's size and spacing: a little tighter when four share the room
const LABEL = { 3: { size: 10.5, spacing: 2 }, 4: { size: 9.5, spacing: 0.8 } };
// Roughly how wide a label in bold capitals is drawn, to squeeze one that wouldn't fit its column
const labelWidth = (text, { size, spacing }) => text.length * (size * 0.74 + spacing);
// A figure's size by its digits, so a long one stays inside its column
const figureSize = (value) => [38, 38, 38, 32, 26][Math.min(String(value).length, 4)];

/**
 * The game history's totals (20 Dec 2026, the user's wish: "what my total score is"; since 21 Dec
 * 2026, the user's wish: "a cool looking rectangular stamp of results", in place of a boarding
 * pass's fields): the games kept here, won, lost and (when any) left unfinished, as a rubber stamp
 * in one ink, the bar's `SiteStamp` frames: "YOUR RESULTS" knocked out of a band with a line and
 * a star either side, then each figure large under its name in a column of its own, a dashed line
 * between them; a little tilted, as a stamp pressed by hand. Gold on the navy card, dark gold on
 * dark mode's cream one. The picture is hidden from screen readers; the totals are read as a list
 * (`aria-label` "Your totals"). `totals` is historyTotals()'s.
 */
function DailyHistoryTotals({ totals }) {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const shown = TOTALS.filter((total) => !total.onlyIfAny || totals[total.key] > 0);
  const columnWidth = (COLUMNS_TO - COLUMNS_FROM) / shown.length;
  const label = LABEL[shown.length];
  return (
    <div className='mx-auto w-full max-w-[26rem]' data-daily-history-totals=''>
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        aria-hidden='true'
        focusable='false'
        className='block h-auto w-full -rotate-[1.5deg] overflow-visible text-atlas-gold'
        data-totals-stamp={shown.length}
      >
        <defs>
          {/* The band's words cut out of it, so the card shows through them */}
          <mask id={`${id}-band`}>
            <rect width={WIDTH} height={HEIGHT} fill='white' />
            <text x={MIDDLE} y={BAND.y + 18.2} fontSize='13.5' textAnchor='middle' textLength='122' lengthAdjust='spacing' fill='black' className='font-atlas font-bold'>
              YOUR RESULTS
            </text>
          </mask>
        </defs>
        <g className='opacity-95' fill='currentColor'>
          <g fill='none' stroke='currentColor'>
            <rect x='2.5' y='2.5' width={WIDTH - 5} height={HEIGHT - 5} rx='9' strokeWidth='3.5' />
            <rect x='9.5' y='9.5' width={WIDTH - 19} height={HEIGHT - 19} rx='4' strokeWidth='1.25' />
            <path d={`M24 ${BAND_LINE_Y}H70M${WIDTH - 70} ${BAND_LINE_Y}H${WIDTH - 24}`} strokeWidth='1.25' />
          </g>
          <path d={star(82, BAND_LINE_Y, 6.5)} />
          <path d={star(WIDTH - 82, BAND_LINE_Y, 6.5)} />
          <rect {...BAND} rx='2' mask={`url(#${id}-band)`} />
          {/* A dashed line between each two columns */}
          <g stroke='currentColor' strokeWidth='1' strokeDasharray='3 3' opacity='0.8' data-totals-dashes=''>
            {shown.slice(1).map((total, i) => {
              const x = COLUMNS_FROM + (i + 1) * columnWidth;
              return <path key={total.key} d={`M${x} 54V112`} />;
            })}
          </g>
          {shown.map((total, i) => {
            const x = COLUMNS_FROM + (i + 0.5) * columnWidth;
            const wide = labelWidth(total.label, label) > columnWidth - 8;
            return (
              <g key={total.key} className='font-atlas font-bold' textAnchor='middle' data-totals-column={total.key}>
                <text
                  x={x}
                  y='66'
                  fontSize={label.size}
                  letterSpacing={label.spacing}
                  textLength={wide ? columnWidth - 8 : undefined}
                  lengthAdjust={wide ? 'spacingAndGlyphs' : undefined}
                >
                  {total.label.toUpperCase()}
                </text>
                <text x={x} y='106' fontSize={figureSize(totals[total.key])} className='[font-variant-numeric:lining-nums_tabular-nums]' data-totals-figure={total.key}>
                  {totals[total.key]}
                </text>
              </g>
            );
          })}
        </g>
      </svg>
      <dl aria-label='Your totals' className='sr-only'>
        {shown.map((total) => (
          <div key={total.key} data-daily-history-total={total.key}>
            <dt>{total.label}</dt>
            <dd>{totals[total.key]}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

export default DailyHistoryTotals;
