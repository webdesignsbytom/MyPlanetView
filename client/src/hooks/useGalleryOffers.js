import { useContext, useMemo, useState } from 'react';
// Hooks
import useOffers from './useOffers';
import { useFoundingAnswer } from './useFoundingCard';
import { UpgradeMapContext } from './useUpgradeDialog';
// Auth
import { AuthContext } from '@/auth/AuthContext';
// Api
import { offerClickUrl } from '@/api/offersApi';
// Utils
import { chooseOffer, mostCommonCountry } from '@/utils/offers/chooseOffer';
import { choiceContext, linkForChoice } from '@/utils/offers/offerContext';
import { houseAudience, houseCardAllowed, houseCardCanFill, houseCardDay, houseCardFor, houseCardHref } from '@/utils/plans/houseCards';
import { readTriedParts } from '@/utils/plans/triedParts';

/**
 * The cards for a photo gallery's ad slots or a slideshow's end card (docs/API.md, "Travel
 * offers"), or null when it shows none: `{ every, cardAt(slot, around) }`.
 * - `every`: the map or trip's `ads.every` (the server's call: null for a paying viewer,
 *   or on a First Class map); the offers are only fetched when it's set.
 * - `cardAt(slot, around)` -> a card for slot number `slot` (0, 1, …), given the photos around it,
 *   nearest first, never null (no empty slots, 29 Dec 2026, the user's wish). The same slot gets the
 *   same card every time: a travel offer `{ offer, href, placement }` picked as chooseOffer does
 *   (seeded from `slotKey` and the number), else our own (utils/plans/houseCards.js)
 *   `{ house, founding, audience, href, placement }`, `house` the card's key ('founding', 'shopMug',
 *   'passport'…), `audience` who it's for (the map's owner, `isOwner`, else UpgradeMapContext's;
 *   else someone signed in, else signed out), `href` where it goes (`mapId`'s own pages for a part of
 *   the owner's map).
 * - `slotKey`: names the gallery ("trip:<id>", "map:<id>:FR"); `placement` GALLERY or
 *   SLIDESHOW; `country`: the country being viewed; `plannedTrip`: usePlannedTripPlace's
 *   (undefined while it's fetched: no offers until it's here; so it has no default, which
 *   would turn that undefined into null).
 * - `fill`: the slots are boxes our card fills (docs/adverts/PLACEMENTS.md), so only the cards
 *   drawn to fill one (houseCardCanFill: the plans and deals, until the rest are redrawn).
 * It waits for the offers and the founding offer's answer, so a card never swaps once drawn.
 */
export default function useGalleryOffers({ every, slotKey, placement = 'GALLERY', country = null, plannedTrip, isOwner: ownerGiven, mapId = null, fill = false }) {
  const { offers, loading } = useOffers({ enabled: Boolean(every) });
  const ownerAround = useContext(UpgradeMapContext)?.isOwner;
  const signedIn = Boolean(useContext(AuthContext)?.isAuthenticated);
  const audience = houseAudience({ isOwner: Boolean(ownerGiven ?? ownerAround), signedIn });
  const { founding, settled } = useFoundingAnswer(houseCardAllowed({ every, placement }));
  // Read once a gallery (a part opened since counts from the next gallery opened), and the day once
  const [tried] = useState(readTriedParts);
  const [day] = useState(houseCardDay);

  return useMemo(() => {
    if (!every || loading || !settled) return null;
    const seed = `${slotKey}@${day}`;
    const ours = (slot) => {
      const house = houseCardFor({ audience, founding, tried, seed, slot, only: fill ? houseCardCanFill : null });
      return { house, founding, audience, href: houseCardHref(house, { mapId, audience }), placement };
    };
    if (!offers.length) return { every, cardAt: (slot) => ours(slot) };
    // plannedTrip undefined: where the trip goes is still being fetched, and it may change the cards
    if (plannedTrip === undefined) return null;
    return {
      every,
      cardAt: (slot, around = []) => {
        const context = { plannedTrip, country, aroundCountry: mostCommonCountry(around) };
        const choice = chooseOffer(offers, choiceContext(placement, context), `${slotKey}#${slot}`);
        if (!choice) return ours(slot);
        return { offer: choice.offer, placement, href: offerClickUrl(choice.offer, { placement, ...linkForChoice(choice, context) }) };
      },
    };
  }, [every, offers, loading, audience, founding, settled, tried, day, slotKey, placement, country, plannedTrip, mapId, fill]);
}
