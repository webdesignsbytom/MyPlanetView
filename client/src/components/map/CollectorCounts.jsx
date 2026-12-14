import React, { useId, useMemo, useState } from 'react';
// Utils
import { unCountsFrom } from '@/utils/map/unMembers';
import { capitalCounts, capitalPlace, unCapitalsToGo } from '@/utils/map/capitalRules';
import { countryName } from '@/utils/map/countries';
// Hooks
import useSplitUk from '@/hooks/useSplitUk';

const HEADING = 'font-travel text-lg uppercase leading-tight tracking-wide text-colour9';
const LINK = 'justify-self-start text-left text-sm font-semibold text-colour6 underline underline-offset-2';

/**
 * Collector's counts in the statistics panel (24 Nov 2026, the user's wish): the map counted
 * against lists serious travellers use, beside its own count. Only a counter: the map itself and
 * what's marked on it never change. First the UN's 193 member states (utils/map/unMembers.js):
 * how many of them the map's visited and lived-in places count for (`count`, the server's
 * `stats.unCountries`, else worked out here), and the ones still to go, A–Z, folded away until
 * asked for; each opens its country's ticket (`onOpenCountry`) where there is one.
 * Then the capital cities ticked (`capitalKeys`, the map's `tickedCapitalKeys`; job 19, 10 Dec
 * 2026): the UN members' main capitals of 193, "and N more" for the rest, the ones to go folded
 * away (each opening its place: London England's on a split map), and the checklist
 * (`onOpenCapitals`). Without `capitalKeys`, no capitals line.
 */
function CollectorCounts({ count = null, visits = [], onOpenCountry = null, capitalKeys = null, onOpenCapitals = null }) {
  const headingId = useId();
  const listId = useId();
  const capitalListId = useId();
  const splitUk = useSplitUk();
  const [showToGo, setShowToGo] = useState(false);
  const [showCapitalsToGo, setShowCapitalsToGo] = useState(false);
  const { visited, toGo, total } = useMemo(() => unCountsFrom(visits), [visits]);
  const been = count ?? visited.length;
  const share = Math.round((been / total) * 100);
  const capitals = useMemo(() => (capitalKeys ? capitalCounts(capitalKeys) : null), [capitalKeys]);
  const capitalsToGo = useMemo(() => (capitalKeys ? unCapitalsToGo(capitalKeys) : []), [capitalKeys]);

  // Spaced out (14 Dec 2026, the user's wish: "too bunched up"): each count a block of its own,
  // its figures, bar and words apart, its links apart from them, a dashed rule between the two
  return (
    <section className='grid gap-4 pt-3' aria-labelledby={headingId} data-collector-counts>
      <h3 id={headingId} className={HEADING}>
        Collector’s counts
      </h3>
      <div className='grid gap-3'>
        <div className='grid gap-2' data-un-count={been}>
          <p className='grid grid-cols-[minmax(0,1fr)_auto] gap-2 text-sm'>
            <span>UN member states</span>
            <span className='font-semibold'>
              {been} of {total}
            </span>
          </p>
          <span aria-hidden='true' className='grid h-1.5 overflow-hidden rounded-full bg-poster-brown/15'>
            <span className='block h-full rounded-full bg-poster-red/80' style={{ width: `${share}%` }} />
          </span>
          <p className='text-xs leading-relaxed'>
            The UN’s 193 countries, the usual way to count. The UK’s nations count as the UK and the Canaries as Spain; territories such as
            Greenland, and places outside the UN such as Taiwan, count for none.
          </p>
        </div>
        {toGo.length ? (
          <>
            <button type='button' aria-expanded={showToGo} aria-controls={listId} onClick={() => setShowToGo((now) => !now)} className={LINK}>
              {showToGo ? 'Hide the ones to go' : `Show the ${toGo.length} to go`}
            </button>
            <ul id={listId} hidden={!showToGo} aria-label='UN member states to go' className='grid grid-cols-2 gap-x-3 gap-y-1.5 text-sm'>
              {toGo.map((country) => (
                <li key={country.code} data-un-to-go={country.code}>
                  {onOpenCountry ? (
                    <button type='button' onClick={() => onOpenCountry(country.code)} className='text-left underline-offset-2 hover:underline'>
                      {country.name}
                    </button>
                  ) : (
                    country.name
                  )}
                </li>
              ))}
            </ul>
          </>
        ) : (
          <p className='text-sm font-semibold'>Every one of them!</p>
        )}
      </div>
      {capitals ? (
        <div className='grid gap-3 border-t border-dashed border-poster-brown/40 pt-4' data-capital-count={capitals.un}>
          <div className='grid gap-2'>
            <p className='grid grid-cols-[minmax(0,1fr)_auto] gap-2 text-sm'>
              <span>Capital cities</span>
              <span className='font-semibold'>
                {capitals.un} of {capitals.unTotal}
              </span>
            </p>
            <span aria-hidden='true' className='grid h-1.5 overflow-hidden rounded-full bg-poster-brown/15'>
              <span className='block h-full rounded-full bg-poster-red/80' style={{ width: `${Math.round((capitals.un / capitals.unTotal) * 100)}%` }} />
            </span>
            <p className='text-xs leading-relaxed' data-capitals-more={capitals.more}>
              The UN members’ capitals
              {capitals.more ? `, and ${capitals.more} more: territories’ capitals, the UK nations’ and countries’ other capitals` : ''}.
            </p>
          </div>
          {onOpenCapitals ? (
            <button type='button' onClick={onOpenCapitals} className={LINK} data-open-capitals>
              Open the capitals checklist
            </button>
          ) : null}
          {capitalsToGo.length ? (
            <>
              <button
                type='button'
                aria-expanded={showCapitalsToGo}
                aria-controls={capitalListId}
                onClick={() => setShowCapitalsToGo((now) => !now)}
                className={LINK}
              >
                {showCapitalsToGo ? 'Hide the capitals to go' : `Show the ${capitalsToGo.length} capitals to go`}
              </button>
              <ul id={capitalListId} hidden={!showCapitalsToGo} aria-label='Capitals to go' className='grid grid-cols-2 gap-x-3 gap-y-1.5 text-sm'>
                {capitalsToGo.map((capital) => (
                  <li key={capital.key} data-capital-to-go={capital.key}>
                    {onOpenCountry ? (
                      <button
                        type='button'
                        onClick={() => onOpenCountry(capitalPlace(capital, splitUk))}
                        className='text-left underline-offset-2 hover:underline'
                      >
                        {capital.name}
                        <span className='sr-only'>, {countryName(capitalPlace(capital, splitUk))}</span>
                      </button>
                    ) : (
                      capital.name
                    )}
                  </li>
                ))}
              </ul>
            </>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}

export default CollectorCounts;
