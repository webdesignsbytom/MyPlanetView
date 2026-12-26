import React from 'react';
// Constants
import { countryPagePath } from '@/utils/countries/countryPages';
// Data
import { postersFor, posterUrl } from '@/utils/map/posterData';
// Utils
import { scriptScale } from '@/utils/passport/stampScripts';
// Components
import AppLink from '@/components/common/AppLink';
import PosterPlaceholder from '@/components/map/PosterPlaceholder';
import MonthStrip from './MonthStrip';
import MonthStripSummary from './MonthStripSummary';

// The poster, small, beside the words, in a fine gold edge with square corners, tilted one way
// then the other down the list (19 Dec 2026, the user's wishes: "a tiny bit" more style, no white
// frame, no round corners), from sm as tall as the card (the user: "make the poster bigger so it
// fill up the height available"), a little trimmed at its sides where the words run long: loaded
// as it nears the screen (the list is long), and hidden from screen readers, as the name beside
// it says the same
function GuidePoster({ code, name }) {
  const [poster] = postersFor(code);
  return (
    <div
      aria-hidden='true'
      data-guide-poster={poster ? 'poster' : 'none'}
      className='-rotate-2 transition-transform sm:grid [li:nth-child(even)_&]:rotate-2'
    >
      {poster ? (
        <picture className='block sm:h-full'>
          <source type='image/avif' srcSet={posterUrl(poster.name, 'avif')} />
          <img
            src={posterUrl(poster.name, 'webp')}
            alt=''
            loading='lazy'
            decoding='async'
            className='block aspect-[2/3] w-full border border-atlas-gold-muted object-cover shadow-lg sm:h-full'
          />
        </picture>
      ) : (
        <PosterPlaceholder countryName={name} small />
      )}
    </div>
  );
}

/**
 * One guide on the guides' index (19 Dec 2026, the user's wish: "match the cool new style"): a
 * navy card with the country's travel poster on its left, its name (a link to its guide that
 * covers the whole card, so a press anywhere on it opens the guide) with its own name under it
 * where it's spelt otherwise, its summary and its months in brief, a compact strip hidden from screen readers with
 * the same in words under it, under a dashed line. Pointed at, the card is a shade lighter, never
 * lifted (the user's choice for the challenges' tickets).
 */
function CountryIndexCard({ page }) {
  return (
    <li
      data-country-guide={page.slug}
      className='atlas-card relative grid grid-cols-[4.5rem_minmax(0,1fr)] items-start gap-4 p-4 transition-[filter] has-[a:hover]:brightness-[1.08] sm:grid-cols-[7.5rem_minmax(0,1fr)] sm:items-stretch sm:gap-5 sm:p-5'
    >
      <GuidePoster code={page.code} name={page.name} />
      <div className='grid min-w-0 content-start gap-2'>
        {/* The name as large as a phone's card holds its longest word (LIECHTENSTEIN on a 320px
            screen). No Draft tag (19 Dec 2026, the user's wish: "i dont need to know that"; drafts
            show only on the dev server anyway) */}
        <div className='grid gap-0.5'>
          <p className='break-words text-[min(1.5rem,5.25vw)] leading-tight sm:text-2xl'>
            <AppLink
              to={countryPagePath(page.slug)}
              label={page.name}
              className='font-bold uppercase tracking-wide text-atlas-title underline-offset-4 after:absolute after:inset-0 after:rounded-[inherit] hover:underline'
            />
          </p>
          {/* Its own name, in its language and script, where it's spelt otherwise (日本, Deutschland;
              19 Dec 2026, the user's wish), in a bdi so an Arabic name keeps its direction, a
              script that reads small (Arabic, Thai) set larger, as the passport's stamps set it */}
          {page.ownName ? (
            <p className='break-words text-base font-semibold leading-snug text-atlas-gold-muted sm:text-lg' data-own-name=''>
              <bdi lang={page.ownName.lang} style={{ fontSize: `${scriptScale(page.ownName.name)}em` }}>
                {page.ownName.name}
              </bdi>
            </p>
          ) : null}
        </div>
        <p className='text-sm leading-relaxed'>{page.summary}</p>
        <div className='grid gap-2 border-t border-dashed border-atlas-gold-muted/60 pt-2.5' data-guide-card-months=''>
          <MonthStrip months={page.months} compact />
          <MonthStripSummary months={page.months} />
        </div>
      </div>
    </li>
  );
}

export default CountryIndexCard;
