import React from 'react';
// Components
import GoldSwash from '@/components/common/GoldSwash';

/**
 * A part of the About page drawn straight on the paper, as the user's design's privacy part
 * (17 Dec 2026): its `kicker` with a gold line after it, the h2 (`title`, `id`) in large capitals
 * and a gold swash on the left, a fine gold line down the middle, and the part's words on the
 * right (`children`); stacked before lg. The story, privacy and who runs it.
 */
function AboutColumns({ id, kicker, title, children, ...rest }) {
  return (
    <section
      aria-labelledby={id}
      className='about-paper ground-inset grid gap-6 lg:grid-cols-[minmax(0,0.8fr)_1px_minmax(0,1.2fr)] lg:gap-x-12'
      {...rest}
    >
      <header className='grid content-start justify-items-start gap-3'>
        <p className='about-muted grid grid-cols-[auto_minmax(2rem,4rem)] items-center gap-3 text-sm uppercase tracking-xl'>
          <span>{kicker}</span>
          <span aria-hidden='true' className='h-0.5 bg-ground-gold' />
        </p>
        <h2 id={id} className='text-3xl font-bold uppercase leading-tight tracking-wide sm:text-4xl'>
          {title}
        </h2>
        <GoldSwash className='h-3 w-40 text-ground-gold' />
      </header>
      <span aria-hidden='true' className='hidden bg-ground-gold lg:block' />
      <div className='grid content-start gap-4 text-lg leading-relaxed'>{children}</div>
    </section>
  );
}

export default AboutColumns;
