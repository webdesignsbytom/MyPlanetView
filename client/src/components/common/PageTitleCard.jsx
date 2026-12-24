import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import RubberStamp from './RubberStamp';
import GoldSwash from './GoldSwash';
import { useAtlasLook } from '@/components/site/siteLook';

/**
 * A page's title in the boarding pass's style: on aged parchment, the kicker
 * "My Planet View · <page>" in brown travel caps, the page's one h1 in the travel face
 * (poster red with a black outline, tilted a degree), an optional subtitle, and an
 * optional rubber stamp beside it.
 * On its own it's a whole card (ticket-edge); with `embedded` it's the header strip of
 * a PaperCard, above a dashed perforation. `headingRef` / `headingProps` reach the h1.
 * On a page in the atlas look (SitePage) it's the atlas look's title, as the boarding pass's
 * header: centred, the page's name between gold lines, the h1 in capitals over a gold swash
 * (GoldSwash, 17 Dec 2026, the user's wish: About's curved underline on every page's title), the
 * subtitle in italics; on the page itself (no card) in the ground's colours (navy on light mode's
 * paper, cream and gold on dark mode's leather), or at the top of its card when `embedded`, in
 * the card's. The stamp is the poster look's alone.
 */
// Its colours: the page's ground's, or its card's
const TONES = {
  ground: {
    kicker: 'text-ground-ink',
    line: 'bg-ground-gold',
    title: 'text-ground-title [text-shadow:var(--ground-title-shadow)]',
    swash: 'text-ground-gold',
    words: 'text-ground-ink',
  },
  card: {
    kicker: 'text-atlas-gold',
    line: 'bg-atlas-gold',
    title: 'text-atlas-title [text-shadow:var(--set-title-shadow)]',
    swash: 'text-atlas-gold',
    words: '',
  },
};

function PageTitleCard({
  page,
  title,
  headingId,
  headingRef,
  headingProps = {},
  subtitle,
  subtitleId,
  stamp,
  embedded = false,
  children,
}) {
  const atlas = useAtlasLook();
  if (atlas) {
    const tone = embedded ? TONES.card : TONES.ground;
    return (
      <header
        data-atlas-title=''
        className={`grid justify-items-center gap-3 text-center ${tone.words} ${embedded ? 'px-6 pb-2 pt-8 sm:px-10' : 'ground-inset pb-2 pt-2 sm:pt-4'}`}
      >
        {/* The gold lines either side from sm: a phone has room for the words alone */}
        <p className={`grid items-center gap-3 text-2xs uppercase tracking-wider sm:grid-cols-[2.5rem_auto_2.5rem] sm:tracking-xl ${tone.kicker}`}>
          <span aria-hidden='true' className={`hidden h-px sm:block ${tone.line}`} />
          <span>
            {CompanyName} · {page}
          </span>
          <span aria-hidden='true' className={`hidden h-px sm:block ${tone.line}`} />
        </p>
        {/* One size smaller below 360px (24 Dec 2026, the user's wish): at 320 "Dashboard" and
            "Polarsteps" ran past the screen; back to text-4xl as soon as the longest word fits */}
        <h1
          id={headingId}
          ref={headingRef}
          className={`text-balance text-3xl font-bold uppercase leading-none tracking-wider focus:outline-none min-[360px]:text-4xl sm:text-5xl ${tone.title}`}
          {...headingProps}
        >
          {title}
        </h1>
        <GoldSwash className={`h-4 w-48 sm:w-64 ${tone.swash}`} />
        {subtitle ? (
          <p id={subtitleId} className='max-w-2xl text-balance text-lg italic leading-snug'>
            {subtitle}
          </p>
        ) : null}
        {children}
      </header>
    );
  }
  return (
    <header
      className={`paper-aged grid items-center gap-x-6 gap-y-3 px-6 py-6 text-poster-ink sm:px-8 ${
        embedded ? 'border-b-2 border-dashed border-poster-brown' : 'ticket-edge rounded-lg'
      } ${stamp ? 'sm:grid-cols-[minmax(0,1fr)_auto]' : ''}`}
    >
      <div className='grid min-w-0 gap-2'>
        <p className='font-travel text-sm uppercase tracking-xl text-poster-brown'>
          {CompanyName} · {page}
        </p>
        <h1
          id={headingId}
          ref={headingRef}
          className='-rotate-1 font-travel text-4xl uppercase leading-none text-poster-red text-stroke-poster focus:outline-none sm:text-5xl'
          {...headingProps}
        >
          {title}
        </h1>
        {subtitle ? (
          <p id={subtitleId} className='max-w-3xl text-sm leading-relaxed sm:text-base'>
            {subtitle}
          </p>
        ) : null}
        {children}
      </div>
      {stamp ? <RubberStamp lines={stamp} className='hidden sm:grid' /> : null}
    </header>
  );
}

export default PageTitleCard;
