// Our own adverts in the ad slots, wherever no partner offer fills one (19 Dec 2026, the user's
// choice: the founding members' price; 26 Dec 2026, "showing a variety of things"; since 29 Dec
// 2026 every slot and everyone who gets slots, the user: "we need to have no empty ad slots for
// going live", owners to see "more store product adverts", and the people a map is shared with
// "more adverts about prices/deals/features"). A partner offer comes first in any slot it fits.
// Each is a proper advert (29 Dec 2026, the user: "it needs a little info, a hook, good language
// and call to action buttons"): a hook, a line or two of what you get, and a button, with its
// picture made on the dev page /dev/house-cards (HouseCardLabPage) and photographed from there
// (images/src/tools/house-card-pictures.mjs).
// Only people who don't pay get slots (the server's `ads.every`), so nobody on Business is ever
// shown Business's card (29 Dec 2026, the user's rule); the plans' button says "Upgrade now".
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
import { signUpPath } from '@/utils/plans/signUpPlan';
import { slotHash } from '@/utils/offers/chooseOffer';
import foundingWebp from '@/assets/houseCards/founding-480.webp';
import foundingAvif from '@/assets/houseCards/founding-480.avif';
import businessWebp from '@/assets/houseCards/business-480.webp';
import businessAvif from '@/assets/houseCards/business-480.avif';
// Eight of the site's own travel photos, small (images/src/tools/house-card-photos.mjs; credited in
// utils/home/destinations.js), for the Business advert's spread
import photo804Webp from '@/assets/houseCards/photos/804-300.webp';
import photo804Avif from '@/assets/houseCards/photos/804-300.avif';
import photo512Webp from '@/assets/houseCards/photos/512-300.webp';
import photo512Avif from '@/assets/houseCards/photos/512-300.avif';
import photo410Webp from '@/assets/houseCards/photos/410-300.webp';
import photo410Avif from '@/assets/houseCards/photos/410-300.avif';
import photo882Webp from '@/assets/houseCards/photos/882-300.webp';
import photo882Avif from '@/assets/houseCards/photos/882-300.avif';
import photo840Webp from '@/assets/houseCards/photos/840-300.webp';
import photo840Avif from '@/assets/houseCards/photos/840-300.avif';
import photo740Webp from '@/assets/houseCards/photos/740-300.webp';
import photo740Avif from '@/assets/houseCards/photos/740-300.avif';
import photo504Webp from '@/assets/houseCards/photos/504-300.webp';
import photo504Avif from '@/assets/houseCards/photos/504-300.avif';
import photo250Webp from '@/assets/houseCards/photos/250-300.webp';
import photo250Avif from '@/assets/houseCards/photos/250-300.avif';
import firstClassWebp from '@/assets/houseCards/firstClass-480.webp';
import firstClassAvif from '@/assets/houseCards/firstClass-480.avif';
import yearlyWebp from '@/assets/houseCards/yearly-480.webp';
import yearlyAvif from '@/assets/houseCards/yearly-480.avif';
import trialWebp from '@/assets/houseCards/trial-480.webp';
import trialAvif from '@/assets/houseCards/trial-480.avif';
import ownMapWebp from '@/assets/houseCards/ownMap-480.webp';
import ownMapAvif from '@/assets/houseCards/ownMap-480.avif';
import shopPosterWebp from '@/assets/houseCards/shopPoster-480.webp';
import shopPosterAvif from '@/assets/houseCards/shopPoster-480.avif';
import shopFramedWebp from '@/assets/houseCards/shopFramed-480.webp';
import shopFramedAvif from '@/assets/houseCards/shopFramed-480.avif';
import shopCanvasWebp from '@/assets/houseCards/shopCanvas-480.webp';
import shopCanvasAvif from '@/assets/houseCards/shopCanvas-480.avif';
import shopMugWebp from '@/assets/houseCards/shopMug-480.webp';
import shopMugAvif from '@/assets/houseCards/shopMug-480.avif';
import shopPostcardWebp from '@/assets/houseCards/shopPostcard-480.webp';
import shopPostcardAvif from '@/assets/houseCards/shopPostcard-480.avif';
import giftWebp from '@/assets/houseCards/gift-480.webp';
import giftAvif from '@/assets/houseCards/gift-480.avif';
import dailyGameWebp from '@/assets/houseCards/dailyGame-480.webp';
import dailyGameAvif from '@/assets/houseCards/dailyGame-480.avif';
import compareWebp from '@/assets/houseCards/compare-480.webp';
import compareAvif from '@/assets/houseCards/compare-480.avif';
import challengesWebp from '@/assets/houseCards/challenges-480.webp';
import challengesAvif from '@/assets/houseCards/challenges-480.avif';
import passportWebp from '@/assets/houseCards/passport-480.webp';
import passportAvif from '@/assets/houseCards/passport-480.avif';
import bucketListWebp from '@/assets/houseCards/bucketList-480.webp';
import bucketListAvif from '@/assets/houseCards/bucketList-480.avif';
import scrapbookWebp from '@/assets/houseCards/scrapbook-480.webp';
import scrapbookAvif from '@/assets/houseCards/scrapbook-480.avif';
import tripsWebp from '@/assets/houseCards/trips-480.webp';
import tripsAvif from '@/assets/houseCards/trips-480.avif';
import importWebp from '@/assets/houseCards/import-480.webp';
import importAvif from '@/assets/houseCards/import-480.avif';

