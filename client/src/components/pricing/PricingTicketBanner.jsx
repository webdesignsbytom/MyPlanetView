import React from 'react';

/**
 * A Pricing banner laid out as Vs mode's card (components/challenges/VsModeCard.jsx; 19 Dec 2026,
 * the user's wish: "these stamps need to be inside the container and the design should have dashed
 * lines like this example"): a navy card (cream in dark mode), its `kicker` and h2 (`title`,
 * `titleId`), a dashed line under them running across to the stamp's part, then its words
 * (`children`); the `stamp` whole in its own part on the right, a dashed line down the card
 * between them. On a phone the stamp is under the words, a dashed line across between them.
 * Anything else given (a data-* mark) goes on the section.
 */
function PricingTicketBanner({ titleId, kicker, title, stamp, children, ...rest }) {
  return (
    <section aria-labelledby={titleId} className='atlas-card grid overflow-hidden sm:grid-cols-[minmax(0,1fr)_17rem]' {...rest}>
      <div className='grid content-start'>
        <div className='grid justify-items-start gap-4 px-6 pb-5 pt-8 sm:px-10 sm:pt-10'>
          <p className='text-2xs uppercase tracking-xl text-atlas-gold'>{kicker}</p>
          <h2 id={titleId} className='text-3xl font-bold uppercase leading-tight tracking-wide text-atlas-title sm:text-4xl'>
            {title}
          </h2>
        </div>
        {/* Under the title, across to the line down the card */}
        <span aria-hidden='true' data-pricing-line='across' className='border-t-2 border-dashed border-atlas-gold-muted' />
        <div className='grid justify-items-start gap-4 px-6 pb-8 pt-5 sm:px-10 sm:pb-10'>{children}</div>
      </div>
      {/* The stamp's own part: the line down the card on its left (across, above it, on a phone) */}
      <div data-pricing-line='down' className='grid place-items-center border-t-2 border-dashed border-atlas-gold-muted px-6 py-8 sm:border-l-2 sm:border-t-0 sm:px-10'>
        {stamp}
      </div>
    </section>
  );
}

export default PricingTicketBanner;
