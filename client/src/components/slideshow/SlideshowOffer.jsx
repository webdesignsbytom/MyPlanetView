import React from 'react';
// Components
import OfferBrochure from '@/components/offers/OfferBrochure';
import NoAdsLink from '@/components/plans/NoAdsLink';
import HouseSlotCard from '@/components/plans/HouseSlotCard';

/**
 * A slideshow's advert slide (docs/adverts/PLACEMENTS.md; 29 Dec 2026, the user: "one at the
 * halfway point at normal time, and one at the end at twice the time", never on the end card).
 * `card` is the show's useGalleryOffers card for the slide's slot (SLIDESHOW placement: the
 * soonest planned trip's destination, the show's country, then the country of the photos before
 * it). Our own (HouseSlotCard, filled: utils/plans/houseCards.js) fills the slide and closes the
 * show as it's pressed (`onLeave`); a travel offer (docs/API.md, "Travel offers") is its brochure,
 * with "No ads with Business" under it for someone signed in (NoAdsLink), which closes the show
 * first: the upgrade dialog can't show over it in full screen. Nothing for no card.
 */
function SlideshowOffer({ card, onLeave = null }) {
  if (!card) return null;

  if (card.house) {
    return (
      <div className='grid size-full min-h-0 self-stretch justify-self-stretch' data-slideshow-house-card=''>
        <HouseSlotCard card={card} fill onOpen={onLeave} />
      </div>
    );
  }

  return (
    <div className='grid w-full max-w-xl gap-1.5 text-left' data-slideshow-offer=''>
      <OfferBrochure wide offer={card.offer} href={card.href} placement={card.placement} />
      <NoAdsLink beforeOpen={onLeave} className='justify-self-center' />
    </div>
  );
}

export default SlideshowOffer;
