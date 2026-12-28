// Our own cards in the ad slots, wherever no partner offer fills one (19 Dec 2026, the user's
// choice: the founding members' price; 26 Dec 2026, "showing a variety of things"; since 29 Dec
// 2026 every slot and everyone who gets slots, the user: "we need to have no empty ad slots for
// going live", owners to see "more store product adverts", and the people a map is shared with
// "more adverts about prices/deals/features"). A partner offer comes first in any slot it fits.
// Only people who don't pay get slots (the server's `ads.every`), so nobody on Business is ever
// shown Business's card (29 Dec 2026, the user's rule).
// Who's looking decides the cards (`audience`, houseAudience):
// - `owner`, the map's owner (on the free plan): the shop's products and gifts, half the turns, then
//   the plans, things to play and the parts of their map not yet opened in this browser
//   (utils/plans/triedParts.js);
// - `member`, someone signed in looking at another person's map: the plans, deals (paying yearly,
//   a gift) and things to try, on their own map;
// - `visitor`, someone signed out (a share link): the plans, deals (paying yearly, the free trial, a
//   gift) and what the site does, each needing an account opening the sign-up page.
// A gallery's slots take its audience's kinds in turn, and each kind's cards in an order shuffled
// from the gallery's name and the day, so no card comes twice before the rest of its kind has
// shown, and a gallery keeps its cards all day.
// The cards' pictures are stand-ins until the site's own pictures are taken
// (docs/design/SITE-PICTURES.md).
import { getFoundingOffer } from '@/api/plansApi';
import {
  CHALLENGES_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  GIFTS_PAGE_URL,
  PRICING_PAGE_URL,
  SIGN_UP_PAGE_URL,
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
  shopProductPath,
} from '@/utils/constants/routes';
import { DEFAULT_CURRENCY, PLANS, formatPrice, planPrice } from '@/utils/constants/plans';
import { FOUNDING_NAME, foundingOffered, foundingPrice, placesLeftText } from '@/utils/plans/foundingPlaces';
import { monthsFreeWords } from '@/utils/plans/billing';
import { TRIAL_DAYS } from '@/utils/plans/trials';
import { slotHash } from '@/utils/offers/chooseOffer';
import foundingTempWebp from '@/assets/houseCards/founding-temp-480.webp';
import foundingTempAvif from '@/assets/houseCards/founding-temp-480.avif';
import businessTempWebp from '@/assets/houseCards/business-temp-480.webp';
import businessTempAvif from '@/assets/houseCards/business-temp-480.avif';
import firstClassTempWebp from '@/assets/houseCards/firstClass-temp-480.webp';
import firstClassTempAvif from '@/assets/houseCards/firstClass-temp-480.avif';
import yearlyTempWebp from '@/assets/houseCards/yearly-temp-480.webp';
import yearlyTempAvif from '@/assets/houseCards/yearly-temp-480.avif';
import trialTempWebp from '@/assets/houseCards/trial-temp-480.webp';
import trialTempAvif from '@/assets/houseCards/trial-temp-480.avif';
import ownMapTempWebp from '@/assets/houseCards/ownMap-temp-480.webp';
import ownMapTempAvif from '@/assets/houseCards/ownMap-temp-480.avif';
import shopPosterTempWebp from '@/assets/houseCards/shopPoster-temp-480.webp';
import shopPosterTempAvif from '@/assets/houseCards/shopPoster-temp-480.avif';
import shopFramedTempWebp from '@/assets/houseCards/shopFramed-temp-480.webp';
import shopFramedTempAvif from '@/assets/houseCards/shopFramed-temp-480.avif';
import shopCanvasTempWebp from '@/assets/houseCards/shopCanvas-temp-480.webp';
import shopCanvasTempAvif from '@/assets/houseCards/shopCanvas-temp-480.avif';
import shopMugTempWebp from '@/assets/houseCards/shopMug-temp-480.webp';
import shopMugTempAvif from '@/assets/houseCards/shopMug-temp-480.avif';
import shopPostcardTempWebp from '@/assets/houseCards/shopPostcard-temp-480.webp';
import shopPostcardTempAvif from '@/assets/houseCards/shopPostcard-temp-480.avif';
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

