import React, { useId, useMemo, useRef, useState } from 'react';
// Components
import Button from '@/components/common/Button';
import { INPUT_SURFACE_CLASS } from '@/components/ui/TextInput';
// Utils
import { findCountry, matchCountries } from '@/utils/daily/dailyRules';
import { guessesLeftWords } from '@/utils/daily/dailyWords';
import { countryName } from '@/utils/map/countries';

/**
 * The daily landmark's guess: a country typed, with the countries it could be listed under the
 * box (a combobox: the arrow keys move through them, Enter or a press fills the box, Escape
 * closes the list), then "Guess". A country already guessed isn't offered again. `onGuess(code)`.
 */
function DailyGuessField({ guessed, left, onGuess }) {
  const id = useId();
  const inputRef = useRef(null);
  const [text, setText] = useState('');
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(-1);
  const [error, setError] = useState('');
  const matches = useMemo(() => matchCountries(text, guessed), [text, guessed]);
  const listId = `${id}-countries`;
  const hintId = `${id}-hint`;
  const errorId = `${id}-error`;
  const showList = open && matches.length > 0;

  const choose = (code) => {
    setText(countryName(code));
    setOpen(false);
    setActive(-1);
    setError('');
    inputRef.current?.focus();
  };

  const submit = (e) => {
    e?.preventDefault();
    const code = findCountry(text);
    if (!code) return setError(text.trim() ? 'Choose a country from the list.' : 'Type a country first.');
    if (guessed.includes(code)) return setError(`You’ve guessed ${countryName(code)} already.`);
    setText('');
    setOpen(false);
    setActive(-1);
    setError('');
    onGuess(code);
    return undefined;
  };

  const onKeyDown = (e) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!matches.length) return;
      e.preventDefault();
      setOpen(true);
      const step = e.key === 'ArrowDown' ? 1 : -1;
      setActive((now) => (now < 0 && step < 0 ? matches.length - 1 : (now + step + matches.length) % matches.length));
    } else if (e.key === 'Enter' && showList && active >= 0) {
      e.preventDefault();
      choose(matches[active]);
    } else if (e.key === 'Escape' && showList) {
      e.preventDefault();
      setOpen(false);
      setActive(-1);
    }
  };

  return (
    <form onSubmit={submit} noValidate className='grid gap-2' data-daily-guess-form=''>
      <label htmlFor={`${id}-input`} className='text-sm font-semibold'>
        Which country is it in?
      </label>
      {/* The button beside the box on every screen: under it, the open list covered it */}
      <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-2'>
        <div className='relative'>
          <input
            ref={inputRef}
            id={`${id}-input`}
            type='text'
            role='combobox'
            autoComplete='off'
            autoCapitalize='words'
            spellCheck='false'
            aria-autocomplete='list'
            aria-expanded={showList}
            aria-controls={listId}
            aria-activedescendant={showList && active >= 0 ? `${id}-option-${matches[active]}` : undefined}
            aria-describedby={[hintId, error ? errorId : null].filter(Boolean).join(' ')}
            aria-invalid={error ? 'true' : undefined}
            value={text}
            onChange={(e) => {
              setText(e.target.value);
              setOpen(true);
              setActive(-1);
              setError('');
            }}
            onKeyDown={onKeyDown}
            onFocus={() => setOpen(true)}
            onBlur={() => setOpen(false)}
            placeholder='Type a country'
            className={INPUT_SURFACE_CLASS}
          />
          <ul
            id={listId}
            role='listbox'
            aria-label='Countries'
            hidden={!showList}
            className='absolute inset-x-0 top-full z-20 mt-1 grid max-h-64 overflow-auto rounded-md border border-field-edge bg-field py-1 text-colour4 shadow-lift-sm'
          >
            {matches.map((code, index) => (
              <li
                key={code}
                id={`${id}-option-${code}`}
                role='option'
                aria-selected={index === active}
                data-daily-option={code}
                // A press chooses it without taking the focus from the box
                onMouseDown={(e) => {
                  e.preventDefault();
                  choose(code);
                }}
                className='cursor-pointer px-3 py-1.5 aria-selected:bg-atlas-gold-bright aria-selected:text-atlas-deep hover:bg-atlas-gold-bright hover:text-atlas-deep'
              >
                {countryName(code)}
              </li>
            ))}
          </ul>
        </div>
        <Button type='submit'>Guess</Button>
      </div>
      <p id={hintId} className='text-xs opacity-80'>
        {guessesLeftWords(left)}
      </p>
      {error ? (
        <p id={errorId} role='alert' className='text-sm font-medium text-status-critical'>
          {error}
        </p>
      ) : null}
    </form>
  );
}

export default DailyGuessField;