const art = (webp, avif) => Object.freeze({ webp, avif });

/** The founding card's picture. */
export const FOUNDING_CARD_PICTURE = art(foundingWebp, foundingAvif);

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

/** The plans' and deals' button for someone signed in. */
export const UPGRADE_ACTION = 'Upgrade now';

const BUSINESS = PLANS.REGULAR;
const FIRST_CLASS = PLANS.PREMIUM;
const ECONOMY = PLANS.FREE;

const money = (planId, interval, currency) => planPrice(planId, interval, currency);

/** "About four months free" in `currency`, from Business's prices; never empty. */
const yearlyHook = (currency) => {
  const words = monthsFreeWords({ MONTH: money('REGULAR', 'MONTH', currency), YEAR: money('REGULAR', 'YEAR', currency) });
  return words ? `${words[0].toUpperCase()}${words.slice(1)}` : 'Pay yearly and save';
};

/** Business's year against twelve months of it, in `currency`. */
const yearlyInfo = (currency) =>
  `Pay yearly and ${BUSINESS.name} is ${formatPrice(money('REGULAR', 'YEAR', currency), currency)} a year, not ${formatPrice(money('REGULAR', 'MONTH', currency) * 12, currency)}. First Class saves the same way.`;

/**
 * Every card but the founding one (FoundingCardTile draws that): its `kind` (its stamp's shade:
 * plan, shop, play, try, deal or join), the stamp in its corner, its `hook` (the headline), its
 * `info` (a line or two of what you get), its button (`cta`), where it goes (`to(mapId)`, the
 * owner's map's own page given its id), and its picture. `hook` and `info` may be functions of the
 * currency shown. Someone signed out gets `visitor`'s button and page when it has them, else for a
 * card needing an account (`needsAccount`) JOIN_ACTION and the sign-up page. A `try` card's key is
 * its part in utils/plans/triedParts.js.
 */
