import React, { useId, useMemo, useState } from 'react';
import { FaCamera, FaCheck } from 'react-icons/fa';
// Components
import MapPanel from '@/components/map/MapPanel';
import MapActionButton from '@/components/map/MapActionButton';
import VerifyFirstNote from '@/components/map/VerifyFirstNote';
import CheckboxInput from '@/components/ui/CheckboxInput';
import TextInput from '@/components/ui/TextInput';
// Hooks
import useCapitalMarks from '@/hooks/useCapitalMarks';
import useCapitalSuggestions from '@/hooks/useCapitalSuggestions';
import useSplitUk from '@/hooks/useSplitUk';
// Utils
import { capitalByKey, capitalCountWords, capitalCounts, capitalGroups } from '@/utils/map/capitalRules';

const HEADING = 'font-travel text-lg uppercase leading-tight tracking-wide text-colour9';

/**
 * The capital cities checklist (docs/API.md "Capital cities"; 10 Dec 2026, job 19), opened from
 * the statistics' count and the country list: every capital by continent with its place, a
 * search, the count per continent, and an editor's "Been here" tick on each (a mark for anyone
 * else). At the top, an editor's "From your photos": the capitals the map's photos were taken
 * near and not ticked, each with "Tick it" (never ticked by itself). Pressing a capital's place
 * opens its ticket (`onShowCountry`). `mapId` asks for the suggestions (editors only).
 */
function CapitalsPanel({ tickedKeys = [], mapId = null, locked = false, onShowCountry = null, onClose }) {
  const searchId = useId();
  const splitUk = useSplitUk();
  const { onToggle } = useCapitalMarks();
  const [query, setQuery] = useState('');
  const [error, setError] = useState('');
  const ticked = useMemo(() => new Set(tickedKeys), [tickedKeys]);
  const counts = useMemo(() => capitalCounts(tickedKeys), [tickedKeys]);
  const groups = useMemo(() => capitalGroups({ splitUk, tickedKeys, query }), [splitUk, tickedKeys, query]);
  const { suggestions } = useCapitalSuggestions(onToggle ? mapId : null, tickedKeys);

  const toggle = (capitalKey, been, method = 'tick') => {
    setError('');
    onToggle(capitalKey, been, { method }).catch((err) => setError(err?.friendlyMessage || 'That couldn’t be saved. Please try again.'));
  };

  return (
    <MapPanel title='Capital cities' roomy onClose={onClose}>
      <div className='grid gap-4' data-capitals-panel>
        <p className='text-sm' data-capitals-count={counts.capitals}>
          <span className='font-semibold'>{capitalCountWords(counts)}</span>
          {onToggle ? '. Tick the ones you’ve been to.' : '.'}
        </p>
        {locked ? <VerifyFirstNote action='tick off capitals' /> : null}
        {error ? (
          <p role='alert' className='text-sm font-medium text-status-critical'>
            {error}
          </p>
        ) : null}

        {onToggle && suggestions.length ? (
          <section className='grid gap-2' aria-labelledby={`${searchId}-photos`} data-capital-suggestions>
            <h3 id={`${searchId}-photos`} className={HEADING}>
              From your photos
            </h3>
            <ul className='grid gap-2'>
              {suggestions.map(({ key }) => {
                const capital = capitalByKey(key);
                if (!capital) return null;
                return (
                  <li key={key} className='grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-2 text-sm' data-capital-suggestion={key}>
                    <FaCamera aria-hidden='true' className='text-colour9' />
                    <span>Your photos say you’ve been to {capital.name}</span>
                    <MapActionButton quiet onClick={() => toggle(key, true, 'photos')}>
                      {/* The whole name hidden in one piece: Chrome parts a name round a hidden span ("Tick it : Rome") */}
                      <span aria-hidden='true'>Tick it</span>
                      <span className='sr-only'>Tick it: {capital.name}</span>
                    </MapActionButton>
                  </li>
                );
              })}
            </ul>
          </section>
        ) : null}

        <div className='grid gap-1'>
          <label htmlFor={searchId} className='sr-only'>
            Search capitals and their countries
          </label>
          <TextInput id={searchId} type='search' value={query} onChange={(e) => setQuery(e.target.value)} placeholder='Search capitals' autoComplete='off' />
        </div>

        {groups.length ? (
          groups.map((group) => (
            <section key={group.continent} className='grid gap-2' aria-labelledby={`${searchId}-${group.continent}`} data-capitals-continent={group.continent}>
              <h3 id={`${searchId}-${group.continent}`} className={`${HEADING} grid grid-cols-[minmax(0,1fr)_auto] items-baseline gap-2`}>
                <span>{group.label}</span>
                <span className='font-main text-sm normal-case tracking-normal'>
                  {group.ticked} of {group.total}
                </span>
              </h3>
              <ul className='grid divide-y divide-dashed divide-poster-brown/40'>
                {group.capitals.map((capital) => {
                  const been = ticked.has(capital.key);
                  return (
                    <li key={capital.key} className='grid grid-cols-[minmax(0,1fr)_auto] items-center gap-3 py-1.5 text-sm' data-capital-row={capital.key}>
                      {onToggle ? (
                        <CheckboxInput
                          id={`${searchId}-been-${capital.key}`}
                          checked={been}
                          onChange={(e) => toggle(capital.key, e.target.checked)}
                          label={capital.name}
                          ariaLabel={`Been to ${capital.name}`}
                        />
                      ) : (
                        <span className='grid grid-cols-[1rem_minmax(0,1fr)] items-center gap-2'>
                          {been ? <FaCheck aria-label='Been here' className='text-poster-red-deep' data-capital-mark /> : <span aria-hidden='true' />}
                          <span>{capital.name}</span>
                        </span>
                      )}
                      {onShowCountry ? (
                        <button type='button' onClick={() => onShowCountry(capital.place)} className='text-right text-xs underline-offset-2 hover:underline'>
                          {capital.placeName}
                        </button>
                      ) : (
                        <span className='text-right text-xs'>{capital.placeName}</span>
                      )}
                    </li>
                  );
                })}
              </ul>
            </section>
          ))
        ) : (
          <p className='text-sm'>No capital matches “{query.trim()}”.</p>
        )}
      </div>
    </MapPanel>
  );
}

export default CapitalsPanel;
