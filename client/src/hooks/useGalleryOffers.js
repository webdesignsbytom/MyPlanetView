import { useContext, useMemo, useState } from 'react';
// Hooks
import useOffers from './useOffers';
import { useFoundingAnswer } from './useFoundingCard';
import { UpgradeMapContext } from './useUpgradeDialog';
// Api
import { offerClickUrl } from '@/api/offersApi';
// Utils
import { chooseOffer, mostCommonCountry } from '@/utils/offers/chooseOffer';
import { choiceContext, linkForChoice } from '@/utils/offers/offerContext';
import { HOUSE_CARD_SLOT, houseCardAllowed, houseCardDay, houseCardFor, houseCardHref } from '@/utils/plans/houseCards';
import { readTriedParts } from '@/utils/plans/triedParts';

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
 * - Our own card while no offer is live (utils/plans/houseCards.js): in the first slot of a photo
 *   gallery on a map its viewer owns (`isOwner`, else UpgradeMapContext's), one of a variety, the
 *   same all day for the gallery: `cardAt(0)` -> `{ house, founding, href, placement }`, `house` the
 *   card's key ('founding', 'shop', 'passport'…), `href` where it goes (`mapId`'s own pages for a
 *   part of the map). It waits for the founding offer's answer, so it never swaps once drawn.
 */
export default function useGalleryOffers({ every, slotKey, placement = 'GALLERY', country = null, plannedTrip, isOwner: ownerGiven, mapId = null }) {
  const { offers, loading } = useOffers({ enabled: Boolean(every) });
  const ownerAround = useContext(UpgradeMapContext)?.isOwner;
  const isOwner = Boolean(ownerGiven ?? ownerAround);
  // Asked only once the offers are known to be none
  const mayHouse = houseCardAllowed({ every, placement, isOwner, offersLive: loading || offers.length > 0 });
  const { founding, settled } = useFoundingAnswer(mayHouse);
  // Read once a gallery (a part opened since counts from the next gallery opened), and the day once
  const [tried] = useState(readTriedParts);
  const [day] = useState(houseCardDay);

  return useMemo(() => {
    if (!every) return null;
    if (!loading && !offers.length) {
      if (!settled) return null;
      const house = houseCardFor({ every, placement, isOwner, offersLive: false, founding, tried, seed: `${slotKey}@${day}` });
      if (!house) return null;
      const card = { house, founding, href: houseCardHref(house, mapId), placement };
      return { every, cardAt: (slot) => (slot === HOUSE_CARD_SLOT ? card : null) };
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
  }, [every, offers, loading, isOwner, founding, settled, tried, day, slotKey, placement, country, plannedTrip, mapId]);
}