export const HOUSE_CARDS = Object.freeze({
  business: Object.freeze({
    kind: 'plan',
    stamp: BUSINESS.name,
    hook: 'More room for every trip',
    info: `${BUSINESS.name} keeps up to ${BUSINESS.limits.photosPerCountry} photos of every country on your map, with your full-size originals.`,
    // The pricing page's own list for Business (utils/data/pricingData.js); its viewers who don't
    // pay still see ads (every 24 photos), so "for you"
    points: [
      `${BUSINESS.limits.photosPerCountry} photos of each country, instead of ${ECONOMY.limits.photosPerCountry}`,
      'Your full-size originals, untouched, for posters and canvases',
      'No ad cards for you, on any map',
      'Postcards of landmarks, and of your own photos',
    ],
    cta: UPGRADE_ACTION,
    to: () => PRICING_PAGE_URL,
    visitor: Object.freeze({ cta: `Get ${BUSINESS.name}`, to: () => signUpPath('REGULAR') }),
    picture: art(businessWebp, businessAvif),
    // Lots of little photos, each tilted a little (29 Dec 2026, the user's wish), as the room it gives
    photos: [
      art(photo804Webp, photo804Avif),
      art(photo512Webp, photo512Avif),
      art(photo410Webp, photo410Avif),
      art(photo882Webp, photo882Avif),
      art(photo840Webp, photo840Avif),
      art(photo740Webp, photo740Avif),
      art(photo504Webp, photo504Avif),
      art(photo250Webp, photo250Avif),
    ],
    // Its price beside the button, as the pricing page gives it: a month, paid yearly
    pricePlan: BUSINESS.id,
  }),
  firstClass: Object.freeze({
    kind: 'plan',
    stamp: FIRST_CLASS.name,
    hook: 'Add the videos of your trips',
    info: `${FIRST_CLASS.limits.photosPerCountry.toLocaleString('en-GB')} photos and ${FIRST_CLASS.limits.videosPerCountry} videos a country, and no ads on your maps for anyone.`,
    cta: UPGRADE_ACTION,
    to: () => PRICING_PAGE_URL,
    visitor: Object.freeze({ cta: `Get ${FIRST_CLASS.name}`, to: () => signUpPath('PREMIUM') }),
    picture: art(firstClassWebp, firstClassAvif),
  }),
  yearly: Object.freeze({
    kind: 'deal',
    stamp: 'Deal',
    hook: yearlyHook,
    info: yearlyInfo,
    cta: UPGRADE_ACTION,
    to: () => PRICING_PAGE_URL,
    visitor: Object.freeze({ cta: 'See the prices', to: () => PRICING_PAGE_URL }),
    picture: art(yearlyWebp, yearlyAvif),
  }),
  trial: Object.freeze({
    kind: 'deal',
    stamp: 'Deal',
    hook: `${TRIAL_DAYS} days free`,
    info: `Sign up, then try ${BUSINESS.name} or ${FIRST_CLASS.name} free for ${TRIAL_DAYS} days. Cancel any time before it ends.`,
    cta: 'Sign up free',
    to: () => SIGN_UP_PAGE_URL,
    picture: art(trialWebp, trialAvif),
  }),
  ownMap: Object.freeze({
    kind: 'join',
    stamp: 'Free',
    hook: 'Make a map like this of your own',
    info: 'Mark the countries you’ve been to and keep your travel photos on them. Free, with nothing to install.',
    cta: JOIN_ACTION,
    to: () => SIGN_UP_PAGE_URL,
    picture: art(ownMapWebp, ownMapAvif),
  }),
  shopPoster: Object.freeze({
    kind: 'shop',
    stamp: 'Print shop',
    hook: 'Turn your memories into memorabilia',
    info: 'Choose any photo from your map and we’ll print it as a poster and post it to you, or straight to someone you love.',
    points: [
      'Thick matte paper, posted rolled in a tube',
      'Six sizes, from 21 × 30 cm up to 70 × 100 cm',
      'A gift for the family, sent with your own note',
      'Posted anywhere in the world, with tracking',
    ],
    cta: 'Shop posters',
    to: () => shopProductPath('poster'),
    picture: art(shopPosterWebp, shopPosterAvif),
    // Drawn as the shop page shows it (components/plans/HouseShopArt.jsx), not `picture`
    product: 'poster',
  }),
  shopFramed: Object.freeze({
    kind: 'shop',
    stamp: 'Print shop',
    hook: 'Your best trip, framed and ready to hang',
    info: 'Choose any photo from your map and we’ll print it, frame it and post it to you, or straight to someone you love.',
    points: [
      'Matte paper in a wooden frame, behind a clear front',
      'Black, white or oak frames, in five sizes',
      'A gift for the family, sent with your own note',
      'Posted anywhere in the world, with tracking',
    ],
    cta: 'Shop framed prints',
    to: () => shopProductPath('framed-poster'),
    picture: art(shopFramedWebp, shopFramedAvif),
    product: 'framed-poster',
  }),
  shopCanvas: Object.freeze({
    kind: 'shop',
    stamp: 'Print shop',
    hook: 'Hang your travels on the wall',
    info: 'Choose any photo from your map and we’ll print it on a canvas and post it to you, or straight to someone you love.',
    points: [
      'Stretched round a wooden frame, ready to hang',
      'Seven sizes, from 8 × 10 up to 24 × 36 inches',
      'A gift for the family, sent with your own note',
      'Posted anywhere in the world, with tracking',
    ],
    cta: 'Shop canvases',
    to: () => shopProductPath('canvas'),
    picture: art(shopCanvasWebp, shopCanvasAvif),
    product: 'canvas',
  }),
  shopMug: Object.freeze({
    kind: 'shop',
    stamp: 'Print shop',
    hook: 'Your travels with every cup of tea',
    info: 'Choose any photo from your map and we’ll print it on a mug and post it to you, or straight to someone you love.',
    points: [
      'A white glossy mug, your photo all the way round or on both sides',
      '11 oz for a normal cup of tea, 15 oz for a big one',
      'A gift for the family, sent with your own note',
      'Posted anywhere in the world, with tracking',
    ],
    cta: 'Shop mugs',
    to: () => shopProductPath('mug'),
    picture: art(shopMugWebp, shopMugAvif),
    product: 'mug',
  }),
  shopPostcard: Object.freeze({
    kind: 'shop',
    stamp: 'Print shop',
    hook: 'A postcard from your own trip',
    info: 'Choose any photo from your map and we’ll print it on a postcard and post it to you, or straight to someone you love.',
    points: [
      'Your photo on the front of a thick 4 × 6 inch card',
      'Room on the back to write your own message',
      'Send it to yourself, or straight to the family',
      'Posted anywhere in the world',
    ],
    cta: 'Shop postcards',
    to: () => shopProductPath('postcard'),
    picture: art(shopPostcardWebp, shopPostcardAvif),
    product: 'postcard',
  }),
  gift: Object.freeze({
    kind: 'shop',
    stamp: 'Gift',
    hook: 'Give a year of travel memories',
    info: `${BUSINESS.name} or ${FIRST_CLASS.name} as a gift, for the traveller in your family.`,
    cta: 'Buy a gift',
    to: () => GIFTS_PAGE_URL,
    picture: art(giftWebp, giftAvif),
  }),
  dailyGame: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    hook: 'Can you guess today’s landmark?',
    info: 'A new landmark every day. How many tries will it take you?',
    cta: 'Play now',
    to: () => DAILY_LANDMARK_PAGE_URL,
    picture: art(dailyGameWebp, dailyGameAvif),
  }),
  compare: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    hook: 'Who’s been to more countries?',
    info: 'Put your travels side by side with a friend’s and see who’s ahead.',
    cta: 'Compare now',
    to: () => VS_PAGE_URL,
    needsAccount: true,
    picture: art(compareWebp, compareAvif),
  }),
  challenges: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    hook: 'Race your friends to new countries',
    info: 'Set a challenge, like the most countries this year, and see who wins.',
    cta: 'Start a challenge',
    to: () => CHALLENGES_PAGE_URL,
    needsAccount: true,
    picture: art(challengesWebp, challengesAvif),
  }),
  passport: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    hook: 'A passport stamp for every country',
    info: 'Your map fills a passport with a stamp for each place you’ve been.',
    cta: 'Open your passport',
    to: (mapId) => (mapId ? mapPassportPath(mapId) : PASSPORT_PAGE_URL),
    needsAccount: true,
    picture: art(passportWebp, passportAvif),
  }),
  bucketList: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    hook: 'Start your travel bucket list',
    info: 'Things to see and do one day, ticked off as you go.',
    cta: 'Start your list',
    to: (mapId) => (mapId ? mapBucketListPath(mapId) : BUCKET_LIST_PAGE_URL),
    needsAccount: true,
    picture: art(bucketListWebp, bucketListAvif),
  }),
  scrapbook: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    hook: 'A scrapbook of every landmark',
    info: 'A page for each landmark you’ve seen, made from your own photos.',
    cta: 'Open your scrapbook',
    to: (mapId) => (mapId ? mapScrapbookPath(mapId) : SCRAPBOOK_PAGE_URL),
    needsAccount: true,
    picture: art(scrapbookWebp, scrapbookAvif),
  }),
  trips: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    hook: 'Plan your next trip',
    info: 'Its stops and dates on your map, with a countdown to the day you go.',
    cta: 'Plan a trip',
    to: (mapId) => (mapId ? mapTripsPath(mapId) : TRIPS_PAGE_URL),
    needsAccount: true,
    picture: art(tripsWebp, tripsAvif),
  }),
  import: Object.freeze({
    kind: 'try',
    stamp: 'Try it',
    hook: 'Already on Polarsteps?',
    info: 'Bring your trips over, with their photos and stories.',
    cta: 'Bring them over',
    to: (mapId) => importPath(mapId),
    needsAccount: true,
    picture: art(importWebp, importAvif),
  }),
});

