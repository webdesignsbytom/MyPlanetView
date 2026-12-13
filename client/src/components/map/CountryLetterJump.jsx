import React, { memo } from 'react';
// Utils
import { ALPHABET } from '@/utils/countries/countryFinder';

// A letter: the country guides' look (CountryFinderForm), gold lettering on the card, faded
// when no country is shown under it
const LETTER =
  'grid min-h-9 place-items-center rounded-md border border-colour9 px-1 text-sm font-semibold text-colour6 transition enabled:hover:bg-colour6/15 disabled:cursor-not-allowed disabled:opacity-35 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-colour6';

/**
 * The alphabet over the country list (13 Dec 2026, the user's wish: "an alphabet at the top to
 * jump to a country list by letter"). A letter jumps to its countries (`onJump(letter)`); one
 * with no country shown (X always, others after a search or a filter, `letters` the ones
 * shown) is off. Nine to a row on phones, so each is a finger wide; thirteen from sm. Buttons
 * with no list round them: the list's rows are the panel's only list items.
 */
function CountryLetterJump({ letters, onJump }) {
  return (
    <nav aria-label='Jump to a letter' className='grid grid-cols-9 gap-1 sm:grid-cols-13' data-letter-jump=''>
      {ALPHABET.map((letter) => (
        <button key={letter} type='button' disabled={!letters.has(letter)} onClick={() => onJump(letter)} className={LETTER} data-letter={letter}>
          {letter}
        </button>
      ))}
    </nav>
  );
}

export default memo(CountryLetterJump);
