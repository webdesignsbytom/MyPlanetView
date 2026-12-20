import React from 'react';
// Components
import DailyGuessSquare from './DailyGuessSquare';
// Utils
import { squareKindKey } from '@/utils/daily/dailyWords';

/**
 * What the game history's squares mean (20 Dec 2026, the user's wish: "what these squares
 * mean"), over the games: a square per guess in order, each colour's distance in the viewer's
 * `unit`, and the arrow. In a dashed box, as a boarding pass's fields.
 */
function DailySquareKey({ unit = 'km' }) {
  return (
    <section aria-labelledby='daily-history-key-title' className='grid gap-2.5 rounded-lg border border-dashed border-atlas-gold-muted px-4 py-3' data-daily-history-key=''>
      <h3 id='daily-history-key-title' className='text-xs font-bold uppercase tracking-xl text-atlas-gold'>
        What the squares mean
      </h3>
      <p className='text-sm leading-relaxed'>Each square is one guess, in the order you made them. Its colour says how close it was:</p>
      <ul className='grid grid-cols-2 gap-x-4 gap-y-2 text-sm sm:grid-cols-4'>
        {squareKindKey(unit).map(({ kind, words }) => (
          <li key={kind} className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2' data-daily-key-kind={kind}>
            <DailyGuessSquare kind={kind} small />
            <span>{words}</span>
          </li>
        ))}
      </ul>
      <p className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2 text-sm' data-daily-key-arrow=''>
        <DailyGuessSquare kind='near' direction='NE' small />
        <span>The arrow points the way from the country you guessed to the landmark.</span>
      </p>
    </section>
  );
}

export default DailySquareKey;
