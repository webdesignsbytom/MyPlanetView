// Our own cards in the galleries' ad slots while no travel offer fills them (19 Dec 2026, the
// user's choice: the slots stay empty at launch, as affiliates only take a live site, but for one
// card, the founding members' price, for an Economy member in their own map's galleries, once a
// gallery). A real offer always wins: once any travel offer is live, these never show.
// The card's picture is a stand-in until the site's own pictures are taken
// (docs/design/SITE-PICTURES.md).
import { getFoundingOffer } from '@/api/plansApi';
import { formatPrice } from '@/utils/constants/plans';
import { FOUNDING_NAME, foundingOffered, foundingPrice, placesLeftText } from '@/utils/plans/foundingPlaces';
import foundingTempWebp from '@/assets/houseCards/founding-temp-480.webp';
import foundingTempAvif from '@/assets/houseCards/founding-temp-480.avif';

/** The gallery slot a house card may take: the first, so it shows at most once a gallery. */
export const HOUSE_CARD_SLOT = 0;

/** The founding card's picture (a stand-in: SITE-PICTURES.md "The founding members' card"). */
export const FOUNDING_CARD_PICTURE = Object.freeze({ webp: foundingTempWebp, avif: foundingTempAvif, temporary: true });

// GET /billing/founding's offer, asked once a visit (the count it says moves slowly)
let kept = null;

/** The founding offer (`{ places, left, currency, prices }` or null), fetched once a visit. */
export function loadFoundingOffer() {
  kept ??= getFoundingOffer().then(
    (answer) => answer?.founding ?? null,
    () => {
      // Not answered: asked again next time
      kept = null;
      return null;
    },
  );
  return kept;
}

/** Forget the kept offer (the tests). */
export const forgetFoundingOffer = () => {
  kept = null;
};

/**
 * Which of our own cards a gallery's ad slot shows: the founding members' card for the map's
 * owner (`isOwner`), in a photo gallery, when no travel offer is live and founding places are
 * left; else null. `every` is the slots' spacing (null for a paying viewer: no slots at all).
 */
export function houseCardFor({ every, placement, isOwner, offersLive, founding }) {
  if (!every || placement !== 'GALLERY' || !isOwner || offersLive) return null;
  return foundingOffered(founding) ? 'founding' : null;
}

/**
 * The founding card's words in `currency`: `{ title, price, left, label }`, the label for screen
 * readers, as the link's name.
 */
export function foundingCardWords(founding, currency) {
  const price = formatPrice(foundingPrice(founding, 'REGULAR', 'MONTH', currency), currency);
  const left = placesLeftText(founding);
  return {
    title: FOUNDING_NAME,
    price: `Business ${price} a month`,
    left,
    label: `From My Planet View: the ${FOUNDING_NAME.toLowerCase()}, Business for ${price} a month, ${left}. See the plans`,
  };
}
