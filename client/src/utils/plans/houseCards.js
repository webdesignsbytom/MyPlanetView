// Our own cards in the galleries' ad slots while no travel offer fills them (19 Dec 2026, the
// user's choice: the slots stay empty at launch, as affiliates only take a live site, but for our
// own card, for an Economy member in their own map's galleries, once a gallery). A real offer
// always wins: once any travel offer is live, these never show.
// Since 26 Dec 2026 (the user's wish: "showing a variety of things") the card takes turns between
// four kinds, a quarter each: the plans (the founding members' price while places are left, then
// what Business gives), the shop and gifts, things to play, and the parts of a map not yet opened in
// this browser (utils/plans/triedParts.js). Each gallery's card is picked from its name and the day.
// The cards' pictures are stand-ins until the site's own pictures are taken
// (docs/design/SITE-PICTURES.md).
import { getFoundingOffer } from '@/api/plansApi';
import {
  CHALLENGES_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  GIFTS_PAGE_URL,
  PRICING_PAGE_URL,
  SHOP_PAGE_URL,
  VS_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  PASSPORT_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  TRIPS_PAGE_URL,
  importPath,
  mapBucketListPath,
  mapPassportPath,
  mapScrapbookPath,
  mapTripsPath,
} from '@/utils/constants/routes';
import { PLANS, formatPrice } from '@/utils/constants/plans';
import { FOUNDING_NAME, foundingOffered, foundingPrice, placesLeftText } from '@/utils/plans/foundingPlaces';
import { slotHash } from '@/utils/offers/chooseOffer';
import foundingTempWebp from '@/assets/houseCards/founding-temp-480.webp';
import foundingTempAvif from '@/assets/houseCards/founding-temp-480.avif';
import businessTempWebp from '@/assets/houseCards/business-temp-480.webp';
import businessTempAvif from '@/assets/houseCards/business-temp-480.avif';
import shopTempWebp from '@/assets/houseCards/shop-temp-480.webp';
import shopTempAvif from '@/assets/houseCards/shop-temp-480.avif';
import giftTempWebp from '@/assets/houseCards/gift-temp-480.webp';
import giftTempAvif from '@/assets/houseCards/gift-temp-480.avif';
import dailyGameTempWebp from '@/assets/houseCards/dailyGame-temp-480.webp';
import dailyGameTempAvif from '@/assets/houseCards/dailyGame-temp-480.avif';
import compareTempWebp from '@/assets/houseCards/compare-temp-480.webp';
import compareTempAvif from '@/assets/houseCards/compare-temp-480.avif';
import challengesTempWebp from '@/assets/houseCards/challenges-temp-480.webp';
import challengesTempAvif from '@/assets/houseCards/challenges-temp-480.avif';
import passportTempWebp from '@/assets/houseCards/passport-temp-480.webp';
import passportTempAvif from '@/assets/houseCards/passport-temp-480.avif';
import bucketListTempWebp from '@/assets/houseCards/bucketList-temp-480.webp';
import bucketListTempAvif from '@/assets/houseCards/bucketList-temp-480.avif';
import scrapbookTempWebp from '@/assets/houseCards/scrapbook-temp-480.webp';
import scrapbookTempAvif from '@/assets/houseCards/scrapbook-temp-480.avif';
import tripsTempWebp from '@/assets/houseCards/trips-temp-480.webp';
import tripsTempAvif from '@/assets/houseCards/trips-temp-480.avif';
import importTempWebp from '@/assets/houseCards/import-temp-480.webp';
import importTempAvif from '@/assets/houseCards/import-temp-480.avif';

/** The gallery slot a house card may take: the first, so it shows at most once a gallery. */
export const HOUSE_CARD_SLOT = 0;

const stand = (webp, avif) => Object.freeze({ webp, avif, temporary: true });

/** The founding card's picture (a stand-in: SITE-PICTURES.md "The founding members' card"). */
export const FOUNDING_CARD_PICTURE = stand(foundingTempWebp, foundingTempAvif);

/** The kinds the cards take turns between, a quarter of the turns each. */
export const HOUSE_CARD_KINDS = Object.freeze(['plan', 'shop', 'play', 'try']);

const BUSINESS = PLANS.REGULAR;
const ECONOMY = PLANS.FREE;

/**
 * Every card but the founding one (FoundingCardTile draws that): its kind, the stamp in its
 * corner, its words, the link's last words, where it goes (`to(mapId)`), and its stand-in picture.
 * A `try` card's key is its part in utils/plans/triedParts.js.
 */
