import React from 'react';
// Hooks
import useGalleryOffers from '@/hooks/useGalleryOffers';
import usePlannedTripPlace from '@/hooks/usePlannedTripPlace';
// Components
import OfferBrochure from '@/components/offers/OfferBrochure';
import NoAdsLink from '@/components/plans/NoAdsLink';

// How many of the show's last photos say where it ended
const AROUND = 12;

/**
 * The one travel offer a slideshow shows (docs/API.md, "Travel offers"), on its end card,
 * never mid-show, and only where the galleries show cards (`every`, the map or trip's
 * `ads.every`). SLIDESHOW placement, chosen as a gallery's card is: the soonest planned
 * trip's destination, the show's country, then the country of its last photos. Under it, "No ads
 * with Business" for someone signed in (NoAdsLink), which closes the show first (`onLeave`): the
 * upgrade dialog can't show over it in full screen.
 */
function SlideshowOffer({ every, slotKey, country = null, photos, nextTrip = null, canFetchTrips = true, onLeave = null }) {
  const plannedTrip = usePlannedTripPlace(nextTrip, { canFetch: canFetchTrips });
  const slots = useGalleryOffers({ every, slotKey, placement: 'SLIDESHOW', country, plannedTrip });
  const card = slots?.cardAt(0, photos.slice(-AROUND).reverse()) || null;
  if (!card) return null;

  return (
    <div className='grid w-full max-w-xl gap-1.5 text-left'>
      <OfferBrochure wide offer={card.offer} href={card.href} placement={card.placement} />
      <NoAdsLink beforeOpen={onLeave} className='justify-self-center' />
    </div>
  );
}

export default SlideshowOffer;
