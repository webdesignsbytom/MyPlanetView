import React from 'react';
// Utils
import { answerCodes } from '@/utils/daily/dailyRules';
import { countryName } from '@/utils/map/countries';
import { withThe } from '@/utils/map/travelStatWords';

/**
 * The day's game over, first and across the card (19 Dec 2026, the user's drawing): got it or
 * not, large in gold, then what it was and where.
 */
function DailyHeadline({ model, guesses, won }) {
  const where = answerCodes(model)
    .map((code) => withThe(countryName(code)))
    .join(' and ');
  return (
    <div className='grid justify-items-center gap-2 text-center' data-daily-headline=''>
      <h3 className='text-4xl font-semibold leading-tight text-atlas-title sm:text-5xl'>
        {won ? (guesses.length === 1 ? 'First time!' : `You got it in ${guesses.length}!`) : 'Not this time'}
      </h3>
      <p className='text-lg' data-daily-answer=''>
        It’s {model.name}, in {where}.
      </p>
    </div>
  );
}

export default DailyHeadline;