const stand = (webp, avif) => Object.freeze({ webp, avif, temporary: true });

/** The founding card's picture (a stand-in: SITE-PICTURES.md "The founding members' card"). */
export const FOUNDING_CARD_PICTURE = stand(foundingTempWebp, foundingTempAvif);

/** Who a gallery's cards are for: the map's owner, someone signed in, someone signed out. */
export const HOUSE_AUDIENCES = Object.freeze(['owner', 'member', 'visitor']);

/**
 * Each audience's kinds, in the order a gallery's slots take them (from a turn picked by the
 * gallery): a kind named more often comes more often, so the shop has half an owner's turns.
 */
export const HOUSE_CARD_TURNS = Object.freeze({
  owner: Object.freeze(['shop', 'plan', 'shop', 'play', 'shop', 'try']),
  member: Object.freeze(['plan', 'feature', 'deal']),
  visitor: Object.freeze(['plan', 'feature', 'deal']),
});

/** The ad placements our own cards may fill: a photo gallery's slots and a slideshow's end card. */
export const HOUSE_CARD_PLACEMENTS = Object.freeze(['GALLERY', 'SLIDESHOW']);

/** A card needing an account says this to someone signed out, and opens the sign-up page. */
export const JOIN_ACTION = 'Make your free map';

const BUSINESS = PLANS.REGULAR;
const FIRST_CLASS = PLANS.PREMIUM;
const ECONOMY = PLANS.FREE;

/** "About four months free" in `currency`, from Business's prices; never empty. */
const yearlyTitle = (currency) => {
  const words = monthsFreeWords({ MONTH: planPrice('REGULAR', 'MONTH', currency), YEAR: planPrice('REGULAR', 'YEAR', currency) });
  return words ? `${words[0].toUpperCase()}${words.slice(1)}` : 'Pay yearly and save';
};

