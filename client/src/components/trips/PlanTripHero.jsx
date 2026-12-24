import React, { useMemo, useState } from 'react';
// Icons
import { FaMapMarkerAlt } from 'react-icons/fa';
// Components
import CompassRule from '@/components/common/CompassRule';
// Utils
import { pastelFill } from '@/utils/map/visitStatus';
import { WORLD_VIEW_BOX, worldByPastel } from '@/utils/trips/planTripWorld';
import NewTabHint from '@/components/common/NewTabHint';

const CREDIT_LINK = 'underline underline-offset-2 hover:text-(--atlas-gold)';
// Words over a photo keep a soft dark edge, so they read on a light one too (OneShotHero's)
const ON_PHOTO = '[text-shadow:0_1px_4px_var(--photo-stage)]';
// The planner is the Modal's narrow width (28rem); a phone's screen across
const SIZES = '(max-width: 28rem) 100vw, 28rem';
// A ribbon's notched ends (the design's "First stop" banner), for its gold edge and its burgundy
const RIBBON = '[clip-path:polygon(0_0,100%_0,calc(100%_-_0.75rem)_50%,100%_100%,0_100%,0.75rem_50%)]';
/**
 * The world map in its countries' colours, on the sea (the planner's picture before it has a
 * place; utils/trips/planTripWorld.js). Decorative.
 */
export function WorldPicture() {
  const land = useMemo(() => worldByPastel(), []);
  return (
    <svg viewBox={WORLD_VIEW_BOX} preserveAspectRatio='xMidYMid slice' aria-hidden='true' focusable='false' className='absolute inset-0 size-full bg-map-sea' data-plan-trip-world=''>
      {land.map(({ pastel, d }) => (
        <path key={pastel} d={d} className={`${pastelFill(pastel)} stroke-map-edge`} strokeWidth={0.5} vectorEffect='non-scaling-stroke' />
      ))}
    </svg>
  );
}

/**
 * The top of the trip planner (19 Dec 2026, the user's design), in the dialog's hero (Modal's
 * `hero`): its first stop's picture (usePlanTripPicture: its landmark's photo; null while it's
 * chosen, the card's navy meanwhile), else the world map in its countries' colours, inside the
 * card's gold lines with rounded top corners, fading in once it's here and out into the card at
 * its foot, a Commons photo's credit, which its licence asks for, small in its top left corner
 * (the close stamp has the right). Over its faded foot the dialog's title (`titleId`), "Plan a
 * trip", then the gold lines with their compass star, and once the trip has a stop (`firstStop`,
 * its place's name) a burgundy ribbon, "First stop: Peru", then where more stops go.
 */
function PlanTripHero({ titleId, picture, firstStop = null }) {
  // The picture that has finished loading (by its key), so a new one fades in too
  const [loaded, setLoaded] = useState(null);
  const shown = Boolean(picture) && loaded === picture.key;
  const credit = picture?.credit;
  return (
    <div className='grid' data-plan-trip-hero=''>
      {/* Just inside the card's inner gold line (atlas-card's, 7px in), its corners following it */}
      <div className='relative mx-2 mt-2 aspect-[9/4] overflow-hidden rounded-t-[10px]' data-plan-trip-picture={picture?.key ?? ''}>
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
        {/* Into the card's own navy at its foot, under the title, as drawn */}
        <div
          aria-hidden='true'
          className='absolute inset-x-0 bottom-0 h-3/5 bg-linear-to-t from-[var(--set-card,var(--atlas-panel))] from-10% via-[color-mix(in_srgb,var(--set-card,var(--atlas-panel))_70%,transparent)] to-transparent'
        />
        {credit ? (
          <p className={`absolute top-1.5 right-16 left-3 text-[0.65rem] leading-snug text-(--atlas-cream) [overflow-wrap:anywhere] ${ON_PHOTO}`} data-plan-trip-credit=''>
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
      </div>

      {/* Over the picture's faded foot */}
      <div className='relative -mt-11 grid justify-items-center gap-2 px-5 text-center'>
        <h2
          id={titleId}
          className='font-atlas text-3xl leading-tight font-bold text-(--atlas-cream) [text-shadow:0_2px_10px_var(--photo-stage),0_0_18px_color-mix(in_srgb,var(--atlas-gold)_30%,transparent)]'
        >
          Plan a trip
        </h2>
        <CompassRule className='max-w-64' data-plan-trip-rule='' />
        {firstStop ? (
          <p className='relative mt-1 grid' data-plan-trip-first-stop=''>
            <span aria-hidden='true' className={`absolute inset-0 bg-atlas-gold ${RIBBON}`} />
            <span aria-hidden='true' className={`absolute inset-[1.5px] bg-linear-to-b from-(--atlas-red-top) via-(--atlas-red) to-(--atlas-red-deep) ${RIBBON}`} />
            <span className='relative grid grid-cols-[auto_auto] items-center gap-2 px-8 py-1 font-semibold text-(--atlas-cream)'>
              <FaMapMarkerAlt aria-hidden='true' className='text-atlas-gold' />
              <span>First stop: {firstStop}</span>
            </span>
          </p>
        ) : null}
        <p className='text-sm text-(--atlas-cream) italic opacity-85'>
          {firstStop ? 'Add more stops below, or on your trip page.' : 'Add its stops below, or on your trip page.'}
        </p>
      </div>
    </div>
  );
}

export default PlanTripHero;
