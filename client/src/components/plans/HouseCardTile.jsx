import React, { memo, useCallback } from 'react';
import { Link } from 'react-router-dom';
// Icons: Feather's, as the shop's
import { FiCheck } from 'react-icons/fi';
// Hooks
import useSeenOnce from '@/hooks/useSeenOnce';
import useShownCurrency from '@/hooks/useShownCurrency';
// Components
import PlaneArrow from '@/components/common/PlaneArrow';
import HouseShopArt, { HouseShopPrice } from './HouseShopArt';
// Utils
import { trackHouseCardChosen, trackHouseCardShown } from '@/utils/analytics/siteActions';
import { HOUSE_CARDS, houseCardWords } from '@/utils/plans/houseCards';
import { planPrice } from '@/utils/constants/plans';
import { perMonthPrice } from '@/utils/plans/billing';
import { PHOTO_FRAME } from '@/utils/photos/photoTile';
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
 * View" over its hook in large capitals, a barcode beside them, a dashed line across, then what
 * you get (`info`), its selling points (`points`, each after a gold tick), the button (btn-atlas,
 * the plane after its words) and, for a shop card, its starting price (`price`) (the user: "these
 * are adverts", a hook, info, "good language and call to action buttons"); the picture on its own
 * part at the right, behind a perforation punched at both ends. On a phone the words across the
 * gallery's row and the picture under them, the dashed lines 1px (2px drew them heavy there).
 * `art`: the picture drawn (a shop card's product, HouseShopArt), else `picture` (`{ webp, avif }`)
 * filling its part. The whole card is one link,
 * named "From My Planet View: …", opening its page in the same tab; the button is drawn, not a
 * second link. Seen (half on screen for a second) and pressed, it tells analytics which card it
 * was, nothing more. FoundingCardTile draws the founding card through it too. `onOpen`: called as
 * it's pressed, before the page changes (a slideshow closes itself first).
 */
export function HouseCardFrame({ cardKey, to, label, hook, info, points = [], cta, price = null, picture = null, art = null, onOpen = null }) {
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
      className='stub-ticket relative grid w-full overflow-hidden text-left sm:grid-cols-[minmax(0,1fr)_16rem]'
    >
      <span aria-hidden='true' className='grid content-start'>
        <span className='grid grid-cols-[minmax(0,1fr)_auto] items-start gap-4 px-4 pb-2 pt-4 sm:px-8 sm:pb-4 sm:pt-7'>
          <span className='grid justify-items-start gap-2 sm:gap-3'>
            <span data-house-kicker='' className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>
              From My Planet View
            </span>
            <span data-house-hook='' className='text-xl font-bold uppercase leading-tight tracking-wide text-atlas-title sm:text-2xl'>
              {hook}
            </span>
          </span>
          <span data-barcode='' className='atlas-barcode hidden h-8 w-14 sm:block' />
        </span>
        <span className='border-t border-dashed border-atlas-gold-muted sm:border-t-2' />
        <span className='grid justify-items-start gap-4 px-4 pb-5 pt-3 sm:px-8 sm:pb-7 sm:pt-4'>
          <span data-house-info='' className='max-w-prose leading-relaxed'>
            {info}
          </span>
          {points.length ? (
            <span data-house-points='' className='grid gap-1.5 text-sm leading-snug'>
              {points.map((point) => (
                <span key={point} className='grid grid-cols-[auto_minmax(0,1fr)] items-start gap-2'>
                  <FiCheck className='translate-y-0.5 text-atlas-gold' />
                  <span>{point}</span>
                </span>
              ))}
            </span>
          ) : null}
          <span className='grid grid-flow-col items-center justify-start gap-5'>
          <span data-house-cta='' className='btn-atlas grid-flow-col gap-2 [--btn-leading:1.25rem] [--btn-pad-x:1rem] [--btn-pad-y:0.4rem] [--btn-size:0.9rem] sm:[--btn-pad-x:1.75rem] sm:[--btn-size:1rem]'>
            <span>{cta}</span>
            <PlaneArrow />
          </span>
          {price}
          </span>
        </span>
      </span>
      <span
        aria-hidden='true'
        data-house-picture=''
        className='relative grid border-t border-dashed border-atlas-gold-muted sm:border-l-2 sm:border-t-0'
      >
        <span className={`${NOTCH} -left-2.5 -top-2.5`} />
        <span className={`${NOTCH} -right-2.5 -top-2.5 sm:-bottom-2.5 sm:-left-2.5 sm:right-auto sm:top-auto`} />
        {art || (
          <picture className='block aspect-[2/1] bg-atlas-deep sm:aspect-auto'>
            <source type='image/avif' srcSet={picture.avif} />
            <img src={picture.webp} alt='' loading='lazy' decoding='async' draggable={false} className='block size-full object-cover' />
          </picture>
        )}
      </span>
      <span aria-hidden='true' data-ticket-line='' className='stub-ticket-line' />
    </Link>
  );
}

/** A price beside the button: "From" over the amount, and what it's for (`note`) under it. */
function PriceTag({ amount, note = null }) {
  return (
    <span className='grid' data-house-price=''>
      <span className='text-2xs font-bold uppercase tracking-xl text-atlas-gold'>From</span>
      <span className='text-xl font-bold leading-tight text-atlas-title'>{amount}</span>
      {note ? <span className='text-xs'>{note}</span> : null}
    </span>
  );
}

// Each print's tilt, a little either way, as photos dropped on a desk
const TILTS = ['-rotate-3', 'rotate-2', 'rotate-3', '-rotate-2', 'rotate-2', '-rotate-3', '-rotate-1', 'rotate-3'];

/**
 * Lots of little travel photos (`photos`, each `{ webp, avif }`), each in the site's white photo
 * frame, as the gallery's, and tilted a little: four across on a phone, two on the ticket's stub.
 * (Not the heroes' deckle-edged prints: this small, their scallops read as a stamp's perforations.)
 */
function HousePhotos({ photos }) {
  return (
    <span className='grid grid-cols-4 content-center gap-3 p-4 sm:grid-cols-2 sm:gap-4 sm:p-6' data-house-art='photos'>
      {photos.map((photo, at) => (
        <picture key={photo.webp} className={`block aspect-[3/2] overflow-hidden border-4 shadow-lift ${PHOTO_FRAME} ${TILTS[at % TILTS.length]}`}>
          <source type='image/avif' srcSet={photo.avif} />
          <img src={photo.webp} alt='' loading='lazy' decoding='async' draggable={false} className='block size-full object-cover' />
        </picture>
      ))}
    </span>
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
      hook={words.hook}
      info={words.info}
      points={words.points}
      cta={words.cta}
      price={
        card.product ? (
          <HouseShopPrice product={card.product} />
        ) : card.pricePlan ? (
          <PriceTag amount={perMonthPrice(planPrice(card.pricePlan, 'YEAR', currency), currency)} note='a month, paid yearly' />
        ) : null
      }
      picture={card.picture}
      art={card.product ? <HouseShopArt product={card.product} /> : card.photos ? <HousePhotos photos={card.photos} /> : null}
      onOpen={onOpen}
    />
  );
}

export default memo(HouseCardTile);