/**
 * Every card but the founding one (FoundingCardTile draws that): its `kind` (its stamp's shade:
 * plan, shop, play, try, deal or join), the stamp in its corner, its words (a `title` may be
 * a function of the currency shown), the link's last words, where it goes (`to(mapId)`, the
 * owner's map's own page given its id), whether it takes an account (`needsAccount`: signed out,
 * JOIN_ACTION and the sign-up page instead), and its stand-in picture. A `try` card's key is its
 * part in utils/plans/triedParts.js.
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
  firstClass: Object.freeze({
    kind: 'plan',
    stamp: FIRST_CLASS.name,
    title: 'Videos of your trips too',
    line: `${FIRST_CLASS.limits.photosPerCountry.toLocaleString('en-GB')} photos and ${FIRST_CLASS.limits.videosPerCountry} videos a country`,
    action: 'See the plans',
    to: () => PRICING_PAGE_URL,
    picture: stand(firstClassTempWebp, firstClassTempAvif),
  }),
  yearly: Object.freeze({
    kind: 'deal',
    stamp: 'Deal',
    title: yearlyTitle,
    line: `Paying yearly for ${BUSINESS.name} or ${FIRST_CLASS.name}`,
    action: 'See the plans',
    to: () => PRICING_PAGE_URL,
    picture: stand(yearlyTempWebp, yearlyTempAvif),
  }),
  trial: Object.freeze({
    kind: 'deal',
    stamp: 'Deal',
    title: `${TRIAL_DAYS} days free`,
    line: `Try ${BUSINESS.name} or ${FIRST_CLASS.name} first`,
    action: 'See the plans',
    to: () => PRICING_PAGE_URL,
    picture: stand(trialTempWebp, trialTempAvif),
  }),
  ownMap: Object.freeze({
    kind: 'join',
    stamp: 'Free',
    title: 'Your own world map',
    line: 'Your travel photos on the countries you’ve been to',
    action: JOIN_ACTION,
    to: () => SIGN_UP_PAGE_URL,
    picture: stand(ownMapTempWebp, ownMapTempAvif),
  }),
  shopPoster: Object.freeze({
    kind: 'shop',
    stamp: 'Shop',
    title: 'Your photo as a poster',
    line: 'On thick matte paper',
    action: 'See the poster',
    to: () => shopProductPath('poster'),
    picture: stand(shopPosterTempWebp, shopPosterTempAvif),
  }),
  shopFramed: Object.freeze({
    kind: 'shop',
    stamp: 'Shop',
    title: 'Your photo, framed',
    line: 'In a wooden frame, ready to hang',
    action: 'See the framed poster',
    to: () => shopProductPath('framed-poster'),
    picture: stand(shopFramedTempWebp, shopFramedTempAvif),
  }),
  shopCanvas: Object.freeze({
    kind: 'shop',
    stamp: 'Shop',
    title: 'Your photo on canvas',
    line: 'Stretched round a wooden frame',
    action: 'See the canvas',
    to: () => shopProductPath('canvas'),
    picture: stand(shopCanvasTempWebp, shopCanvasTempAvif),
  }),
  shopMug: Object.freeze({
    kind: 'shop',
    stamp: 'Shop',
    title: 'Your photo on a mug',
    line: 'All the way round, or on each side',
    action: 'See the mug',
    to: () => shopProductPath('mug'),
    picture: stand(shopMugTempWebp, shopMugTempAvif),
  }),
  shopPostcard: Object.freeze({
    kind: 'shop',
    stamp: 'Shop',
    title: 'Your photo as a postcard',
    line: 'With room to write on the back',
    action: 'See the postcard',
    to: () => shopProductPath('postcard'),
    picture: stand(shopPostcardTempWebp, shopPostcardTempAvif),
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
    needsAccount: true,
    picture: stand(compareTempWebp, compareTempAvif),
  }),
  challenges: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    title: 'Challenge your friends',
    line: 'Most countries this year, and more',
    action: 'See the challenges',
    to: () => CHALLENGES_PAGE_URL,
    needsAccount: true,
    picture: stand(challengesTempWebp, challengesTempAvif),
  }),
  passport: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Your passport',
    line: 'A stamp for every country',
    action: 'Open your passport',
    to: (mapId) => (mapId ? mapPassportPath(mapId) : PASSPORT_PAGE_URL),
    needsAccount: true,
    picture: stand(passportTempWebp, passportTempAvif),
  }),
  bucketList: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Your bucket list',
    line: 'Things to do one day, ticked off',
    action: 'Open your bucket list',
    to: (mapId) => (mapId ? mapBucketListPath(mapId) : BUCKET_LIST_PAGE_URL),
    needsAccount: true,
    picture: stand(bucketListTempWebp, bucketListTempAvif),
  }),
  scrapbook: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Your scrapbook',
    line: 'A page for every landmark you’ve seen',
    action: 'Open your scrapbook',
    to: (mapId) => (mapId ? mapScrapbookPath(mapId) : SCRAPBOOK_PAGE_URL),
    needsAccount: true,
    picture: stand(scrapbookTempWebp, scrapbookTempAvif),
  }),
  trips: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Plan your next trip',
    line: 'Its stops and dates, on your map',
    action: 'Open your trips',
    to: (mapId) => (mapId ? mapTripsPath(mapId) : TRIPS_PAGE_URL),
    needsAccount: true,
    picture: stand(tripsTempWebp, tripsTempAvif),
  }),
  import: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    title: 'Bring your Polarsteps trips',
    line: 'Their photos and stories too',
    action: 'Bring them over',
    to: (mapId) => importPath(mapId),
    needsAccount: true,
    picture: stand(importTempWebp, importTempAvif),
  }),
});

const SHOP_CARDS = Object.freeze(['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard', 'gift']);
const PLAY_CARDS = Object.freeze(['dailyGame', 'compare', 'challenges']);
const TRY_CARDS = Object.freeze(['passport', 'bucketList', 'scrapbook', 'trips', 'import']);

/** Who's looking: the map's owner, else someone signed in, else someone signed out. */
export const houseAudience = ({ isOwner, signedIn }) => (isOwner ? 'owner' : signedIn ? 'member' : 'visitor');

