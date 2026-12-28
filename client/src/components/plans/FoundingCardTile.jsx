import React, { memo } from 'react';
// Constants
import { PRICING_PAGE_URL } from '@/utils/constants/routes';
// Hooks
import useShownCurrency from '@/hooks/useShownCurrency';
// Components
import { HouseCardFrame } from './HouseCardTile';
// Utils
import { FOUNDING_CARD_PICTURE, foundingCardWords } from '@/utils/plans/houseCards';

/**
 * Our own card in a gallery's ad slot while no travel offer is live (utils/plans/houseCards.js;
 * 19 Dec 2026, the user's choice): the founding members' price, for an Economy member among their
 * own map's photos, drawn as every house card is (HouseCardFrame): a stamp "Founding" in its
 * corner, the price and the places left, opening the Pricing page in the same tab.
 * `founding`: GET /billing/founding's offer (places left); `onOpen`, HouseCardFrame's.
 */
function FoundingCardTile({ founding, onOpen = null }) {
  const currency = useShownCurrency();
  const words = foundingCardWords(founding, currency);
  return (
    <HouseCardFrame
      cardKey='founding'
      to={PRICING_PAGE_URL}
      label={words.label}
      stamp='Founding'
      title={words.price}
      line={words.left}
      picture={FOUNDING_CARD_PICTURE}
      onOpen={onOpen}
    />
  );
}

export default memo(FoundingCardTile);
