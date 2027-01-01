import React from 'react';
// Icons
import { FaCoins, FaComments, FaHandshake, FaTshirt, FaUtensils } from 'react-icons/fa';
import { FiCheck } from 'react-icons/fi';
// Components
import GuideSection, { GUIDE_SUBHEADING } from './GuideSection';

// Greetings, tipping and what to wear, each with its icon
const CUSTOMS = [
  { key: 'greetings', title: 'Greetings', Icon: FaHandshake },
  { key: 'tipping', title: 'Tipping', Icon: FaCoins },
  { key: 'dress', title: 'What to wear', Icon: FaTshirt },
];

/**
 * Culture and customs (19 Dec 2026, the guides' new look), on the page's ground: greetings,
 * tipping and what to wear side by side, each with its icon in a gold ring, then the etiquette
 * with burgundy ticks; what to eat on a navy card, as a menu (each dish's name, a dotted leader
 * and a star); and a few phrases as a phrase book
 * ruled in gold (a table: the phrase, how to say it, what it means; the middle column only when
 * the content gives pronunciations), its rows a size under the page's words (20 Dec 2026, the
 * user's wish: one size smaller, so the three columns fit a phone better). A guide with no
 * phrases two sources back (28 Dec 2026, the line-by-line fact checks) has no phrase book at all,
 * never a heading over an empty table.
 */
function CountryCulture({ culture, named = null }) {
  const { etiquette, food, phrases } = culture;
  const hasPhrases = phrases.items.length > 0;
  const hasSay = phrases.items.some((item) => item.say);

  return (
    <GuideSection
      id='country-culture-heading'
      kicker={named ? `Local life in ${named}` : 'Local life'}
      title='Culture and customs'
      gap='gap-12'
    >
      <div className='ground-inset grid gap-x-10 gap-y-8 lg:grid-cols-3'>
        {CUSTOMS.map((custom) => {
          const { key, title, Icon } = custom;
          return (
            <section key={key} aria-labelledby={`country-${key}-heading`} className='grid content-start gap-3'>
              <h3 id={`country-${key}-heading`} className={`grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4 ${GUIDE_SUBHEADING}`}>
                <span aria-hidden='true' className='guide-ring grid size-12 place-items-center rounded-full text-lg'>
                  <Icon />
                </span>
                {title}
              </h3>
              <p className='text-lg leading-relaxed'>{culture[key]}</p>
            </section>
          );
        })}
      </div>

      <section aria-labelledby='country-etiquette-heading' className='guide-subsection ground-inset grid gap-5'>
        <h3 id='country-etiquette-heading' className={GUIDE_SUBHEADING}>
          Etiquette
        </h3>
        <ul className='grid gap-x-12 gap-y-4 text-lg leading-relaxed lg:grid-cols-2'>
          {etiquette.map((line) => (
            <li key={line} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-x-3'>
              <FiCheck aria-hidden='true' className='guide-tick translate-y-1 text-xl' strokeWidth={3} />
              <span>{line}</span>
            </li>
          ))}
        </ul>
      </section>

      {/* What to eat, as a menu on a navy card */}
      <section aria-labelledby='country-food-heading' className='guide-card grid gap-6 px-6 py-8 sm:px-10 sm:py-10' data-guide-menu=''>
        <header className='grid justify-items-center gap-2 text-center'>
          <span aria-hidden='true' className='guide-card-gold text-2xl'>
            <FaUtensils />
          </span>
          <h3 id='country-food-heading' className='text-2xl font-bold uppercase tracking-wide sm:text-3xl'>
            What to eat
          </h3>
          <span aria-hidden='true' className='guide-card-gold grid w-48 grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-2 text-xs'>
            <span className='h-px bg-current' />
            ✦
            <span className='h-px bg-current' />
          </span>
        </header>
        {/* Each dish as a menu's line: its name, a dotted leader and a gold star, then what it is;
            on a phone a dashed line between dishes (20 Dec 2026, the user's wish: it was a wall of
            words there) */}
        <dl className='grid gap-y-5 md:grid-cols-2 md:gap-x-12 md:gap-y-7 xl:grid-cols-3'>
          {food.map((dish) => (
            <div
              key={dish.name}
              className='guide-card-rule grid content-start gap-2 border-t border-dashed pt-5 first:border-t-0 first:pt-0 md:border-t-0 md:pt-0'
              data-guide-dish=''
            >
              <dt className='grid grid-cols-[minmax(0,max-content)_minmax(1.5rem,1fr)_auto] items-end gap-2'>
                <span className='guide-card-gold text-lg font-bold leading-tight'>{dish.name}</span>
                <span aria-hidden='true' className='guide-card-gold mb-1.5 border-b-2 border-dotted border-current opacity-50' data-dish-leader='' />
                {/* Drawn by CSS, so the term's words are the dish's name alone */}
                <span aria-hidden='true' className="guide-card-gold mb-0.5 text-xs before:content-['✦']" data-dish-star='' />
              </dt>
              <dd className='leading-relaxed opacity-90'>{dish.text}</dd>
            </div>
          ))}
        </dl>
      </section>

      {hasPhrases ? (
        <section aria-labelledby='country-phrases-heading' className='guide-subsection ground-inset grid gap-5'>
          <h3 id='country-phrases-heading' className={`grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4 ${GUIDE_SUBHEADING}`}>
            <span aria-hidden='true' className='guide-ring grid size-12 place-items-center rounded-full text-lg'>
              <FaComments />
            </span>
            A few words of {phrases.language}
          </h3>
          {phrases.intro ? <p className='max-w-3xl text-lg leading-relaxed'>{phrases.intro}</p> : null}
          <table className='guide-phrases w-full text-left'>
            <thead className='guide-muted text-sm uppercase tracking-xl'>
              <tr>
                <th scope='col' className='py-3 pr-4 font-normal'>
                  {hasSay ? 'Phrase' : 'Word'}
                </th>
                {hasSay ? (
                  <th scope='col' className='py-3 pr-4 font-normal'>
                    Say it
                  </th>
                ) : null}
                <th scope='col' className='py-3 font-normal'>
                  Meaning
                </th>
              </tr>
            </thead>
            <tbody className='text-base'>
              {phrases.items.map((item) => (
                <tr key={item.phrase} className='align-top'>
                  <th scope='row' className='py-3 pr-4 font-bold'>
                    {item.phrase}
                  </th>
                  {hasSay ? <td className='guide-muted py-3 pr-4 italic'>{item.say}</td> : null}
                  <td className='py-3'>{item.meaning}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      ) : null}
    </GuideSection>
  );
}

export default CountryCulture;
