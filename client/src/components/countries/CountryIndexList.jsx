import React from 'react';
// Utils
import { guideCountWords } from '@/utils/countries/countriesIndexWords';
// Components
import LinedKicker from '@/components/common/LinedKicker';
import CountryIndexCard from './CountryIndexCard';

// The guides by continent (continents A–Z, countries in the order given within each; 19 Dec 2026,
// the user's wish: "match the cool new style"): each continent a section headed on the page's
// ground, its count of guides between gold lines over its name (`title`, from the continent's
// name: a continent's page's own heading, "Countries in Europe", 26 Dec 2026), then a card per
// guide, two to a row from md
const asIs = (continent) => continent;
function CountryIndexList({ pages, title = asIs }) {
  const continents = [...new Set(pages.map((page) => page.continent))].sort((a, b) => a.localeCompare(b));

  return continents.map((continent) => {
    const id = `countries-${continent.toLowerCase().replace(/[^a-z]+/g, '-')}`;
    const guides = pages.filter((page) => page.continent === continent);
    return (
      <section key={continent} aria-labelledby={id} data-countries-continent={continent} className='grid content-start gap-5'>
        <header className='ground-inset grid justify-items-center gap-2 text-center text-ground-ink'>
          <LinedKicker size='small'>{guideCountWords(guides.length)}</LinedKicker>
          <h2 id={id} className='text-3xl font-bold uppercase leading-tight tracking-wide text-ground-title sm:text-4xl'>
            {title(continent)}
          </h2>
        </header>
        <ul className='grid gap-4 md:grid-cols-2'>
          {guides.map((page) => (
            <CountryIndexCard key={page.slug} page={page} />
          ))}
        </ul>
      </section>
    );
  });
}

export default CountryIndexList;
