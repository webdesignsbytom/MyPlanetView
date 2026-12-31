import React from 'react';
// Components
import FoundingCardTile from './FoundingCardTile';
import HouseCardTile from './HouseCardTile';

/**
 * Our own card in an ad slot (useGalleryOffers' `{ house, founding, href, audience }`, a photo
 * gallery's or a slideshow's end card): the founding card, or one of HOUSE_CARDS
 * (utils/plans/houseCards.js). `onOpen`: called as it's pressed (a slideshow closes itself first).
 * `look`: HouseCardTile's ('ticket', 'navy' or 'first' for a card's other versions, /dev/house-cards); `fill`:
 * a ticket fills its box (HouseTicketFill).
 */
function HouseSlotCard({ card, look = 'auto', fill = false, onOpen = null }) {
  if (card.house === 'founding') return <FoundingCardTile founding={card.founding} audience={card.audience} look={look} fill={fill} onOpen={onOpen} />;
  return <HouseCardTile cardKey={card.house} href={card.href} audience={card.audience} look={look} fill={fill} onOpen={onOpen} />;
}

export default HouseSlotCard;
