import React, { useDeferredValue, useEffect, useMemo, useRef, useState, useSyncExternalStore } from 'react';
// Icons
import { FiCalendar, FiSearch } from 'react-icons/fi';
// Utils
import { findCountries, lettersIn, shownWords, toFindWords } from '@/utils/countries/countryFinder';
// Components
import PaperCard from '@/components/common/PaperCard';
import CountryFinderForm from './CountryFinderForm';
import CountryIndexList from './CountryIndexList';
// A part's heading: its icon on a gold rubber stamp, its title and a line under it
import FinderHeading from './StampHeading';

// Half circles punched where the perforation meets the card's edge, showing the page's ground
const NOTCH = 'absolute size-5 rounded-full border border-atlas-gold atlas-navy';

const never = () => () => {};
const thisMonth = () => new Date().getMonth();
const notYet = () => null;

/**
 * The guides on /travel and each continent's page with a way to find one (3 Dec 2026, the user's wish): a search by
 * name, the first letter A–Z, and when to go (good or at their best this month). Every filter
 * starts off, so the pre-rendered page lists every guide; the month is read only once the page
 * has hydrated (null at build and in the first render). One card with the month pages (19 Dec 2026,
 * the user's wish: "combine these two into one container and jazz up the style"): a ticket as the
 * page's others (`stub-ticket`, cream in dark mode), "Find a country" and its filters, then,
 * behind a dashed perforation punched at both ends, "Month by month" (`months`, the month pages'
 * links; none while no month page is published). `children` go between the card and the guides
 * (the months' key). A press on a letter (All too) takes the page down to the start of the guides
 * it leaves, the focus on their first heading (21 Dec 2026, the user's wish: on a phone the list
 * was far below the letters).
 * `listAll`: whether the guides show before any filter is set. On /travel they don't (26 Dec 2026,
 * the user's wish: the page shows its continents' cards instead, so no poster loads until a
 * search, a letter or a month finds some); on a continent's page they do, all of its own.
 * `listTitle` names the guides' heading for their continent (CountryIndexList).
 */
function CountryFinder({ pages, months = null, listAll = true, listTitle, children }) {
  const [query, setQuery] = useState('');
  const [letter, setLetter] = useState('');
  const [when, setWhen] = useState('any');
  const month = useSyncExternalStore(never, thisMonth, notYet);
  // Typing stays quick; the cards catch up
  const typed = useDeferredValue(query);

  // Counted, so the same letter pressed again still goes down; done once the list is drawn, as
  // the finder above it grows ("Clear the filters" appears)
  const resultsRef = useRef(null);
  const [letterPresses, setLetterPresses] = useState(0);
  const chooseLetter = (value) => {
    setLetter(value);
    setLetterPresses((n) => n + 1);
  };
  useEffect(() => {
    const results = resultsRef.current;
    if (!letterPresses || !results) return;
    const still = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
    results.scrollIntoView?.({ block: 'start', behavior: still ? 'auto' : 'smooth' });
    const start = results.querySelector('h2, [data-country-finder-empty] p');
    start?.setAttribute('tabindex', '-1');
    start?.focus({ preventScroll: true });
  }, [letterPresses]);

  const shown = useMemo(() => findCountries(pages, { query: typed, letter, when, month }), [pages, typed, letter, when, month]);
  // The letters left once the search and the month have had their say
  const letters = useMemo(() => lettersIn(findCountries(pages, { query: typed, when, month })), [pages, typed, when, month]);
  const filtered = Boolean(query.trim() || letter || when !== 'any');
  // The guides (and the months' key above them) only when there are some to show
  const listing = listAll || filtered;

  const clear = () => {
    setQuery('');
    setLetter('');
    setWhen('any');
  };

  if (!pages.length) return null;

  return (
    <>
      <section aria-labelledby='countries-find-heading' data-country-finder='' className='stub-ticket relative grid overflow-hidden'>
        <div className='grid gap-6 px-6 py-8 sm:px-10 sm:py-10'>
          <FinderHeading icon={FiSearch} id='countries-find-heading' title='Find a country' line='By its name, the month you travel or its first letter.' />
          <span aria-hidden='true' className='atlas-rule h-px' />
          <CountryFinderForm
            query={query}
            onQuery={setQuery}
            letter={letter}
            onLetter={chooseLetter}
            letters={letters}
            when={when}
            onWhen={setWhen}
            month={month}
            count={listing ? shownWords(shown.length, pages.length) : toFindWords(pages.length)}
            onClear={filtered ? clear : null}
          />
        </div>
        {months ? (
          <div className='stub-ticket-stub relative grid gap-5 border-t-2 border-dashed px-6 py-8 sm:px-10' data-country-finder-months=''>
            <span aria-hidden='true' className={`${NOTCH} -left-2.5 -top-2.5`} />
            <span aria-hidden='true' className={`${NOTCH} -right-2.5 -top-2.5`} />
            <FinderHeading icon={FiCalendar} id='countries-months-heading' level={3} title='Month by month' />
            {months}
          </div>
        ) : null}
      </section>
      {listing ? children : null}
      {/* gap-12 as the page's own between its parts (CountriesIndexPage) */}
      {listing ? (
        <div ref={resultsRef} className='grid scroll-mt-6 gap-12' data-country-results=''>
          {shown.length ? (
            <CountryIndexList pages={shown} title={listTitle} />
          ) : (
            <PaperCard data-country-finder-empty=''>
              <p className='text-center'>No guide matches all of that. Try fewer letters, another letter or any month.</p>
            </PaperCard>
          )}
        </div>
      ) : null}
    </>
  );
}

export default CountryFinder;
