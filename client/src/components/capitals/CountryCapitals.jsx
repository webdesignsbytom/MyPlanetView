import React, { useCallback, useMemo, useRef, useState } from 'react';
import { FaCheck } from 'react-icons/fa';
// Components
import CountUpPill from '@/components/common/CountUpPill';
import CheckboxInput from '@/components/ui/CheckboxInput';
// Hooks
import useCapitalMarks from '@/hooks/useCapitalMarks';
import useSplitUk from '@/hooks/useSplitUk';
// Utils
import { capitalCounts, capitalsIn } from '@/utils/map/capitalRules';

/**
 * A place's capital in its ticket, above the landmarks (docs/API.md "Capital cities"; job 19):
 * "Capital: Paris", with an editor's "Been here" tick, or a mark when it's ticked for anyone
 * else. A place with several capitals has a line each, its main one first; a UK nation's
 * capital is on its nation's ticket on a map that splits the UK. Nothing for a place with none.
 * A tick, once saved, shows the map's count of capitals rolling up by one beside its box
 * (CountUpPill; 25 Dec 2026, the user's wish); taking a tick off shows nothing.
 */
function CountryCapitals({ code }) {
  const splitUk = useSplitUk();
  const { ticked, onToggle } = useCapitalMarks();
  const capitals = useMemo(() => capitalsIn(code, splitUk), [code, splitUk]);
  const [error, setError] = useState('');
  // The count rolling up: { key, from, to, n }, `n` new on every tick so the pill starts again
  const [rolled, setRolled] = useState(null);
  const ticks = useRef(0);
  const rolledAway = useCallback(() => setRolled(null), []);
  if (!capitals.length) return null;

  const toggle = (capitalKey, been) => {
    setError('');
    // A tick taken off takes its pill with it: the count it shows is no longer right
    if (!been) setRolled(null);
    const before = capitalCounts([...ticked]).capitals;
    // A second capital of a place already counted adds nothing (each place counts once)
    const after = capitalCounts([...ticked, capitalKey]).capitals;
    onToggle(capitalKey, been)
      .then(() => {
        if (!been || after === before) return;
        ticks.current += 1;
        setRolled({ key: capitalKey, from: before, to: after, n: ticks.current });
      })
      .catch((err) => setError(err?.friendlyMessage || 'That couldn’t be saved. Please try again.'));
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
                <span className='relative grid items-center'>
                  {/* Floating left of the box, taking no room: the line keeps its height while
                      it plays (26 Dec 2026, the user's wish), on the ticket's own navy where it
                      meets a long name */}
                  {rolled?.key === capital.key ? (
                    <CountUpPill
                      key={rolled.n}
                      label='Capitals'
                      from={rolled.from}
                      to={rolled.to}
                      onDone={rolledAway}
                      className='absolute right-full top-1/2 mr-2 w-max -translate-y-1/2 bg-atlas-deep'
                    />
                  ) : null}
                  <CheckboxInput
                    id={`capital-been-${capital.key}`}
                    checked={been}
                    onChange={(e) => toggle(capital.key, e.target.checked)}
                    // Its middle level with the box's: the small words sized on the label itself,
                    // one line tall, so the ticket's larger lettering can't sit them off centre
                    centred
                    label='Been here'
                    labelClassName='text-xs font-medium leading-none'
                    // "the capital": Brasília, Asmara and Gustavia share their name with a landmark on the same ticket
                    ariaLabel={`Been to ${capital.name}, the capital`}
                  />
                </span>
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
