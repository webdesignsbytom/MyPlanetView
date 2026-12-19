import React from 'react';

/**
 * A heading between the Pricing page's cards, drawn on the page itself (19 Dec 2026, the user's
 * design: "—— Compare Plans at a Glance ——"): the h2 (`title`, `id`) between two gold lines in the
 * ground's colours (short ones on a phone, so the words keep the room), and an optional line under it (`intro`).
 */
function PricingHeading({ id, title, intro = null }) {
  return (
    <header className='pricing-paper ground-inset grid justify-items-center gap-3 text-center'>
      <h2
        id={id}
        className='grid w-full grid-cols-[1.25rem_auto_1.25rem] items-center justify-center gap-3 text-3xl font-bold leading-tight text-ground-title sm:grid-cols-[minmax(1rem,4.5rem)_auto_minmax(1rem,4.5rem)] sm:gap-4 sm:text-4xl'
      >
        <span aria-hidden='true' className='h-0.5 bg-ground-gold' />
        <span>{title}</span>
        <span aria-hidden='true' className='h-0.5 bg-ground-gold' />
      </h2>
      {intro ? <p className='pricing-muted max-w-2xl text-lg leading-relaxed'>{intro}</p> : null}
    </header>
  );
}

export default PricingHeading;
