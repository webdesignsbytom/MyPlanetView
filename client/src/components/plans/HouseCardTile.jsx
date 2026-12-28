import React, { memo, useCallback } from 'react';
import { Link } from 'react-router-dom';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useShownCurrency from '@/hooks/useShownCurrency';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import HouseShopArt from './HouseShopArt';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, houseCardWords } from '@/utils/plans/houseCards';
// Styles
import '@/styles/stubTicket.css';

// A punched notch where the perforation meets the ticket's edge, showing the ground, over the
// ticket's dashed line drawn across the picture (as components/common/CallToAction.jsx's)
const NOTCH = 'absolute z-[2] size-5 rounded-full border border-atlas-gold atlas-navy';

/**
 * Our own advert in an ad slot (utils/plans/houseCards.js), across the gallery's row, drawn as the
 * site's banner tickets are (components/common/CallToAction.jsx, the user's design; styles/
 * stubTicket.css: navy, cream in dark mode on a site page; 29 Dec 2026, the user: "the words and
 * buttons should be the easy part to see so people know what ... is going on"): "From My Planet
 * View" and the card's kind over its hook in large capitals, a barcode beside them, a dashed line
 * across, the line of what you get and the button (btn-atlas, the plane after its words); the
 * picture on its own part at the right, behind a perforation punched at both ends. On a phone a
 * short row across the gallery (29 Dec 2026, the user: "on phones a advert should take up a full
 * row so its more obvious and not squshed but can be a short row"): smaller words, a narrow
 * picture, and no line of what you get (the link's name still says it). `art`: the picture drawn (a shop card's product,
 * HouseShopArt), else `picture` (`{ webp, avif }`) filling its part. The whole card is one link,
 * named "From My Planet View: …", opening its page in the same tab; the button is drawn, not a
 * second link. Seen (half on screen for a second) and pressed, it tells analytics which card it
 * was, nothing more. FoundingCardTile draws the founding card through it too. `onOpen`: called as
 * it's pressed, before the page changes (a slideshow closes itself first).
 */
export function HouseCardFrame({ cardKey, to, label, stamp, hook, info, cta, picture = null, art = null, onOpen = null }) {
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
      className='stub-ticket relative grid w-full grid-cols-[minmax(0,1fr)_7.5rem] overflow-hidden text-left sm:grid-cols-[minmax(0,1fr)_15rem]'
    >
      <span aria-hidden='true' className='grid content-start'>
        <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-4 px-4 pb-3 pt-4 sm:px-8 sm:pb-4 sm:pt-7'>
          <span className='grid justify-items-start gap-2 sm:gap-3'>
            <span data-house-kicker='' className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
              From My Planet View · {stamp}
            </span>
            <span data-house-hook='' className='text-base font-bold uppercase leading-tight tracking-wide text-atlas-title sm:text-2xl'>
              {hook}
            </span>
          </span>
          <span data-barcode='' className='atlas-barcode hidden h-8 w-14 sm:block' />
        </span>
        <span className='border-t-2 border-dashed border-atlas-gold-muted' />
        <span className='grid justify-items-start gap-3 px-4 pb-4 pt-3 sm:gap-5 sm:px-8 sm:pb-7 sm:pt-4'>
          <span data-house-info='' className='hidden max-w-prose leading-relaxed sm:block'>
            {info}
          </span>
          <span data-house-cta='' className='btn-atlas grid-flow-col gap-2 [--btn-pad-x:1rem] [--btn-size:0.9rem] sm:[--btn-pad-x:1.75rem] sm:[--btn-size:1rem]'>
            <span>{cta}</span>
            <PlaneArrow />
          </span>
        </span>
      </span>
      <span
        aria-hidden='true'
        data-house-picture=''
        className='relative grid border-l-2 border-dashed border-atlas-gold-muted'
      >
        <span className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span className={`${NOTCH} -bottom-2.5 -left-2.5`} />
        {art || (
          <picture className='block bg-atlas-deep'>
            <source type='image/avif' srcSet={picture.avif} />
            <img src={picture.webp} alt='' loading='lazy' decoding='async' draggable={false} className='block size-full object-cover' />
          </picture>
        )}
      </span>
      <span aria-hidden='true' data-ticket-line='' className='stub-ticket-line' />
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
      hook={words.hook}
      info={words.info}
      cta={words.cta}
      picture={card.picture}
      art={card.product ? <HouseShopArt product={card.product} /> : null}
      onOpen={onOpen}
    />
  );
}

export default memo(HouseCardTile);