/**
 * A card's words for `audience` in `currency`: `{ stamp, title, line, label }`, the label for screen
 * readers, as the link's name.
 */
export function houseCardWords(key, { audience = 'owner', currency = DEFAULT_CURRENCY } = {}) {
  const card = HOUSE_CARDS[key];
  const title = typeof card.title === 'function' ? card.title(currency) : card.title;
  const action = audience === 'visitor' && card.needsAccount ? JOIN_ACTION : card.action;
  return { stamp: card.stamp, title, line: card.line, label: `From My Planet View: ${title}. ${card.line}. ${action}` };
}

/**
 * The cards a gallery may show `audience`, by kind (HOUSE_CARD_TURNS' kinds), each a list of keys.
 * The plans are the founding card while places are left, else Business's, and First Class's; a
 * `try` card goes once its part is in `tried` (utils/plans/triedParts.js), but never for someone
 * signed out, who has no map to have opened it on.
 */
export function houseCardsByKind({ audience = 'owner', founding = null, tried = new Set() }) {
  const plan = [foundingOffered(founding) ? 'founding' : 'business', 'firstClass'];
  const untried = TRY_CARDS.filter((key) => !tried.has(key));
  if (audience === 'owner') return { shop: [...SHOP_CARDS], plan, play: [...PLAY_CARDS], try: untried };
  if (audience === 'member') return { plan, deal: ['yearly', 'gift'], feature: [...PLAY_CARDS, ...untried] };
  return { plan, deal: ['yearly', 'trial', 'gift'], feature: ['ownMap', ...PLAY_CARDS, ...TRY_CARDS] };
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

/** Whether an ad slot may hold our own card: there are slots (`every`), in a gallery or a slideshow. */
export const houseCardAllowed = ({ every, placement }) => Boolean(every) && HOUSE_CARD_PLACEMENTS.includes(placement);

/**
 * Which of our own cards slot number `slot` (0, 1, …) of a gallery shows `audience` (a key:
 * 'founding' or one of HOUSE_CARDS). The slots take the audience's kinds in turn from a turn picked
 * by `seed` (the gallery's name and the day), and each kind's cards in an order shuffled by it, so
 * the same gallery shows the same cards all day and no card comes twice before the rest of its kind.
 */
export function houseCardFor({ audience = 'owner', founding = null, tried, seed = '', slot = 0 }) {
  const byKind = houseCardsByKind({ audience, founding, tried });
  const turns = HOUSE_CARD_TURNS[audience].filter((kind) => byKind[kind].length);
  const first = slotHash(`${seed}#turn`) % turns.length;
  const kind = turns[(first + slot) % turns.length];
  // How many slots before this one took the same kind: this one takes its next card
  let before = 0;
  for (let i = 0; i < slot; i++) if (turns[(first + i) % turns.length] === kind) before += 1;
  const cards = [...byKind[kind]].sort((a, b) => slotHash(`${seed}#${a}`) - slotHash(`${seed}#${b}`));
  return cards[before % cards.length];
}

/**
 * Where a card goes: the Pricing page for the founding card; for someone signed out, the sign-up
 * page for a card needing an account; else its own page, the owner's map's own given `mapId`.
 */
export function houseCardHref(key, { mapId = null, audience = 'owner' } = {}) {
  if (key === 'founding') return PRICING_PAGE_URL;
  const card = HOUSE_CARDS[key];
  if (audience === 'visitor' && card.needsAccount) return SIGN_UP_PAGE_URL;
  return card.to(audience === 'owner' ? mapId : null);
}

/** The day a gallery's cards are picked for, in the device's time zone ("2026-12-26"). */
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
