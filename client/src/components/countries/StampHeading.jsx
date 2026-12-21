import React from 'react';

/**
 * A ticket part's heading on the country guides' pages (`stub-ticket`): its icon on a tilted gold
 * rubber stamp, its title in capitals beside it, the stamp and the words centred on each other.
 * `kicker` small gold capitals over the title, `line` a sentence under it. The index's finder and
 * months key, and a guide's "Month by month" (21 Dec 2026, the user's report: its ring and title
 * didn't line up, and the card wasn't the site's ticket).
 */
function StampHeading({ icon, id, level = 2, title, kicker = null, line = null, ...rest }) {
  const Icon = icon;
  const Heading = `h${level}`;
  return (
    <header className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-4' {...rest}>
      <span
        aria-hidden='true'
        className='grid size-12 -rotate-12 place-items-center rounded-full border-4 border-double border-atlas-gold text-lg text-atlas-gold sm:size-14 sm:text-xl'
        data-heading-stamp=''
      >
        <Icon />
      </span>
      <div className='grid gap-1'>
        {kicker ? <p className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>{kicker}</p> : null}
        <Heading id={id} className='text-2xl font-bold uppercase leading-tight tracking-wide sm:text-3xl'>
          {title}
        </Heading>
        {line ? <p className='text-sm leading-relaxed opacity-85'>{line}</p> : null}
      </div>
    </header>
  );
}

export default StampHeading;
