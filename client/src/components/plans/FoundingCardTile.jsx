import React, { memo } from 'react';
// Hooks
import useShownCurrency from '@/hooks/useShownCurrency';
// Components
import { HouseCardFrame } from './HouseCardTile';
// Utils
import { FOUNDING_CARD_PICTURE, foundingCardWords, houseCardHref } from '@/utils/plans/houseCards';

/**
 * Our own advert for the founding members' price in an ad slot (utils/plans/houseCards.js;
 * 19 Dec 2026, the user's choice), drawn as every house card is (HouseCardFrame): a "Founding"
 * stamp, the price and the places left, and "Upgrade now" (someone signed out: "Claim your place",
 * signing up for Business), in the same tab. `founding`: GET /billing/founding's offer (places
 * left); `audience`: who's looking; `onOpen`, HouseCardFrame's.
 */
function FoundingCardTile({ founding, audience = 'owner', onOpen = null }) {
  const currency = useShownCurrency();
  const words = foundingCardWords(founding, currency, audience);
  return (
    <HouseCardFrame
      cardKey='founding'
      to={houseCardHref('founding', { audience })}
      label={words.label}
      stamp={words.stamp}
      hook={words.hook}
      info={words.info}
      cta={words.cta}
      picture={FOUNDING_CARD_PICTURE}
      onOpen={onOpen}
    />
  );
}

export default memo(FoundingCardTile);
