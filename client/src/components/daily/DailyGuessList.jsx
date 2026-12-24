import React from 'react';
import { FiCheck } from 'react-icons/fi';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
// Utils
import { ARROW_TURNS } from '@/utils/daily/arrowTurns';
import { DIRECTION_WORDS, distanceWords } from '@/utils/daily/dailyWords';
import { countryName } from '@/utils/map/countries';

// Each row a pill in a button's colours (21 Dec 2026, the user's wish: "they dont stand out at
// all. maybe try the blue button colour for a guess and the yellow button colour for a correct
// guess"): a miss the site's blue button (btn-paper's raised navy, lit along its top, a muted
// gold edge, cream words), the right one its gold button (the bucket list's "Add an experience",
// the bar's Sign Up), navy words. In the raw colours, so the same on dark mode's cream card.
const ROW = 'grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 rounded-full border px-4 py-2';
const MISS_ROW =
  'border-(--atlas-gold-muted) bg-(--atlas-raised) bg-linear-to-b from-(--atlas-field) to-(--atlas-raised) font-semibold text-(--atlas-cream) shadow-[inset_0_1px_0_color-mix(in_srgb,var(--atlas-cream)_22%,transparent),0_2px_5px_var(--atlas-shadow)]';
const RIGHT_ROW =
  'border-(--atlas-gold-bright) bg-(--atlas-gold) bg-linear-to-b from-(--atlas-gold-bright) to-(--atlas-gold) font-bold text-(--atlas-deep) shadow-[inset_0_1px_0_color-mix(in_srgb,var(--atlas-cream)_60%,transparent),0_3px_8px_var(--atlas-shadow)]';

/**
 * The day's guesses so far, one slim row each: the country (whole, wrapping if it's long), then
 * how far the landmark is from it in the viewer's `unit` and an arrow the way to look (the way in
 * words for screen readers), or a tick and "Right!". A miss in the blue button's colours, the
 * right one in the gold button's. Nothing before the first guess: the field says how many are left
 * (17 Dec 2026, the user's wish: the empty rows for the tries to come and the squares took up
 * loads of room, and the names were cut short; the squares are the shared result's).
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
          className={`${ROW} ${guess.correct ? RIGHT_ROW : MISS_ROW}`}
        >
          <span className='min-w-0 break-words'>
            <span className='sr-only'>Guess {index + 1}: </span>
            {countryName(guess.code)}
          </span>
          {guess.correct ? (
            <span className='grid grid-flow-col items-center gap-1.5 text-sm' data-daily-right=''>
              <FiCheck aria-hidden='true' className='size-4 shrink-0 stroke-3' />
              Right!
            </span>
          ) : guess.km === null || guess.km === undefined ? null : (
            <span className='grid grid-flow-col items-center gap-2 whitespace-nowrap text-sm tabular-nums' data-daily-distance=''>
              <span>
                {distanceWords(guess.km, unit)}
                <span className='sr-only'> away</span>
              </span>
              {guess.direction ? (
                <>
                  <PlaneArrow way='up' data-daily-way={guess.direction} className={`size-4 shrink-0 text-(--atlas-gold-bright) ${ARROW_TURNS[guess.direction]}`} />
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
