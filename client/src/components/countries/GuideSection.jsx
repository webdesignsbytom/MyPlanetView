import React from 'react';
// Components
import GoldSwash from '@/components/common/GoldSwash';

// A part's subheadings (h3), on the page's ground
export const GUIDE_SUBHEADING = 'text-2xl font-bold leading-tight text-ground-title sm:text-[1.7rem]';

/**
 * A part of a country guide (19 Dec 2026, the guides' new look, the user's wish: "lots of text just
 * laid out on the page"), drawn straight on the page's ground as About's parts (AboutColumns): its
 * `kicker` with a gold line after it, its h2 (`title`, `id`) in large capitals and a gold swash,
 * then its words (`children`). `columns` puts the heading on the left and the words on the right
 * from lg, a fine gold line between them (the overview); else the words under the heading, the
 * whole width, `gap` apart (a Tailwind gap class). With `columns`, `aside` goes in the heading's
 * column (the overview's country stamp; 19 Dec 2026, the user's wish: the room under the heading
 * was empty): beside the heading below lg, in the middle of the room under it from lg; with
 * `asideUnder`, under the heading below lg too (the daily landmark's photo, too wide to sit beside
 * a heading on a phone, and first there before the words: 21 Dec 2026, the user's wish).
 */
function GuideSection({ id, kicker, title, columns = false, aside = null, asideUnder = false, gap = 'gap-10', className = '', children, ...rest }) {
  // Its heading and words in from the page's edge as a card's words are, below lg (ground-inset;
  // 19 Dec 2026, the user's wish): the heading, or with an aside the heading and aside together,
  // and the overview's words; a part's own text blocks take it themselves, never its cards
  const heading = (
    <header className={`grid content-start justify-items-start gap-3 ${aside ? '' : 'ground-inset'}`}>
      <p className='guide-muted grid grid-cols-[auto_minmax(2rem,4rem)] items-center gap-3 text-sm uppercase tracking-xl'>
        <span>{kicker}</span>
        <span aria-hidden='true' className='h-0.5 bg-ground-gold' />
      </p>
      <h2 id={id} className='text-3xl font-bold uppercase leading-tight tracking-wide text-ground-title sm:text-4xl'>
        {title}
      </h2>
      <GoldSwash className='h-3 w-40 text-ground-gold' />
    </header>
  );
  if (columns) {
    return (
      <section
        aria-labelledby={id}
        className={`guide-paper grid gap-6 lg:grid-cols-[minmax(0,0.75fr)_1px_minmax(0,1.25fr)] lg:gap-x-12 ${className}`}
        {...rest}
      >
        {aside ? (
          <div
            className={`ground-inset grid gap-6 lg:grid-rows-[auto_minmax(0,1fr)] ${asideUnder ? '' : 'grid-cols-[minmax(0,1fr)_auto] items-center lg:grid-cols-1 lg:items-stretch'}`}
            data-aside-under={asideUnder ? '' : undefined}
          >
            {heading}
            <div className='grid place-items-center' data-guide-aside=''>
              {aside}
            </div>
          </div>
        ) : (
          heading
        )}
        <span aria-hidden='true' className='hidden bg-ground-gold lg:block' />
        <div className='ground-inset grid min-w-0 content-start gap-5'>{children}</div>
      </section>
    );
  }
  return (
    <section aria-labelledby={id} className={`guide-paper grid ${gap} ${className}`} {...rest}>
      {heading}
      {children}
    </section>
  );
}

/**
 * Between a guide's parts (19 Dec 2026, the user's report: the parts ran together and it wasn't
 * clear where a new one started): gold lines fading out either side of a compass star, in the
 * ground's gold. Decorative.
 */
export function GuideDivider() {
  return (
    <div aria-hidden='true' className='grid grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3 text-ground-gold' data-guide-divider=''>
      <span className='h-px bg-linear-to-r from-transparent to-ground-gold' />
      <svg viewBox='-8 -8 16 16' focusable='false' className='size-6'>
        {/* The four diagonal points, smaller and paler, behind the four cardinal ones (CompassRule's) */}
        <path d='M 4.2 -4.2 L 1 0 L 4.2 4.2 L 0 1 L -4.2 4.2 L -1 0 L -4.2 -4.2 L 0 -1 Z' fill='currentColor' opacity='0.6' />
        <path d='M 0 -8 L 1.6 -1.6 L 8 0 L 1.6 1.6 L 0 8 L -1.6 1.6 L -8 0 L -1.6 -1.6 Z' fill='currentColor' />
      </svg>
      <span className='h-px bg-linear-to-l from-transparent to-ground-gold' />
    </div>
  );
}

export default GuideSection;
