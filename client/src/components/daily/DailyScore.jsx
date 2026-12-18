import React from 'react';
import { FaTrophy } from 'react-icons/fa';
// Utils
import { scoreWords } from '@/utils/daily/dailyWords';

/**
 * The day's score under the guesses once it's over (19 Dec 2026, the user's drawing): a pill with
 * a gold edge, "3/6" with a trophy when won, "X/6" without one when not.
 */
function DailyScore({ guesses, won }) {
  return (
    <p
      className='grid grid-flow-col items-center gap-2 justify-self-center rounded-full border border-atlas-gold px-5 py-1.5 text-lg font-semibold tabular-nums text-atlas-title'
      data-daily-score={won ? 'won' : 'lost'}
    >
      {won ? <FaTrophy aria-hidden='true' className='h-4 w-4 text-atlas-gold' /> : null}
      <span>
        <span className='sr-only'>Your score: </span>
        {scoreWords(guesses, won)}
      </span>
    </p>
  );
}

export default DailyScore;
