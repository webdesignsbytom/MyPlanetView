import React from 'react';
// Utils
import { DAILY_GUESSES, squareFor } from '@/utils/daily/dailyRules';
import { DIRECTION_ARROWS, DIRECTION_WORDS, distanceWords } from '@/utils/daily/dailyWords';
import { countryName } from '@/utils/map/countries';

/**
 * The day's guesses so far, one row each: its square, the country, how far the landmark is from
 * it and which way (an arrow, with the way in words for screen readers), then the tries still to
 * come as empty rows (hidden from screen readers).
 */
function DailyGuessList({ guesses }) {
  const empty = Math.max(0, DAILY_GUESSES - guesses.length);
  return (
    <div className='grid gap-1.5'>
      {guesses.length ? (
        <ol className='grid gap-1.5' aria-label='Your guesses'>
          {guesses.map((guess, index) => (
            <li
              key={guess.code}
              data-daily-guess={guess.code}
              data-correct={guess.correct ? 'true' : 'false'}
              className={`grid grid-cols-[auto_minmax(0,1fr)_auto_2rem] items-center gap-3 rounded-md border px-3 py-2 ${
                guess.correct ? 'border-atlas-good font-semibold' : 'border-field-edge'
              }`}
            >
              <span aria-hidden='true' className='text-lg leading-none'>
                {squareFor(guess)}
              </span>
              <span className='min-w-0 truncate'>
                <span className='sr-only'>Guess {index + 1}: </span>
                {countryName(guess.code)}
              </span>
              <span className='text-sm tabular-nums'>
                {guess.correct ? 'Right!' : guess.km === null ? '' : `${distanceWords(guess.km)} away`}
              </span>
              <span className='text-center text-lg leading-none'>
                {guess.direction ? (
                  <>
                    <span aria-hidden='true'>{DIRECTION_ARROWS[guess.direction]}</span>
                    <span className='sr-only'>to the {DIRECTION_WORDS[guess.direction]}</span>
                  </>
                ) : null}
              </span>
            </li>
          ))}
        </ol>
      ) : null}
      {Array.from({ length: empty }, (_, index) => (
        <div key={`empty-${index}`} aria-hidden='true' data-daily-empty='' className='h-10 rounded-md border border-dashed border-field-edge opacity-50' />
      ))}
    </div>
  );
}

export default DailyGuessList;
