import React from 'react';
// Constants
import { CompanyName } from '@/utils/constants/constants';
// Components
import CabinSign from '@/components/utils/CabinSign';
import GoldSwash from '@/components/common/GoldSwash';

/**
 * The card of the screens that say the site can't be used just now, in the look of the map's
 * "can't be opened" screens (components/map/cantOpen/): the site's name and a `kicker` between
 * gold rules, the big `title` with the gold swash under it, the `message` (what happened, the
 * page's aria-describedby through `messageId`) and `more` in muted words, the lit cabin sign
 * (CabinSign `sign`), then the `actions`. Used by the error screen (AppErrorScreen: "Turbulence",
 * "Airplane mode") and the maintenance page ("Grounded"; 1 Jan 2027, the user's wish: it was a
 * plain title card, nothing like the others). `headingRef` lets the error screen move focus to
 * the heading; `cardProps` carries the card's own data attributes.
 */
export default function CabinNotice({ sign, kicker, title, headingId, headingRef = null, message, messageId, more, actions, cardProps = {} }) {
  return (
    <article {...cardProps} className='atlas-card grid w-full max-w-2xl justify-items-center gap-5 px-5 py-8 text-center sm:px-10'>
      <p className='grid items-center gap-3 text-2xs uppercase tracking-wider text-atlas-gold sm:grid-cols-[1.5rem_auto_1.5rem] sm:tracking-xl'>
        <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
        <span>
          {CompanyName} · {kicker}
        </span>
        <span aria-hidden='true' className='hidden h-px bg-atlas-gold sm:block' />
      </p>
      <h1
        id={headingId}
        ref={headingRef}
        tabIndex={-1}
        className='text-4xl font-bold uppercase leading-none tracking-wider text-atlas-title [text-shadow:var(--set-title-shadow)] focus:outline-none sm:text-5xl'
      >
        {title}
      </h1>
      <GoldSwash className='h-4 w-48 text-atlas-gold sm:w-56' />
      <div className='grid max-w-md gap-2'>
        <p id={messageId} className='text-balance'>
          {message}
        </p>
        <p className='text-balance text-atlas-muted'>{more}</p>
      </div>
      <CabinSign kind={sign} />
      <div className='grid gap-3 sm:grid-flow-col'>{actions}</div>
    </article>
  );
}
