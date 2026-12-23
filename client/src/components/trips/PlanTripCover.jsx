import React, { useState } from 'react';
// Components
import { WorldPicture } from './PlanTripHero';
import NewTabHint from '@/components/common/NewTabHint';

const CREDIT_LINK = 'underline underline-offset-2 hover:text-(--atlas-gold)';
const ON_PHOTO = '[text-shadow:0_1px_4px_var(--photo-stage)]';
// The planner is the Modal's planner width (28rem, 36rem on a laptop); a phone's screen across
const SIZES = '(max-width: 28rem) 100vw, (max-width: 1024px) 28rem, 36rem';

/**
 * The top of the trip planner (23 Dec 2026, the user's design "Route, cover and steps"), in the
 * dialog's hero: its first stop's picture filling the top of the card to its edge, over the card's
 * inner gold line, with no padding round it (the user's wish; the card's rounded corners clip it), sharp (the world map in its countries'
 * colours before there is a place), dark only under the words, which fill in as the trip is
 * typed: "Plan a trip" small in gold, the trip's name large (`title`, "Your trip" until it has
 * one) and its dates and days (`facts`). A Commons photo's credit, which its licence
 * asks for, is small in the top left corner (the close stamp has the right).
 */
function PlanTripCover({ titleId, picture, title, facts }) {
  // The picture that has finished loading (by its key), so a new one fades in
  const [loaded, setLoaded] = useState(null);
  const shown = Boolean(picture) && loaded === picture.key;
  const credit = picture?.credit;
  return (
    <div className='relative grid aspect-[16/11] overflow-hidden border-b border-atlas-gold-muted bg-atlas-deep max-[28rem]:aspect-[5/4]' data-plan-trip-picture={picture?.key ?? ''}>
      {picture?.world ? (
        <WorldPicture />
      ) : picture ? (
        <picture>
          {picture.avif ? <source type='image/avif' srcSet={picture.avif} sizes={SIZES} /> : null}
          {picture.webp ? <source type='image/webp' srcSet={picture.webp} sizes={SIZES} /> : null}
          <img
            // A picture from the cache is complete before React would see its load
            ref={(img) => {
              if (img?.complete && img.naturalWidth) setLoaded(picture.key);
            }}
            src={picture.src}
            alt={picture.alt}
            decoding='async'
            onLoad={() => setLoaded(picture.key)}
            className={`absolute inset-0 size-full object-cover motion-safe:transition-opacity motion-safe:duration-500 ${shown ? 'opacity-100' : 'opacity-0'}`}
          />
        </picture>
      ) : null}
      <span aria-hidden='true' className='absolute inset-x-0 bottom-0 h-3/5 bg-linear-to-t from-photo-stage/95 via-photo-stage/60 to-transparent' />
      {credit ? (
        <p className={`absolute top-2 right-16 left-3 text-[0.65rem] leading-snug text-(--atlas-cream) [overflow-wrap:anywhere] ${ON_PHOTO}`} data-plan-trip-credit=''>
          Photo:{' '}
          <a href={credit.source} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
            {credit.author}
            <NewTabHint />
          </a>
          {credit.licence ? ', ' : null}
          {credit.licence && credit.licenceUrl ? (
            <a href={credit.licenceUrl} target='_blank' rel='noopener noreferrer' className={CREDIT_LINK}>
              {credit.licence}
              <NewTabHint />
            </a>
          ) : (
            credit.licence
          )}
        </p>
      ) : null}
      <div className='relative grid content-end gap-1 px-4 pb-4 text-left'>
        <h2 id={titleId} className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
          Plan a trip
        </h2>
        <p className='font-atlas text-3xl leading-tight font-bold text-(--atlas-cream) [overflow-wrap:anywhere]' data-plan-trip-name=''>
          {title.trim() || 'Your trip'}
        </p>
        <p className='min-h-5 text-sm text-(--atlas-cream)' data-plan-trip-facts=''>
          {facts}
        </p>
      </div>
    </div>
  );
}

export default PlanTripCover;
