import React from 'react';
// Components
import AppLink from './AppLink';

/**
 * A page's closing call to action (Pricing, About, the country guides and month pages): the
 * heading and a line on the left, the button on the right from lg, centred below it. One box
 * (3 Dec 2026, the user's wish: a ruled box inside the card's own looked like a box in a box):
 * the card's, or none where it already sits on one (`framed={false}`, About's How it works).
 * `link` is the AppLink's own props (to, label, description); `secondLink` the same for a
 * quieter second button beside it (the FAQ's "Compare the plans").
 */
function CallToAction({ headingId, title, text, link, secondLink, framed = true }) {
  return (
    <section
      aria-labelledby={headingId}
      data-call-to-action=''
      className={`grid w-full items-center justify-items-center gap-6 text-center lg:grid-cols-[minmax(0,1fr)_auto] lg:justify-items-start lg:gap-x-12 lg:text-left ${
        framed ? 'ticket-edge overflow-hidden rounded-lg bg-paper-cream px-6 py-10 text-colour4 sm:px-12 sm:py-12' : 'px-6 py-12 sm:px-12 sm:py-16'
      }`}
    >
      <div className='grid gap-y-4'>
        <h2 id={headingId} className='font-travel text-3xl uppercase leading-tight tracking-wide text-colour6 sm:text-4xl'>
          {title}
        </h2>
        <p className='max-w-prose leading-relaxed'>{text}</p>
      </div>
      {secondLink ? (
        <div className='grid w-full gap-3 sm:w-auto sm:grid-cols-2 lg:justify-self-end'>
          <AppLink {...link} className='btn-poster' />
          <AppLink {...secondLink} className='btn-paper' />
        </div>
      ) : (
        <AppLink {...link} className='btn-poster lg:justify-self-end' />
      )}
    </section>
  );
}

export default CallToAction;
