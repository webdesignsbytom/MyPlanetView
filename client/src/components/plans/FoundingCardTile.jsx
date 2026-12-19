import React, { memo, useCallback } from 'react';
import { Link } from 'react-router-dom';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useShownCurrency from '@/hooks/useShownCurrency';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { FOUNDING_CARD_PICTURE, foundingCardWords } from '@/utils/plans/houseCards';

/**
 * Our own card in a gallery's ad slot while no travel offer is live (utils/plans/houseCards.js;
 * 19 Dec 2026, the user's choice): the founding members' price, for an Economy member among their
 * own map's photos. One square tile drawn as the offer cards are (OfferTile), so the grid keeps its
 * rhythm, but marked as ours, never "Ad": a stamp "Founding" in its corner, and the link's name
 * starting "From My Planet View". It opens the Pricing page in the same tab. Seen (half on screen
 * for a second) and pressed, it tells analytics which card it was, nothing more.
 * `founding`: GET /billing/founding's offer (places left).
 */
function FoundingCardTile({ founding }) {
  const currency = useShownCurrency();
  const words = foundingCardWords(founding, currency);
  const seen = useCallback(() => trackHouseCardShown('founding'), []);
  const seenRef = useSeenOnce(seen);

  return (
    <Link
      ref={seenRef}
      to={PRICING_PAGE_URL}
      onClick={() => trackHouseCardChosen('founding')}
      aria-label={words.label}
      data-house-card='founding'
      className='@container relative grid aspect-square overflow-hidden border-4 border-poster-cream bg-poster-cream text-poster-ink shadow-paper focus-visible:outline-2'
    >
      <picture>
        <source type='image/avif' srcSet={FOUNDING_CARD_PICTURE.avif} />
        <img
          src={FOUNDING_CARD_PICTURE.webp}
          alt=''
          loading='lazy'
          decoding='async'
          draggable={false}
          data-temporary-picture={FOUNDING_CARD_PICTURE.temporary ? 'true' : undefined}
          className='absolute inset-0 h-full w-full object-cover'
        />
      </picture>
      <span
        aria-hidden='true'
        data-house-stamp=''
        className='absolute left-1 top-1 grid -rotate-6 place-items-center border-2 border-poster-red-deep bg-poster-cream px-1.5 font-travel text-xs uppercase leading-tight tracking-wide text-poster-red-deep shadow-paper'
      >
        Founding
      </span>
      <span aria-hidden='true' className='absolute inset-x-0 bottom-0 grid border-t-2 border-dashed border-poster-brown bg-poster-cream px-1.5 pb-1 pt-0.5'>
        <span className='line-clamp-2 text-2xs font-semibold leading-tight'>{words.price}</span>
        <span className='hidden truncate text-2xs leading-tight text-poster-brown @min-[8rem]:block' data-house-card-left=''>
          {words.left}
        </span>
      </span>
    </Link>
  );
}

export default memo(FoundingCardTile);
