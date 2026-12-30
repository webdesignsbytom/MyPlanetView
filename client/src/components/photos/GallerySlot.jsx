import React from 'react';
// Components
import OfferTile from '@/components/offers/OfferTile';
import NoAdsLink from '@/components/plans/NoAdsLink';
import HouseSlotCard from '@/components/plans/HouseSlotCard';

/**
 * One advert slot in a photo gallery's grid, after every so many photos (useGalleryOffers' `card`
 * for slot number `slot`; PhotoGrid and the photo album's AlbumGallery):
 * - our own advert (`card.house`) in a gallery with boxes (`slotKind`: 'country', 'trip', 'album', the album as a list's 'list',
 *   or the album's 'cards', where it ends its row, after the cards before it;
 *   29 Dec 2026, the user's sizes, docs/adverts/PLACEMENTS.md): filling the box useHouseSlotBox
 *   measured (`box`), from the row's start, photos beside it where it takes part of the row (the
 *   gallery puts it at a row's end: houseSlotBox.js `slotsAtRowEnds`); nothing until it's measured
 *   (undefined) or where the gallery has none (null: the album on a phone on its side);
 * - our own advert in a gallery without boxes: a banner across the row;
 * - a travel offer: one cell like a photo, with "No ads with Business" under it (NoAdsLink).
 * Nothing for no card.
 */
function GallerySlot({ card, slot, slotKind = null, box = undefined }) {
  if (!card) return null;
  if (card.house && slotKind) {
    if (!box) return null;
    return (
      <li
        data-offer-slot={slot}
        data-house-slot={slotKind}
        className='grid'
        style={{ gridColumn: slotKind === 'cards' ? `span ${box.span}` : `1 / span ${box.span}`, gridRow: box.full || box.rows < 2 ? undefined : `span ${box.rows}`, height: box.height }}
      >
        <HouseSlotCard card={card} fill />
      </li>
    );
  }
  if (card.house) {
    return (
      // Our own advert: a banner across the row, with room for its words and its button
      <li data-offer-slot={slot} className='col-span-full grid py-1'>
        <HouseSlotCard card={card} />
      </li>
    );
  }
  return (
    <li data-offer-slot={slot} className='grid content-start gap-1'>
      <OfferTile offer={card.offer} href={card.href} placement={card.placement} />
      <NoAdsLink className='justify-self-center text-center' />
    </li>
  );
}

export default GallerySlot;
