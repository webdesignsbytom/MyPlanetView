import React from 'react';
// Components
import PaperCard from '@/components/common/PaperCard';
// Utils
import { DAILY_GUESSES, DAILY_HINT_AFTER } from '@/utils/daily/dailyRules';
import { squareKey } from '@/utils/daily/dailyWords';

const RULES = [
  'Every day there’s a new landmark, drawn as a little 3D model. Which country is it in?',
  `You have ${DAILY_GUESSES} guesses. After each miss you’re told how far the landmark is from the middle of the country you guessed, and which way to look.`,
  `Miss ${DAILY_HINT_AFTER} times and its name shows as a hint.`,
  'Everyone gets the same landmark, and the next one comes at midnight UTC.',
  'Your guesses and your record are kept in this browser, so there’s nothing to sign up for.',
];

/**
 * The rules, the squares' key (its distances in the viewer's `unit`, km in the first render) and
 * where results are kept: all in the first render.
 */
function DailyHowToPlay({ unit = 'km' }) {
  return (
    <PaperCard strip title='How to play' titleId='daily-how-title' data-daily-how=''>
      <ul className='grid list-disc gap-2 pl-5 leading-relaxed'>
        {RULES.map((rule) => (
          <li key={rule}>{rule}</li>
        ))}
      </ul>
      <div className='grid gap-2'>
        <h3 className='text-sm font-semibold uppercase tracking-wide'>The squares in your result</h3>
        <ul className='grid gap-1.5' data-daily-key=''>
          {squareKey(unit).map(([square, words]) => (
            <li key={square} className='grid grid-cols-[1.5rem_minmax(0,1fr)] items-center gap-3'>
              <span aria-hidden='true' className='text-lg leading-none'>
                {square}
              </span>
              <span>{words}</span>
            </li>
          ))}
        </ul>
        <p className='text-sm opacity-80'>The arrows point the way from your guess to the landmark.</p>
      </div>
    </PaperCard>
  );
}

export default DailyHowToPlay;
