import React, { memo, useCallback } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useShownCurrency from '@/hooks/useShownCurrency';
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
 * Our own card's tile in a gallery's ad slot (utils/plans/houseCards.js): one square tile drawn as
 * the offer cards are (OfferTile), so the grid keeps its rhythm, but marked as ours, never "Ad": a
 * stamp in its corner, and the link's name starting "From My Planet View". It opens its page in the
 * same tab. Seen (half on screen for a second) and pressed, it tells analytics which card it was,
 * nothing more. FoundingCardTile draws the founding card through it too. `onOpen`: called as it's
 * pressed, before the page changes (a slideshow closes itself first).
 */
export function HouseCardFrame({ cardKey, to, label, stamp, stampTone = 'border-poster-red-deep text-poster-red-deep', title, line, picture, onOpen = null }) {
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
      className='@container relative grid aspect-square overflow-hidden border-4 border-photo-white bg-photo-white text-poster-ink shadow-paper focus-visible:outline-2'
    >
      <picture>
        <source type='image/avif' srcSet={picture.avif} />
        <img
          src={picture.webp}
          alt=''
          loading='lazy'
          decoding='async'
          draggable={false}
          data-temporary-picture={picture.temporary ? 'true' : undefined}
          className='absolute inset-0 h-full w-full object-cover'
        />
      </picture>
      <span
        aria-hidden='true'
        data-house-stamp=''
        className={`absolute left-1 top-1 grid -rotate-6 place-items-center border-2 bg-poster-cream px-1.5 font-travel text-xs uppercase leading-tight tracking-wide shadow-paper ${stampTone}`}
      >
        {stamp}
      </span>
      <span aria-hidden='true' className='absolute inset-x-0 bottom-0 grid border-t-2 border-dashed border-poster-brown bg-poster-cream px-1.5 pb-1 pt-0.5'>
        <span className='line-clamp-2 text-2xs font-semibold leading-tight'>{title}</span>
        <span className='hidden truncate text-2xs leading-tight text-poster-brown @min-[8rem]:block' data-house-card-line=''>
          {line}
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
      title={words.title}
      line={words.line}
      picture={card.picture}
      onOpen={onOpen}
    />
  );
}

export default memo(HouseCardTile);
