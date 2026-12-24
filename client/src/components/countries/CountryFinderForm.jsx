import React from 'react';
// Utils
import { ALPHABET, WHEN_CHOICES, whenLabel } from '@/utils/countries/countryFinder';
import { useAtlasLook } from '@/components/site/siteLook';
// Components
import FormField from '@/components/ui/FormField';
import TextInput from '@/components/ui/TextInput';
import RadioInput from '@/components/ui/RadioInput';

// A letter: gold lettering on the card, filled gold when chosen (no hover tint then, which
// would cover the fill), faded when no guide is left under it
const letterClass = (pressed) =>
  `grid min-h-9 place-items-center rounded-md border px-1.5 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-35 ${
    pressed ? 'border-colour6 bg-colour6 text-colour1' : 'border-colour9 text-colour6 enabled:hover:bg-colour6/15'
  }`;

/**
 * The country index's filters (CountryFinder holds them): the search by name, when to go
 * (the month's two choices wait for the month, which only the browser knows), the letters
 * (one with no country left under the other filters is off, unless it's the one chosen), and
 * how many show, said politely as it changes, with a way back to every guide.
 */
function CountryFinderForm({ query, onQuery, letter, onLetter, letters, when, onWhen, month, count, onClear }) {
  const atlas = useAtlasLook();

  return (
    <form role='search' aria-label='Find a country guide' onSubmit={(e) => e.preventDefault()} className={`grid gap-5 ${atlas ? 'atlas-fields' : ''}`}>
      <FormField id='country-finder-search' label='Search by name' align='start'>
        <TextInput
          type='search'
          value={query}
          onChange={(e) => onQuery(e.target.value)}
          placeholder='France, Japan, Peru…'
          autoComplete='off'
          spellCheck={false}
        />
      </FormField>

      <div role='radiogroup' aria-labelledby='country-finder-when-label' className='grid gap-2'>
        <p id='country-finder-when-label' className='text-sm font-medium'>
          When to go
        </p>
        <div className='grid gap-2 md:auto-cols-max md:grid-flow-col md:gap-x-6'>
          {WHEN_CHOICES.map((choice) => (
            <RadioInput
              key={choice}
              id={`country-finder-when-${choice}`}
              name='country-finder-when'
              value={choice}
              checked={when === choice}
              onChange={() => onWhen(choice)}
              label={whenLabel(choice, month)}
              disabled={choice !== 'any' && month === null}
            />
          ))}
        </div>
      </div>

      <div role='group' aria-labelledby='country-finder-letters-label' className='grid gap-2'>
        <p id='country-finder-letters-label' className='text-sm font-medium'>
          First letter
        </p>
        {/* As many to a row as fit on smaller screens; from lg two rows, "All" and A to M over N to Z
            (24 Dec 2026, the user's wish: in one row the wide letters ran out of their buttons) */}
        <div className='grid grid-cols-[repeat(auto-fill,minmax(2.25rem,1fr))] gap-1.5 lg:grid-cols-[repeat(14,minmax(0,1fr))]'>
          <button type='button' aria-pressed={!letter} onClick={() => onLetter('')} className={letterClass(!letter)} data-letter='all'>
            All
          </button>
          {ALPHABET.map((value) => (
            <button
              key={value}
              type='button'
              aria-pressed={letter === value}
              disabled={letter !== value && !letters.has(value)}
              onClick={() => onLetter(letter === value ? '' : value)}
              className={letterClass(letter === value)}
              data-letter={value}
            >
              {value}
            </button>
          ))}
        </div>
      </div>

      <div className='grid items-center gap-3 sm:grid-cols-[minmax(0,1fr)_auto]'>
        <p role='status' className='text-sm text-colour5' data-country-finder-count=''>
          {count}
        </p>
        {onClear ? (
          <button type='button' onClick={onClear} className='btn-paper text-sm [--btn-leading:1.25rem] [--btn-pad-x:1rem] [--btn-pad-y:0.375rem] [--btn-size:1rem]'>
            Clear the filters
          </button>
        ) : null}
      </div>
    </form>
  );
}

export default CountryFinderForm;
