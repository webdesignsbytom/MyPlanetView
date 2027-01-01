import React, { memo } from 'react';
// Hooks
import useShownCurrency from '@/hooks/useShownCurrency';
// Components
import { HouseCardFrame } from './HouseCardTile';
import HouseCardTicket from './HouseCardTicket';
// Utils
import { FOUNDING_CARD_PICTURE, foundingCardWords, foundingTicket, houseCardHref } from '@/utils/plans/houseCards';

/**
 * Our own advert for the founding members' price in an ad slot (utils/plans/houseCards.js;
 * 19 Dec 2026, the user's choice), drawn as every house card is (HouseCardFrame): a "Founding"
 * stamp, the price and the places left, and "Upgrade now" (someone signed out: "Claim your place",
 * signing up for Business), in the same tab. `founding`: GET /billing/founding's offer (places
 * left); `audience`: who's looking; `onOpen`, HouseCardFrame's. Drawn as a share card's ticket
 * (HouseCardTicket, foundingTicket; 29 Dec 2026, the user's wish), unless `look` is 'navy'.
 */
function FoundingCardTile({ founding, audience = 'owner', look = 'ticket', fill = false, onOpen = null }) {
  const currency = useShownCurrency();
  const words = foundingCardWords(founding, currency, audience);
  if (fill || look !== 'navy') {
    return (
      <HouseCardTicket
        fill={fill}
        cardKey='founding'
        to={houseCardHref('founding', { audience })}
        label={words.label}
        hook={words.hook}
        info={words.info}
        cta={words.cta}
        onOpen={onOpen}
        {...foundingTicket(founding, currency)}
      />
    );
  }
  return (
    <HouseCardFrame
      cardKey='founding'
      to={houseCardHref('founding', { audience })}
      label={words.label}
      hook={words.hook}
      info={words.info}
      cta={words.cta}
      picture={FOUNDING_CARD_PICTURE}
      onOpen={onOpen}
    />
  );
}

export default memo(FoundingCardTile);
