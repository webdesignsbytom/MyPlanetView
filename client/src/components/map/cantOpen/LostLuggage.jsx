import React from 'react';
import { Link } from 'react-router-dom';
// Constants
import { HOME_PAGE_URL, MAP_PAGE_URL } from '@/utils/constants/routes';
import { CompanyName } from '@/utils/constants/constants';

// What the server says when the map isn't there, or isn't yours to open (the same answer for both)
const NOT_FOUND = 'That map doesn’t exist, or it hasn’t been shared with you.';

// The tag's details, as an airline's bag tag prints them (decoration: the words say it)
const DETAILS = [
  ['Item', '1 map'],
  ['Flight', 'MPV 404'],
  ['Belt', 'Empty'],
];

// The tag's punched hole: a gold eyelet in the middle of the strip, the page showing through
function Eyelet() {
  return (
    <span className='grid size-8 place-items-center rounded-full bg-atlas-gold-muted shadow-[inset_0_0_0_1px_var(--atlas-gold)]'>
      <span className='size-3.5 rounded-full bg-atlas-night shadow-[inset_0_1px_2px_var(--atlas-shadow)]' />
    </span>
  );
}

/**
 * The map can't be opened because there's no such map, or not one you can open: not shared with
 * you, deleted, or an old link (the reason 'notFound', utils/map/mapErrorReason.js; 9 Dec 2026, the
 * user's wish: a look for each reason, the postcard tried first not liked): an airline's luggage
 * tag in the boarding pass's look, a gold eyelet in the middle of its end (no string: the user,
 * the same day, "it looks great without the string"), its destination "???" stamped "Unclaimed",
 * then the way to your own map under it (`ownMapLink`, as the plain card's), else the home page.
 * `message` is the server's own words (the plain card's), else ours.
 */
export default function LostLuggage({ message, ownMapLink = false }) {
  return (
    <div data-cant-open='notFound' className='grid w-full max-w-2xl justify-items-center gap-8 py-8'>
      <article data-luggage-tag='' className='atlas-card grid w-full overflow-hidden sm:grid-cols-[5.5rem_minmax(0,1fr)]'>
        {/* The tag's end, the eyelet in its middle: a strip along the top on phones */}
        <div aria-hidden='true' data-tag-end='' className='grid h-[5.5rem] place-items-center bg-atlas-raised sm:h-auto'>
          <Eyelet />
        </div>
        <div className='grid min-w-0 justify-items-center gap-4 border-t border-dashed border-atlas-gold-muted px-6 pb-8 pt-7 text-center sm:border-l sm:border-t-0 sm:px-8'>
          <p className='grid items-center gap-3 text-2xs uppercase tracking-wider text-atlas-gold sm:grid-cols-[1.5rem_auto_1.5rem] sm:tracking-xl'>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
            <span>{CompanyName} · Baggage tag</span>
            <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
          </p>
          <h1 className='text-4xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:0_2px_8px_var(--atlas-shadow)] sm:text-5xl'>
            Lost luggage
          </h1>
          <span aria-hidden='true' className='atlas-rule h-0.5 w-full max-w-sm' />
          <p data-cant-open-message='' className='max-w-md text-balance'>
            {message || NOT_FOUND}
          </p>
          <p className='text-atlas-muted'>It may have been deleted, or the link is an old one.</p>
          {/* The destination, as a bag tag prints it large, and the stamp beside it (under it on
              phones), never over it */}
          <div aria-hidden='true' className='grid w-full max-w-sm items-center justify-center justify-items-center gap-x-6 gap-y-3 rounded-lg border border-atlas-gold-muted bg-atlas-deep px-4 py-4 sm:grid-cols-[auto_auto]'>
            <span className='grid justify-items-center gap-1'>
              <span className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>Destination</span>
              <span className='pl-[0.2em] text-5xl font-bold leading-none tracking-[0.2em] text-atlas-gold'>???</span>
              <span className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>Unknown</span>
            </span>
            <span
              data-unclaimed-stamp=''
              className='-rotate-12 rounded-lg border-[5px] border-double border-atlas-alert px-2 py-0.5 text-lg font-bold uppercase tracking-widest text-atlas-alert opacity-90 motion-safe:animate-stamp-slam'
            >
              Unclaimed
            </span>
          </div>
          <dl aria-hidden='true' className='grid w-full max-w-sm grid-cols-3 gap-2'>
            {DETAILS.map(([term, value]) => (
              <div key={term} className='grid gap-0.5'>
                <dt className='text-2xs uppercase tracking-xl text-atlas-gold-muted'>{term}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
          <div aria-hidden='true' className='grid w-full max-w-sm gap-1'>
            <span className='atlas-barcode h-10 w-full' />
            <span className='font-mono text-2xs tracking-xl text-atlas-gold-muted'>0 MPV 404 404</span>
          </div>
        </div>
      </article>
      <Link to={ownMapLink ? MAP_PAGE_URL : HOME_PAGE_URL} className='btn-atlas'>
        {ownMapLink ? 'Go to your own map' : 'Back to the home page'}
      </Link>
    </div>
  );
}
