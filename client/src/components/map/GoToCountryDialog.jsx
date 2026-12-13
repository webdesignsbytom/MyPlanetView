import React, { useEffect, useId, useMemo, useRef, useState } from 'react';
// Components
import Modal from '@/components/common/Modal';
import Button from '@/components/common/Button';
import { INPUT_SURFACE_CLASS } from '@/components/ui/TextInput';
// Utils
import { findPlace, matchPlaces } from '@/utils/map/goToCountry';
import { COUNTRY_BY_CODE, countryName } from '@/utils/map/countries';

/**
 * "Go to a country" (the map's / key; 13 Dec 2026, the user's idea): a place's name or its
 * two-letter code typed (FR, "Fra"), the places it could be listed under the box (a combobox: the
 * arrow keys move through them, a press opens one), and Enter opens the one marked, else the
 * best. `onGo(code)` opens its ticket; `splitUk`: the map's places (the UK's nations).
 */
function GoToCountryDialog({ splitUk = false, onGo, onClose }) {
  const id = useId();
  const inputRef = useRef(null);
  const [text, setText] = useState('');
  const [active, setActive] = useState(-1);
  const [error, setError] = useState('');
  const matches = useMemo(() => matchPlaces(text, splitUk), [text, splitUk]);
  const listId = `${id}-places`;
  const hintId = `${id}-hint`;
  const errorId = `${id}-error`;

  // Focus on the box: the dialog first focuses its close stamp
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  const go = (code) => {
    if (!code) return setError(text.trim() ? 'No country by that name or code.' : 'Type a country’s name or code first.');
    onGo(code);
    return undefined;
  };

  const onKeyDown = (e) => {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      if (!matches.length) return;
      e.preventDefault();
      const step = e.key === 'ArrowDown' ? 1 : -1;
      setActive((now) => (now < 0 && step < 0 ? matches.length - 1 : (now + step + matches.length) % matches.length));
    }
  };

  return (
    <Modal title='Go to a country' onClose={onClose}>
      <form
        noValidate
        className='grid gap-2'
        data-go-to-country=''
        onSubmit={(e) => {
          e.preventDefault();
          go(active >= 0 ? matches[active] : findPlace(text, splitUk));
        }}
      >
        <label htmlFor={`${id}-input`} className='text-sm font-semibold'>
          Country or its code
        </label>
        <div className='grid grid-cols-[minmax(0,1fr)_auto] gap-2'>
          <input
            ref={inputRef}
            id={`${id}-input`}
            type='text'
            role='combobox'
            autoComplete='off'
            autoCapitalize='words'
            spellCheck='false'
            aria-autocomplete='list'
            aria-expanded={matches.length > 0}
            aria-controls={listId}
            aria-activedescendant={active >= 0 && matches[active] ? `${id}-option-${matches[active]}` : undefined}
            aria-describedby={[hintId, error ? errorId : null].filter(Boolean).join(' ')}
            aria-invalid={error ? 'true' : undefined}
            value={text}
            onChange={(e) => {
              setText(e.target.value);
              setActive(-1);
              setError('');
            }}
            onKeyDown={onKeyDown}
            placeholder='France, or FR'
            className={INPUT_SURFACE_CLASS}
          />
          <Button type='submit'>Go</Button>
        </div>
        <p id={hintId} className='text-xs opacity-80'>
          Type a name or a two-letter code, then press Enter.
        </p>
        {error ? (
          <p id={errorId} role='alert' className='text-sm font-medium text-status-critical'>
            {error}
          </p>
        ) : null}
        <ul id={listId} role='listbox' aria-label='Places' hidden={!matches.length} className='grid gap-0.5 py-1'>
          {matches.map((code, index) => (
            <li
              key={code}
              id={`${id}-option-${code}`}
              role='option'
              aria-selected={index === active}
              data-go-to-option={code}
              // A press opens it without taking the focus from the box first
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => go(code)}
              className='grid cursor-pointer grid-cols-[minmax(0,1fr)_auto] gap-3 rounded-md px-3 py-1.5 hover:bg-atlas-gold-bright hover:text-atlas-deep aria-selected:bg-atlas-gold-bright aria-selected:text-atlas-deep'
            >
              <span>{countryName(code)}</span>
              {/* A country's own code; the site's made-up ones (England's XE, the poles') aren't shown */}
              <span className='font-mono text-xs opacity-70'>{COUNTRY_BY_CODE[code]?.kind ? '' : code}</span>
            </li>
          ))}
        </ul>
      </form>
    </Modal>
  );
}

export default GoToCountryDialog;
