import React from 'react';
// Components
import AppLink from './AppLink';

// How wide its photo is drawn: on the left from lg, across the top before
const PICTURE_SIZES = '(min-width: 1024px) 480px, 100vw';

/**
 * A page's closing call to action (Pricing, About, the country guides and month pages, the FAQ):
 * the heading and a line on the left, the button on the right from lg, centred below it. One box
 * (3 Dec 2026, the user's wish: a ruled box inside the card's own looked like a box in a box):
 * the card's, or none where it already sits on one (`framed={false}`, About's How it works).
 * `link` is the AppLink's own props (to, label, description); `secondLink` the same for a
 * quieter second button beside it (the FAQ's "Compare the plans").
 * `picture` (`{ avif, webp, src }`, srcsets: the FAQ's, 17 Dec 2026, the user's design) is a
 * decorative photo on the card's left from lg, across its top before, fading into the card; and
 * `ornament` something drawn at its right from lg (the FAQ's compass rose), the buttons then under
 * the words.
 * `pictureAt` 'right' puts the photo on the card's right from lg instead, fading into it leftwards
 * (the Pricing page's, 19 Dec 2026, the user's design), the words and button on its left.
 * `centred` keeps the words and the button in the middle at every width (About's, 17 Dec 2026, the
 * user's design), with `art` drawn along its bottom left and the `ornament` at its right, both
 * from lg, out of the way of the words.
 */
function CallToAction({ headingId, title, text, link, secondLink, framed = true, picture = null, pictureAt = 'left', ornament = null, centred = false, art = null }) {
  const pictureRight = pictureAt === 'right';
  // With an ornament, the buttons go under the words and the ornament beside them both
  const besideWords = centred ? '' : ornament ? 'lg:col-start-1 lg:justify-self-start' : 'lg:justify-self-end';
  const layout = centred
    ? `justify-items-center text-center ${art || ornament ? 'relative isolate lg:px-[22%]' : ''}`
    : 'items-center justify-items-center text-center lg:grid-cols-[minmax(0,1fr)_auto] lg:justify-items-start lg:gap-x-12 lg:text-left';
  return (
    <section
      aria-labelledby={headingId}
      data-call-to-action=''
      className={`grid w-full gap-6 ${layout} ${
        framed ? 'ticket-edge overflow-hidden rounded-lg bg-paper-cream px-6 py-10 text-colour4 sm:px-12 sm:py-12' : 'px-6 py-12 sm:px-12 sm:py-16'
      } ${picture ? `relative isolate pt-44 sm:pt-52 lg:pt-12 ${pictureRight ? 'lg:pr-[40%]' : 'lg:pl-[40%]'}` : ''}`}
    >
      {art ? (
        <div aria-hidden='true' data-call-to-action-art='' className='pointer-events-none absolute bottom-0 left-0 -z-10 hidden w-[22%] lg:block'>
          {art}
        </div>
      ) : null}
      {picture ? (
        // Placed out of the grid, so it takes none of its cells
        <picture
          aria-hidden='true'
          data-call-to-action-picture={pictureAt}
          className={`absolute inset-x-0 top-0 -z-10 block h-40 [mask-image:linear-gradient(to_bottom,black_55%,transparent)] sm:h-48 lg:inset-y-0 lg:h-full lg:w-[38%] ${
            pictureRight ? 'lg:left-auto lg:[mask-image:linear-gradient(to_left,black_50%,transparent)]' : 'lg:right-auto lg:[mask-image:linear-gradient(to_right,black_50%,transparent)]'
          }`}
        >
          <source type='image/avif' srcSet={picture.avif} sizes={PICTURE_SIZES} />
          <img src={picture.src} srcSet={picture.webp} sizes={PICTURE_SIZES} alt='' loading='lazy' decoding='async' className='block size-full object-cover' />
        </picture>
      ) : null}
      <div className='grid gap-y-4'>
        <h2 id={headingId} className='font-travel text-3xl uppercase leading-tight tracking-wide text-colour6 sm:text-4xl'>
          {title}
        </h2>
        <p className={`max-w-prose leading-relaxed ${centred ? 'justify-self-center' : ''}`}>{text}</p>
      </div>
      {secondLink ? (
        <div className={`grid w-full gap-3 sm:w-auto sm:grid-cols-2 ${besideWords}`}>
          <AppLink {...link} className='btn-poster' />
          <AppLink {...secondLink} className='btn-paper' />
        </div>
      ) : (
        <AppLink {...link} className={`btn-poster ${besideWords}`} />
      )}
      {ornament ? (
        <div
          className={
            centred
              ? 'pointer-events-none absolute right-[3%] top-1/2 -z-10 hidden w-[18%] -translate-y-1/2 lg:block'
              : 'hidden lg:col-start-2 lg:row-span-2 lg:row-start-1 lg:block lg:self-center'
          }
        >
          {ornament}
        </div>
      ) : null}
    </section>
  );
}

export default CallToAction;