export const HOUSE_CARDS = Object.freeze({
  business: Object.freeze({
    kind: 'plan',
    stamp: BUSINESS.name,
    title: `${BUSINESS.limits.photosPerCountry} photos a country`,
    // Its viewers who don't pay still see ads (every 24 photos), so "for you"
    line: `Not ${ECONOMY.limits.photosPerCountry}, your originals kept, no ads for you`,
    action: 'See the plans',
    to: () => PRICING_PAGE_URL,
    picture: stand(businessTempWebp, businessTempAvif),
  }),
  shop: Object.freeze({
    kind: 'shop',
    stamp: 'Shop',
    title: 'Your photos, printed',
    line: 'Posters, canvases, mugs and postcards',
    action: 'Open the shop',
    to: () => SHOP_PAGE_URL,
    picture: stand(shopTempWebp, shopTempAvif),
  }),
  gift: Object.freeze({
    kind: 'shop',
    stamp: 'Gift',
    title: 'Give a year of travel',
    line: 'Business or First Class, as a gift',
    action: 'See the gifts',
    to: () => GIFTS_PAGE_URL,
    picture: stand(giftTempWebp, giftTempAvif),
  }),
  dailyGame: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    title: 'Guess today’s landmark',
    line: 'A new one every day',
    action: 'Play the daily landmark',
    to: () => DAILY_LANDMARK_PAGE_URL,
    picture: stand(dailyGameTempWebp, dailyGameTempAvif),
  }),
  compare: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    title: 'Compare your travels',
    line: 'You and your friends, side by side',
    action: 'Start a comparison',
    to: () => VS_PAGE_URL,
    picture: stand(compareTempWebp, compareTempAvif),
  }),
  challenges: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    title: 'Challenge your friends',
    line: 'Most countries this year, and more',
    action: 'See the challenges',
    to: () => CHALLENGES_PAGE_URL,
    picture: stand(challengesTempWebp, challengesTempAvif),
  }),
  passport: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Your passport',
    line: 'A stamp for every country',
    action: 'Open your passport',
    to: (mapId) => (mapId ? mapPassportPath(mapId) : PASSPORT_PAGE_URL),
    picture: stand(passportTempWebp, passportTempAvif),
  }),
  bucketList: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Your bucket list',
    line: 'Things to do one day, ticked off',
    action: 'Open your bucket list',
    to: (mapId) => (mapId ? mapBucketListPath(mapId) : BUCKET_LIST_PAGE_URL),
    picture: stand(bucketListTempWebp, bucketListTempAvif),
  }),
  scrapbook: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Your scrapbook',
    line: 'A page for every landmark you’ve seen',
    action: 'Open your scrapbook',
    to: (mapId) => (mapId ? mapScrapbookPath(mapId) : SCRAPBOOK_PAGE_URL),
    picture: stand(scrapbookTempWebp, scrapbookTempAvif),
  }),
  trips: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Plan your next trip',
    line: 'Its stops and dates, on your map',
    action: 'Open your trips',
    to: (mapId) => (mapId ? mapTripsPath(mapId) : TRIPS_PAGE_URL),
    picture: stand(tripsTempWebp, tripsTempAvif),
  }),
  import: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Bring your Polarsteps trips',
    line: 'Their photos and stories too',
    action: 'Bring them over',
    to: (mapId) => importPath(mapId),
    picture: stand(importTempWebp, importTempAvif),
  }),
});

/** A card's words: `{ stamp, title, line, label }`, the label for screen readers, as the link's name. */
export function houseCardWords(key) {
  const card = HOUSE_CARDS[key];
  return { stamp: card.stamp, title: card.title, line: card.line, label: `From My Planet View: ${card.title}. ${card.line}. ${card.action}` };
}

/**
 * The cards a gallery may show, by kind: `{ plan, shop, play, try }`, each a list of keys. The plan
 * is the founding card while places are left, else Business's; a `try` card goes once its part is
 * in `tried` (utils/plans/triedParts.js).
 */
export function houseCardsByKind({ founding, tried = new Set() }) {
  const byKind = { plan: [foundingOffered(founding) ? 'founding' : 'business'], shop: [], play: [], try: [] };
  for (const [key, card] of Object.entries(HOUSE_CARDS)) {
    if (card.kind === 'plan' || (card.kind === 'try' && tried.has(key))) continue;
    byKind[card.kind].push(key);
  }
  return byKind;
}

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

/** Whether a gallery's ad slot may hold our own card: the map's owner's photo gallery, no travel offer live. */
export const houseCardAllowed = ({ every, placement, isOwner, offersLive }) => Boolean(every) && placement === 'GALLERY' && Boolean(isOwner) && !offersLive;

/**
 * Which of our own cards a gallery's ad slot shows (a key: 'founding' or one of HOUSE_CARDS), for
 * the map's owner (`isOwner`), in a photo gallery, when no travel offer is live; else null. `every`
 * is the slots' spacing (null for a paying viewer: no slots at all). A kind is picked first, then a
 * card of it, both from `seed` (the gallery's name and the day), so the same gallery shows the same
 * card all day.
 */
export function houseCardFor({ every, placement, isOwner, offersLive, founding, tried, seed = '' }) {
  if (!houseCardAllowed({ every, placement, isOwner, offersLive })) return null;
  const byKind = houseCardsByKind({ founding, tried });
  const kinds = HOUSE_CARD_KINDS.filter((kind) => byKind[kind].length);
  const cards = byKind[kinds[slotHash(`${seed}#kind`) % kinds.length]];
  return cards[slotHash(`${seed}#card`) % cards.length];
}

/** Where a card goes: the Pricing page for the founding card, else its own page (a map's own, given `mapId`). */
export const houseCardHref = (key, mapId = null) => (key === 'founding' ? PRICING_PAGE_URL : HOUSE_CARDS[key].to(mapId));

/** The day a gallery's card is picked for, in the device's time zone ("2026-12-26"). */
export function houseCardDay(now = new Date()) {
  const pad = (n) => String(n).padStart(2, '0');
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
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
