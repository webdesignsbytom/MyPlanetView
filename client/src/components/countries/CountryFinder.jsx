import React, { useDeferredValue, useMemo, useState, useSyncExternalStore } from 'react';
// Utils
import { findCountries, lettersIn, shownWords } from '@/utils/countries/countryFinder';
// Components
import PaperCard from '@/components/common/PaperCard';
import CountryFinderForm from './CountryFinderForm';
import CountryIndexList from './CountryIndexList';

const never = () => () => {};
const thisMonth = () => new Date().getMonth();
const notYet = () => null;

/**
 * The guides on /countries with a way to find one (3 Dec 2026, the user's wish): a search by
 * name, the first letter A–Z, and when to go (good or at their best this month). Every filter
 * starts off, so the pre-rendered page lists every guide; the month is read only once the page
 * has hydrated (null at build and in the first render). `children` go between the finder and
 * the guides (the page's "Month by month").
 */
function CountryFinder({ pages, children }) {
  const [query, setQuery] = useState('');
  const [letter, setLetter] = useState('');
  const [when, setWhen] = useState('any');
  const month = useSyncExternalStore(never, thisMonth, notYet);
  // Typing stays quick; the cards catch up
  const typed = useDeferredValue(query);

  const shown = useMemo(() => findCountries(pages, { query: typed, letter, when, month }), [pages, typed, letter, when, month]);
  // The letters left once the search and the month have had their say
  const letters = useMemo(() => lettersIn(findCountries(pages, { query: typed, when, month })), [pages, typed, when, month]);
  const filtered = Boolean(query.trim() || letter || when !== 'any');

  const clear = () => {
    setQuery('');
    setLetter('');
    setWhen('any');
  };

  if (!pages.length) return null;

  return (
    <>
      <PaperCard title='Find a country' titleId='countries-find-heading' data-country-finder=''>
        <CountryFinderForm
          query={query}
          onQuery={setQuery}
          letter={letter}
          onLetter={setLetter}
          letters={letters}
          when={when}
          onWhen={setWhen}
          month={month}
          count={shownWords(shown.length, pages.length)}
          onClear={filtered ? clear : null}
        />
      </PaperCard>
      {children}
      {shown.length ? (
        <CountryIndexList pages={shown} />
      ) : (
        <PaperCard data-country-finder-empty=''>
          <p className='text-center'>No guide matches all of that. Try fewer letters, another letter or any month.</p>
        </PaperCard>
      )}
    </>
  );
}

export default CountryFinder;
