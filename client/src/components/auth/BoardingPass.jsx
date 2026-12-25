import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import BoardingPassStub from './BoardingPassStub';
import GoldSwash from '@/components/common/GoldSwash';

// A plane flying right, drawn in lines (the home page's features' plane, turned)
function PlaneIcon() {
  return (
    <svg viewBox='0 0 30 28' className='size-6 rotate-45' fill='none' stroke='currentColor' strokeWidth='1.4' strokeLinecap='round' strokeLinejoin='round'>
      <path d='M3 23l6-7-6-5 2-1 8 3L23 4q3-2 4 0 0 1-2 4l-8 8 2 9-2 1-4-8-7 6z' />
    </svg>
  );
}

// One end of the route: what it is (From, To) over where
function RouteEnd({ term, place }) {
  return (
    <dl className='grid justify-items-center gap-0.5'>
      <dt className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>{term}</dt>
      <dd className='text-base'>{place}</dd>
    </dl>
  );
}

/**
 * The sign-in pages' card in the atlas look (3 Dec 2026, the user's wish: the home page's style,
 * keeping the boarding pass they liked; the login page first): a gold-edged pass on the navy
 * page. Its header has the kicker between gold lines, the page's h1 in gold capitals, a gold
 * swash (GoldSwash, 17 Dec 2026, the user's wish: About's curved underline under every title),
 * the subtitle in italics and the route (From, a plane, To); then the form, whose fields
 * take the look (atlas-fields); and a perforated stub with a gold stamp and a barcode.
 * The same props as TravelTicket, the poster look's pass. `widthClassName` caps its width (the
 * sign-in pages' default); pass '' to fill. `headingLevel` 2 when the page has its own h1 (the
 * bucket list's "Add to the list", 16 Dec 2026, the user's wish: its form in the site's look).
 * `stub={false}` leaves the stub off, the pass all one column (the plan page after sign-up,
 * 25 Dec 2026, the user's wish: "dont include the right hand ticket thing here").
 */
export default function BoardingPass({
  kicker,
  title,
  headingId,
  subtitle,
  subtitleId,
  route,
  stub,
  stamp,
  widthClassName = 'lg:max-w-3xl',
  headingLevel = 1,
  children,
}) {
  const Heading = `h${headingLevel}`;
  const withStub = stub !== false;
  return (
    <article data-boarding-pass='' className={`atlas-card grid w-full overflow-hidden ${widthClassName} ${withStub ? 'sm:grid-cols-[minmax(0,1fr)_9.5rem]' : ''}`}>
      <div className='grid min-w-0'>
        <header className='grid justify-items-center gap-3 px-7 pb-6 pt-8 text-center'>
          {/* The gold lines either side from sm: a phone has room for the words alone */}
          <p className='grid items-center gap-3 text-2xs uppercase tracking-wider text-atlas-gold sm:grid-cols-[1.5rem_auto_1.5rem] sm:tracking-xl'>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
            <span>
              {CompanyName} · {kicker}
            </span>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
          </p>
          <Heading id={headingId} className='text-4xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] sm:text-5xl'>
            {title}
          </Heading>
          <GoldSwash className='h-4 w-48 text-atlas-gold sm:w-56' />
          {subtitle ? (
            <p id={subtitleId} className='max-w-md text-balance italic leading-snug'>
              {subtitle}
            </p>
          ) : null}
          {route ? (
            <div className='grid w-full max-w-md grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-start gap-3 pt-1'>
              <RouteEnd term='From' place={route.from} />
              <span aria-hidden='true' className='grid grid-cols-[1.5rem_auto_1.5rem] items-center gap-1.5 self-center text-atlas-gold'>
                <span className='border-t border-dashed border-atlas-gold-muted' />
                <PlaneIcon />
                <span className='border-t border-dashed border-atlas-gold-muted' />
              </span>
              <RouteEnd term='To' place={route.to} />
            </div>
          ) : null}
        </header>
        <span aria-hidden='true' className='atlas-rule mx-7 h-px' />
        <div className='atlas-fields grid px-7 pb-8 pt-6'>{children}</div>
      </div>
      {withStub ? <BoardingPassStub lines={stub} {...(stamp ? { stamp } : {})} /> : null}
    </article>
  );
}