const SHOP_CARDS = Object.freeze(['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard', 'gift']);
const PLAY_CARDS = Object.freeze(['dailyGame', 'compare', 'challenges']);
const TRY_CARDS = Object.freeze(['passport', 'bucketList', 'scrapbook', 'trips', 'import']);

/** Who's looking: the map's owner, else someone signed in, else someone signed out. */
export const houseAudience = ({ isOwner, signedIn }) => (isOwner ? 'owner' : signedIn ? 'member' : 'visitor');

/**
 * A card's words for `audience` in `currency`: `{ stamp, hook, info, cta, label }`, the label for
 * screen readers, as the link's name.
 */
export function houseCardWords(key, { audience = 'owner', currency = DEFAULT_CURRENCY } = {}) {
  const card = HOUSE_CARDS[key];
  const say = (words) => (typeof words === 'function' ? words(currency) : words);
  const hook = say(card.hook);
  const info = say(card.info);
  const cta = audience === 'visitor' ? (card.visitor?.cta ?? (card.needsAccount ? JOIN_ACTION : card.cta)) : card.cta;
  const points = card.points ?? [];
  return { stamp: card.stamp, hook, info, points, cta, label: `From My Planet View: ${hook}. ${info} ${points.map((point) => `${point}.`).join(' ')} ${cta}`.replace(/\s+/g, ' ') };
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
 * Where a card goes: for someone signed out, `visitor`'s page, else the sign-up page for a card
 * needing an account (the founding card: signing up for Business); else its own page, the owner's
 * map's own given `mapId` (the founding card: the Pricing page).
 */
export function houseCardHref(key, { mapId = null, audience = 'owner' } = {}) {
  if (key === 'founding') return audience === 'visitor' ? signUpPath('REGULAR') : PRICING_PAGE_URL;
  const card = HOUSE_CARDS[key];
  if (audience === 'visitor' && card.visitor) return card.visitor.to();
  if (audience === 'visitor' && card.needsAccount) return SIGN_UP_PAGE_URL;
  return card.to(audience === 'owner' ? mapId : null);
}

/** The day a gallery's cards are picked for, in the device's time zone ("2026-12-26"). */
export function houseCardDay(now = new Date()) {
  const pad = (n) => String(n).padStart(2, '0');
  return `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
}

/**
 * The founding card's words in `currency` for `audience`: `{ stamp, hook, info, cta, label }`, the
 * label for screen readers, as the link's name.
 */
export function foundingCardWords(founding, currency, audience = 'owner') {
  const price = formatPrice(foundingPrice(founding, 'REGULAR', 'MONTH', currency), currency);
  const left = placesLeftText(founding);
  const hook = FOUNDING_NAME;
  const info = `${BUSINESS.name} for ${price} a month, yours for as long as you keep paying. ${left[0].toUpperCase()}${left.slice(1)}.`;
  const cta = audience === 'visitor' ? 'Claim your place' : UPGRADE_ACTION;
  return { stamp: 'Founding', hook, info, cta, label: `From My Planet View: ${hook}. ${info} ${cta}` };
}
