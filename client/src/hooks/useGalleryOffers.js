import { useContext, useMemo } from 'react';
// Hooks
import useOffers from './useOffers';
import useFoundingCard from './useFoundingCard';
import { UpgradeMapContext } from './useUpgradeDialog';
// Api
import { offerClickUrl } from '@/api/offersApi';
// Utils
import { chooseOffer, mostCommonCountry } from '@/utils/offers/chooseOffer';
import { choiceContext, linkForChoice } from '@/utils/offers/offerContext';
import { HOUSE_CARD_SLOT, houseCardFor } from '@/utils/plans/houseCards';

/**
 * The travel offer cards for a photo gallery or a slideshow (docs/API.md, "Travel
 * offers"), or null when it shows none: `{ every, cardAt(slot, around) }`.
 * - `every`: the map or trip's `ads.every` (the server's call: null for a paying viewer,
 *   or on a First Class map); the offers are only fetched when it's set.
 * - `cardAt(slot, around)` -> `{ offer, href, placement }` or null: the card for slot number `slot`
 *   (0, 1, …), given the photos around it, nearest first. The same slot gets the same card
 *   every time (seeded from `slotKey` and the number).
 * - `slotKey`: names the gallery ("trip:<id>", "map:<id>:FR"); `placement` GALLERY or
 *   SLIDESHOW; `country`: the country being viewed; `plannedTrip`: usePlannedTripPlace's
 *   (undefined while it's fetched: no cards until it's here; so it has no default, which
 *   would turn that undefined into null).
 * - Our own card while no offer is live (utils/plans/houseCards.js): the founding members' price
 *   in the first slot of a photo gallery on a map its viewer owns (`isOwner`, else
 *   UpgradeMapContext's), while places are left: `cardAt(0)` -> `{ house: 'founding', founding, placement }`.
 */
export default function useGalleryOffers({ every, slotKey, placement = 'GALLERY', country = null, plannedTrip, isOwner: ownerGiven }) {
  const { offers, loading } = useOffers({ enabled: Boolean(every) });
  const ownerAround = useContext(UpgradeMapContext)?.isOwner;
  const isOwner = Boolean(ownerGiven ?? ownerAround);
  // Asked only once the offers are known to be none
  const mayHouse = Boolean(houseCardFor({ every, placement, isOwner, offersLive: loading || offers.length > 0, founding: { left: 1 } }));
  const founding = useFoundingCard(mayHouse);

  return useMemo(() => {
    if (!every) return null;
    if (!loading && !offers.length) {
      const house = houseCardFor({ every, placement, isOwner, offersLive: false, founding });
      return house ? { every, cardAt: (slot) => (slot === HOUSE_CARD_SLOT ? { house, founding, placement } : null) } : null;
    }
    // plannedTrip undefined: where the trip goes is still being fetched, and it may change the cards
    if (!offers.length || plannedTrip === undefined) return null;
    return {
      every,
      cardAt: (slot, around = []) => {
        const context = { plannedTrip, country, aroundCountry: mostCommonCountry(around) };
        const choice = chooseOffer(offers, choiceContext(placement, context), `${slotKey}#${slot}`);
        if (!choice) return null;
        return { offer: choice.offer, placement, href: offerClickUrl(choice.offer, { placement, ...linkForChoice(choice, context) }) };
      },
    };
  }, [every, offers, loading, isOwner, founding, slotKey, placement, country, plannedTrip]);
}
