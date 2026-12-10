import React, { useMemo, useState } from 'react';
import { FaCheck } from 'react-icons/fa';
// Components
import CheckboxInput from '@/components/ui/CheckboxInput';
// Hooks
import useCapitalMarks from '@/hooks/useCapitalMarks';
import useSplitUk from '@/hooks/useSplitUk';
// Utils
import { capitalsIn } from '@/utils/map/capitalRules';

/**
 * A place's capital in its ticket, above the landmarks (docs/API.md "Capital cities"; job 19):
 * "Capital: Paris", with an editor's "Been here" tick, or a mark when it's ticked for anyone
 * else. A place with several capitals has a line each, its main one first; a UK nation's
 * capital is on its nation's ticket on a map that splits the UK. Nothing for a place with none.
 */
function CountryCapitals({ code }) {
  const splitUk = useSplitUk();
  const { ticked, onToggle } = useCapitalMarks();
  const capitals = useMemo(() => capitalsIn(code, splitUk), [code, splitUk]);
  const [error, setError] = useState('');
  if (!capitals.length) return null;

  const toggle = (capitalKey, been) => {
    setError('');
    onToggle(capitalKey, been).catch((err) => setError(err?.friendlyMessage || 'That couldn’t be saved. Please try again.'));
  };
  return (
    <section className='grid gap-1' aria-label={capitals.length > 1 ? 'Capital cities' : 'Capital city'} data-country-capitals={code}>
      <ul className='grid gap-1'>
        {capitals.map((capital) => {
          const been = ticked.has(capital.key);
          return (
            <li key={capital.key} data-capital={capital.key} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 text-sm'>
              <span>
                <span className='font-semibold'>Capital:</span> {capital.name}
              </span>
              {onToggle ? (
                <CheckboxInput
                  id={`capital-been-${capital.key}`}
                  checked={been}
                  onChange={(e) => toggle(capital.key, e.target.checked)}
                  label={<span className='text-xs font-medium'>Been here</span>}
                  // "the capital": Brasília, Asmara and Gustavia share their name with a landmark on the same ticket
                  ariaLabel={`Been to ${capital.name}, the capital`}
                />
              ) : been ? (
                <span className='grid grid-cols-[auto_auto] items-center gap-1 text-xs font-semibold text-poster-red-deep' data-capital-mark>
                  <FaCheck aria-hidden='true' />
                  <span>Been here</span>
                </span>
              ) : null}
            </li>
          );
        })}
      </ul>
      {error ? (
        <p role='alert' className='text-sm font-medium text-status-critical'>
          {error}
        </p>
      ) : null}
    </section>
  );
}

export default CountryCapitals;
