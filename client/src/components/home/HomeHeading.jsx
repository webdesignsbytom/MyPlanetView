import React from 'react';
// Components
import GoldSwash from '@/components/common/GoldSwash';

/**
 * A home page section's heading, drawn straight on the page as About's parts are: its `kicker` in
 * spaced capitals with a gold line after it, the h2 (`id`, `title`) in large capitals and the gold
 * swash under it, in the ground's colours (navy on the cream paper, cream on the navy).
 * `centred` puts it in the middle (the gallery's and the questions' headings). With no `kicker`,
 * only the title and its swash (who it's for, components/home/HomeAudience.jsx).
 */
function HomeHeading({ id, kicker = '', title, centred = false }) {
  return (
    <header className={`grid content-start gap-3 ${centred ? 'justify-items-center text-center' : 'justify-items-start'}`}>
      {kicker ? (
        <p className='grid grid-cols-[auto_minmax(2rem,4rem)] items-center gap-3 text-sm uppercase tracking-xl text-ground-muted'>
          <span>{kicker}</span>
          <span aria-hidden='true' className='h-0.5 bg-ground-gold' />
        </p>
      ) : null}
      <h2 id={id} className='text-balance text-3xl font-bold uppercase leading-tight tracking-wide text-ground-title sm:text-4xl'>
        {title}
      </h2>
      <GoldSwash className='h-3 w-40 text-ground-gold' />
    </header>
  );
}

export default HomeHeading;
