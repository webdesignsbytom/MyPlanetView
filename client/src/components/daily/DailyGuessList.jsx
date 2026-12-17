import React from 'react';
import { FiArrowUp } from 'react-icons/fi';
// Utils
import { DIRECTION_WORDS, distanceWords } from '@/utils/daily/dailyWords';
import { countryName } from '@/utils/map/countries';

// The arrow turned to each compass point (one drawn arrow: the emoji ones sat in grey boxes on
// some phones)
const ARROW_TURNS = Object.freeze({
  N: 'rotate-0',
  NE: 'rotate-45',
  E: 'rotate-90',
  SE: 'rotate-135',
  S: 'rotate-180',
  SW: 'rotate-225',
  W: 'rotate-270',
  NW: 'rotate-315',
});

/**
 * The day's guesses so far, one slim row each: the country (whole, wrapping if it's long), then
 * how far the landmark is from it in the viewer's `unit` and an arrow the way to look (the way in
 * words for screen readers), or "Right!". Nothing before the first guess: the field says how many
 * are left (17 Dec 2026, the user's wish: the empty rows for the tries to come and the squares
 * took up loads of room, and the names were cut short; the squares are the shared result's).
 */
function DailyGuessList({ guesses, unit = 'km' }) {
  if (!guesses.length) return null;
  return (
    <ol className='grid gap-1.5' aria-label='Your guesses'>
      {guesses.map((guess, index) => (
        <li
          key={guess.code}
          data-daily-guess={guess.code}
          data-correct={guess.correct ? 'true' : 'false'}
          className={`grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 rounded-md border px-3 py-2 ${
            guess.correct ? 'border-atlas-good font-semibold' : 'border-field-edge'
          }`}
        >
          <span className='min-w-0 break-words'>
            <span className='sr-only'>Guess {index + 1}: </span>
            {countryName(guess.code)}
          </span>
          {guess.correct ? (
            <span className='text-sm'>Right!</span>
          ) : guess.km === null || guess.km === undefined ? null : (
            <span className='grid grid-flow-col items-center gap-2 whitespace-nowrap text-sm tabular-nums' data-daily-distance=''>
              <span>
                {distanceWords(guess.km, unit)}
                <span className='sr-only'> away</span>
              </span>
              {guess.direction ? (
                <>
                  <FiArrowUp aria-hidden='true' data-daily-way={guess.direction} className={`size-4 shrink-0 text-atlas-gold-bright ${ARROW_TURNS[guess.direction]}`} />
                  <span className='sr-only'>, to the {DIRECTION_WORDS[guess.direction]}</span>
                </>
              ) : null}
            </span>
          )}
        </li>
      ))}
    </ol>
  );
}

export default DailyGuessList;
