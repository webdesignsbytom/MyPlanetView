import React from 'react';
// Utils
import { continentCards, guideCountWords } from '@/utils/countries/countriesIndexWords';
import { continentsOf } from '@/utils/countries/countryRoutes';
// Components
import AppLink from '@/components/common/AppLink';
import LinedKicker from '@/components/common/LinedKicker';
import ContinentShape from './ContinentShape';

/**
 * /travel's continents (26 Dec 2026, the user's wish: the page shows the continents, not every
 * guide, so a visitor loads the posters of only the one or two continents they open): a navy card
 * per continent with guides (`pages`, the index's rows), A–Z, its shape drawn from the map, its
 * name (a link to its page that covers the whole card) and its count of guides. Headed on the
 * page's ground as the guides' continents are. On a phone a row each, the shape beside the name;
 * from sm the shape over it, two to a row, four from lg. Pointed at, a card is a shade lighter,
 * never lifted (the user's choice for the challenges' tickets).
 */
function ContinentCards({ pages }) {
  const continents = continentsOf(pages);
  if (!continents.length) return null;

  return (
    <section aria-labelledby='travel-continents-heading' data-travel-continents='' className='grid content-start gap-6'>
      <header className='ground-inset grid justify-items-center gap-2 text-center text-ground-ink'>
        <LinedKicker size='small'>{continentCards.kicker}</LinedKicker>
        <h2 id='travel-continents-heading' className='text-3xl font-bold uppercase leading-tight tracking-wide text-ground-title sm:text-4xl'>
          {continentCards.title}
        </h2>
        <p className='max-w-2xl text-lg italic leading-relaxed text-ground-muted'>{continentCards.intro}</p>
      </header>
      <ul className='grid gap-4 sm:grid-cols-2 lg:grid-cols-4'>
        {continents.map((continent) => (
          <li
            key={continent.slug}
            data-continent-card={continent.slug}
            className='atlas-card relative grid grid-cols-[5.5rem_minmax(0,1fr)] items-center gap-4 p-4 transition-[filter] has-[a:hover]:brightness-[1.08] sm:grid-cols-1 sm:content-start sm:justify-items-center sm:p-5 sm:text-center'
          >
            <ContinentShape continent={continent.slug} className='block aspect-[4/3] w-full text-atlas-gold' />
            <div className='grid gap-0.5'>
              <p className='text-xl leading-tight sm:text-2xl'>
                <AppLink
                  to={continent.path}
                  label={continent.name}
                  className='font-bold uppercase tracking-wide text-atlas-title underline-offset-4 after:absolute after:inset-0 after:rounded-[inherit] hover:underline'
                />
              </p>
              <p className='text-sm font-semibold text-atlas-gold-muted'>{guideCountWords(continent.count)}</p>
            </div>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default ContinentCards;
