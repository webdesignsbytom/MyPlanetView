import React, { useId } from 'react';
// Utils
import { scoreStampFoot, scoreWords } from '@/utils/daily/dailyWords';
import { star } from '@/utils/layout/roundStamp';

// The stamp is drawn 280 across and 136 down
const WIDTH = 280;
const HEIGHT = 136;
const MIDDLE = WIDTH / 2;

// A laurel branch on the score's left: a stem bowing out and up from under the score (a quadratic
// curve from the first point to the last, pulled towards the middle one), its leaves along it in
// pairs, one either side, and one at its tip. The right branch is the same turned over.
const STEM = [
  [91, 102],
  [24, 86],
  [76, 54],
];
const curveAt = (t) => {
  const u = 1 - t;
  const [p0, p1, p2] = STEM;
  return [0, 1].map((axis) => u * u * p0[axis] + 2 * u * t * p1[axis] + t * t * p2[axis]);
};
const angleAt = (t) => {
  const [p0, p1, p2] = STEM;
  const [dx, dy] = [0, 1].map((axis) => 2 * (1 - t) * (p1[axis] - p0[axis]) + 2 * t * (p2[axis] - p1[axis]));
  return (Math.atan2(dy, dx) * 180) / Math.PI;
};
// A pointed leaf 12 long, from (0, 0) along x
const LEAF = 'M0 0Q6-5.6 12 0Q6 5.6 0 0Z';
const LEAF_SPLAY = 42;
const LEAVES = [0.14, 0.31, 0.48, 0.65, 0.82]
  .flatMap((t) => [-LEAF_SPLAY, LEAF_SPLAY].map((turn) => ({ t, turn })))
  .concat({ t: 1, turn: 0 })
  .map(({ t, turn }) => {
    const [x, y] = curveAt(t);
    return `translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(angleAt(t) + turn).toFixed(1)})`;
  });
const STEM_PATH = `M${STEM[0].join(' ')}Q${STEM[1].join(' ')} ${STEM[2].join(' ')}`;

function LaurelBranch({ flip = false }) {
  return (
    <g transform={flip ? `translate(${WIDTH} 0) scale(-1 1)` : undefined} data-score-laurel={flip ? 'right' : 'left'}>
      <path d={STEM_PATH} fill='none' stroke='currentColor' strokeWidth='1.6' strokeLinecap='round' />
      {LEAVES.map((transform) => (
        <path key={transform} d={LEAF} transform={transform} />
      ))}
    </g>
  );
}

// The ink: the trophy's gold when found, the panels' problem colour when not (each flips with dark
// mode's cream card)
const INKS = { won: 'text-atlas-gold', lost: 'text-atlas-alert' };

/**
 * The day's score under the guesses once it's over, as a rubber stamp (21 Dec 2026, the user's
 * wish: "update this score area to a cool stamp as well", after the record's postmark; it was a
 * pill with a gold edge): a thick frame and a thin one, as the site's name in the bar, "TODAY’S
 * SCORE" knocked out of a band of ink with a star at either end, the score large in the middle,
 * between laurel branches when found and dashed lines when not, and how it went under it ("FOUND
 * IN 3 GUESSES", "TRY AGAIN TOMORROW"); a little tilted, as a stamp pressed by hand. In one ink,
 * gold when found. The drawing is hidden from screen readers, which read "Your score: 3/6".
 */
function DailyScore({ guesses, won }) {
  const id = useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const result = won ? 'won' : 'lost';
  const score = scoreWords(guesses, won);
  return (
    <p className='w-full max-w-[18rem] justify-self-center' data-daily-score={result}>
      <svg
        viewBox={`0 0 ${WIDTH} ${HEIGHT}`}
        aria-hidden='true'
        focusable='false'
        className={`block h-auto w-full -rotate-3 overflow-visible ${INKS[result]}`}
        data-score-stamp=''
      >
        <defs>
          {/* The band's words cut out of it, so the card shows through them */}
          <mask id={`${id}-band`}>
            <rect width={WIDTH} height={HEIGHT} fill='white' />
            <text x={MIDDLE} y='35' fontSize='14' textAnchor='middle' textLength='138' lengthAdjust='spacing' fill='black' className='font-atlas font-bold'>
              TODAY’S SCORE
            </text>
          </mask>
        </defs>
        <g className='opacity-95' fill='currentColor'>
          <g fill='none' stroke='currentColor'>
            <rect x='2.5' y='2.5' width={WIDTH - 5} height={HEIGHT - 5} rx='9' strokeWidth='3.5' />
            <rect x='9.5' y='9.5' width={WIDTH - 19} height={HEIGHT - 19} rx='4' strokeWidth='1.25' />
          </g>
          <path d={star(38, 30, 7)} />
          <path d={star(WIDTH - 38, 30, 7)} />
          <rect x='56' y='18' width={WIDTH - 112} height='24' rx='2' mask={`url(#${id}-band)`} />
          {won ? (
            <>
              <LaurelBranch />
              <LaurelBranch flip />
            </>
          ) : (
            <g stroke='currentColor' strokeWidth='1.5' strokeDasharray='4 3.5' data-score-dashes=''>
              <path d='M30 76H86' />
              <path d={`M${WIDTH - 86} 76H${WIDTH - 30}`} />
            </g>
          )}
          <text
            x={MIDDLE}
            y='93'
            fontSize='50'
            textAnchor='middle'
            className='font-atlas font-bold [font-variant-numeric:lining-nums_tabular-nums]'
            data-score-figure=''
          >
            {score}
          </text>
          <text x={MIDDLE} y='119' fontSize='11' textAnchor='middle' letterSpacing='1.6' className='font-atlas font-bold' data-score-foot=''>
            {scoreStampFoot(guesses, won)}
          </text>
        </g>
      </svg>
      <span className='sr-only'>Your score: {score}</span>
    </p>
  );
}

export default DailyScore;
