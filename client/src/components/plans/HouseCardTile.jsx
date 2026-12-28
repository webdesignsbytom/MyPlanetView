import React, { memo, useCallback } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useShownCurrency from '@/hooks/useShownCurrency';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, houseCardWords } from '@/utils/plans/houseCards';

// Each kind's stamp, in the site's own shades (the founding card's keeps its deep red)
const STAMP_TONES = Object.freeze({
  plan: 'border-poster-ink text-poster-ink',
  shop: 'border-poster-green text-poster-green',
  play: 'border-poster-gold-dark text-poster-gold-dark',
  try: 'border-poster-brown text-poster-brown',
  deal: 'border-poster-orange text-poster-orange',
  join: 'border-poster-ink text-poster-ink',
});

/**
 * Our own advert in an ad slot (utils/plans/houseCards.js), drawn as a proper advert (29 Dec 2026,
 * the user: "a little info, a hook, good language and call to action buttons"): a banner across
 * the gallery's row, its picture beside a stamp of its kind and "From My Planet View" (never "Ad"),
 * the hook, a line or two of what you get, and its button. The whole card is one link, named
 * "From My Planet View: …", opening its page in the same tab; the button is drawn, not a second
 * link. Seen (half on screen for a second) and pressed, it tells analytics which card it was,
 * nothing more. FoundingCardTile draws the founding card through it too. `onOpen`: called as it's
 * pressed, before the page changes (a slideshow closes itself first). It's a cream card
 * (atlas-tokens-cream) wherever it sits: on the map page's navy the poster colours turn cream,
 * which hid its words.
 */
export function HouseCardFrame({ cardKey, to, label, stamp, stampTone = 'border-poster-red-deep text-poster-red-deep', hook, info, cta, picture, onOpen = null }) {
  const seen = useCallback(() => trackHouseCardShown(cardKey), [cardKey]);
  const seenRef = useSeenOnce(seen);

  return (
    <Link
      ref={seenRef}
      to={to}
      onClick={() => {
        trackHouseCardChosen(cardKey);
        onOpen?.();
      }}
      aria-label={label}
      data-house-card={cardKey}
      className='atlas-tokens-cream grid grid-cols-[5.5rem_minmax(0,1fr)] items-center gap-3 rounded-md border-2 border-poster-brown bg-poster-cream p-2 text-left text-poster-ink shadow-paper focus-visible:outline-2 sm:grid-cols-[7.5rem_minmax(0,1fr)] sm:gap-4 sm:p-3'
    >
      <picture className='block aspect-square overflow-hidden rounded-sm'>
        <source type='image/avif' srcSet={picture.avif} />
        <img src={picture.webp} alt='' loading='lazy' decoding='async' draggable={false} className='h-full w-full object-cover' />
      </picture>
      <span aria-hidden='true' className='grid content-center justify-items-start gap-1.5'>
        <span className='grid grid-cols-[auto_minmax(0,1fr)] items-center gap-2'>
          <span data-house-stamp='' className={`-rotate-3 border-2 bg-poster-cream px-1.5 font-travel text-2xs uppercase leading-tight tracking-wide ${stampTone}`}>
            {stamp}
          </span>
          <span className='truncate text-2xs uppercase tracking-wider text-poster-brown'>From My Planet View</span>
        </span>
        <span className='font-atlas text-base font-bold leading-tight sm:text-lg' data-house-hook=''>
          {hook}
        </span>
        <span className='text-xs leading-snug sm:text-sm' data-house-info=''>
          {info}
        </span>
        <span className='btn-poster grid-flow-col gap-1.5 [--btn-leading:1.25rem] [--btn-pad-x:0.9rem] [--btn-pad-y:0.35rem] [--btn-size:0.95rem]' data-house-cta=''>
          <span>{cta}</span>
          <PlaneArrow />
        </span>
      </span>
    </Link>
  );
}

/**
 * One of HOUSE_CARDS (`cardKey`), going to `href`, in the words for `audience` (useGalleryOffers'
 * card's), its prices in the currency shown.
 */
function HouseCardTile({ cardKey, href, audience = 'owner', onOpen = null }) {
  const currency = useShownCurrency();
  const card = HOUSE_CARDS[cardKey];
  if (!card) return null;
  const words = houseCardWords(cardKey, { audience, currency });
  return (
    <HouseCardFrame
      cardKey={cardKey}
      to={href}
      label={words.label}
      stamp={words.stamp}
      stampTone={STAMP_TONES[card.kind]}
      hook={words.hook}
      info={words.info}
      cta={words.cta}
      picture={card.picture}
      onOpen={onOpen}
    />
  );
}

export default memo(HouseCardTile);
