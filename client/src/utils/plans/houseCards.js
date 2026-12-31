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
import { DEFAULT_CURRENCY, FOUNDING_PLACES, PLANS, formatPrice, planPrice } from '@/utils/constants/plans';
import { FOUNDING_NAME, foundingOffered, foundingPrice, placesLeftText } from '@/utils/plans/foundingPlaces';
import { monthsFreeWords, perMonthPrice } from '@/utils/plans/billing';
import { TRIAL_DAYS } from '@/utils/plans/trials';
import { ABOUT_NUMBERS } from '@/utils/data/aboutData';
import { homeHeroTickets } from '@/utils/data/homeData';
import { signUpPath } from '@/utils/plans/signUpPlan';
import { slotHash } from '@/utils/offers/chooseOffer';
import { MUG_LAYOUTS, SHOP_FRAMES, shopProductFor } from '@/utils/shop/shopProducts';
import { BUCKET_PHOTOS_MAX } from '@/utils/bucketList/bucketRules';
import foundingWebp from '@/assets/houseCards/founding-480.webp';
import foundingAvif from '@/assets/houseCards/founding-480.avif';
import businessWebp from '@/assets/houseCards/business-480.webp';
import businessAvif from '@/assets/houseCards/business-480.avif';
// The site's own travel photos, small (images/src/tools/house-card-photos.mjs; credited in
// utils/home/destinations.js): eight for the Business advert's spread, four for First Class's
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
import photo360Webp from '@/assets/houseCards/photos/360-300.webp';
import photo360Avif from '@/assets/houseCards/photos/360-300.avif';
import photo484Webp from '@/assets/houseCards/photos/484-300.webp';
import photo484Avif from '@/assets/houseCards/photos/484-300.avif';
import photo818Webp from '@/assets/houseCards/photos/818-300.webp';
import photo818Avif from '@/assets/houseCards/photos/818-300.avif';
import photo554Webp from '@/assets/houseCards/photos/554-300.webp';
import photo554Avif from '@/assets/houseCards/photos/554-300.avif';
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
import scrapTajMahal from '@/assets/map/landmarkModelsNoShadow/taj-mahal-320.webp';
import scrapEiffelTower from '@/assets/map/landmarkModelsNoShadow/eiffel-tower-320.webp';
import scrapStatueOfLiberty from '@/assets/map/landmarkModelsNoShadow/statue-of-liberty-320.webp';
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
// Lots of little photos, each tilted a little (29 Dec 2026, the user's wish), as the room a plan
// gives: Business's eight; First Class's four, two of them its videos
const BUSINESS_PHOTOS = Object.freeze([
  art(photo804Webp, photo804Avif),
  art(photo512Webp, photo512Avif),
  art(photo410Webp, photo410Avif),
  art(photo882Webp, photo882Avif),
  art(photo840Webp, photo840Avif),
  art(photo740Webp, photo740Avif),
  art(photo504Webp, photo504Avif),
  art(photo250Webp, photo250Avif),
]);
const FIRST_CLASS_PHOTOS = Object.freeze([
  art(photo360Webp, photo360Avif),
  Object.freeze({ ...art(photo484Webp, photo484Avif), video: true }),
  art(photo818Webp, photo818Avif),
  Object.freeze({ ...art(photo554Webp, photo554Avif), video: true }),
]);

// The passport's country stamps (the map's loading screen's, as the passport page's top has them;
// none of that top's four), no two side by side in one ink
const PASSPORT_STAMPS = Object.freeze([
  { code: 'JP', ink: 'deep', rotate: -8 },
  { code: 'IT', ink: 'green', rotate: 6 },
  { code: 'BR', ink: 'orange', rotate: -4 },
  { code: 'KE', ink: 'deep', rotate: 8 },
  { code: 'PE', ink: 'orange', rotate: -6 },
  { code: 'IS', ink: 'green', rotate: 5 },
]);

/** A plan's yearly price a month, in `currency` ("£4.00"), as the pricing card gives it. */
const monthOfYear = (planId, currency) => perMonthPrice(money(planId, 'YEAR', currency), currency);
const PAID_YEARLY = 'a month, paid yearly';

// A shop product's facts for its advert's stub (utils/shop/shopProducts.js): how many sizes, its
// longest side at the biggest (in cm), and its sizes as the shop writes them
const shopSizes = (key) => [...new Set(shopProductFor(key).variants.map((variant) => variant.size))];
const longestCm = (key) => Math.max(...shopProductFor(key).variants.map((variant) => Math.max(variant.widthCm, variant.heightCm)));

// A shop advert's ticket: its product drawn as the shop draws it, its price the catalogue's
// (HouseCardTile hands it over as `amount`); the looks taking turns along the shop's cards (31 Dec 2026)
const shopTicket = (theme, corner, product, stats) => () => ({ theme, corner, art: { product }, stats });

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
    photos: BUSINESS_PHOTOS,
    // Its price beside the button, as the pricing page gives it: a month, paid yearly
    pricePlan: BUSINESS.id,
    // Drawn as a share card's ticket (components/plans/HouseCardTicket.jsx; 29 Dec 2026, the user's
    // wish: "try another version ... in this style", then the set in the three looks in turn): its
    // look, its class in the top corner, its picture, the points the stub's numbers don't give, the
    // numbers, as the share card's, and its price. In First Class's "Admit one" look (the user, 31 Dec
    // 2026: "unify the styles to be like these")
    ticket: (currency) => ({
      theme: 'admit',
      corner: `${BUSINESS.name} class`,
      art: { photos: BUSINESS_PHOTOS },
      points: [
        'Your full-size originals, untouched, for posters and canvases',
        'Postcards of landmarks, and of your own photos',
        'Silver lettering and a pressed frame on your passport’s cover',
        'Fewer ad cards for the people you share your map with',
      ],
      stats: [
        { value: String(BUSINESS.limits.photosPerCountry), label: 'Photos a country' },
        { value: String(BUSINESS.limits.photoShows), label: 'Slideshows' },
        { value: '0', label: 'Ads for you' },
      ],
      amount: monthOfYear(BUSINESS.id, currency),
      note: PAID_YEARLY,
    }),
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
    // The pricing page's list for First Class (utils/data/pricingData.js)
    ticket: (currency) => ({
      theme: 'admit',
      corner: FIRST_CLASS.name,
      art: { photos: FIRST_CLASS_PHOTOS },
      points: [
        'Videos of your trips, beside the photos',
        `${FIRST_CLASS.limits.photoShows} saved slideshows on each map, each with a link to share`,
        'A gold foil frame and gilt page edges on your passport',
        `Everything in ${BUSINESS.name}, with your full-size originals`,
      ],
      stats: [
        { value: FIRST_CLASS.limits.photosPerCountry.toLocaleString('en-GB'), label: 'Photos a country' },
        { value: String(FIRST_CLASS.limits.videosPerCountry), label: 'Videos a country' },
        { value: '0', label: 'Ads for anyone' },
      ],
      amount: monthOfYear(FIRST_CLASS.id, currency),
      note: PAID_YEARLY,
    }),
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
    ticket: (currency) => {
      const month = money(BUSINESS.id, 'MONTH', currency);
      const year = money(BUSINESS.id, 'YEAR', currency);
      const yearOf = (plan) => `${plan.name}: ${formatPrice(money(plan.id, 'YEAR', currency), currency)} a year, not ${formatPrice(money(plan.id, 'MONTH', currency) * 12, currency)}`;
      return {
        theme: 'cream',
        corner: 'Pay yearly',
        art: { postmark: { top: 'PAY YEARLY', bottom: 'AND SAVE', middle: 'plane' } },
        points: [yearOf(BUSINESS), yearOf(FIRST_CLASS), 'One payment a year, nothing to remember each month', 'Your full-size originals and no ad cards for you, on either plan'],
        stats: [
          { value: formatPrice(year, currency), label: 'A year' },
          { value: monthOfYear(BUSINESS.id, currency), label: 'A month' },
          { value: String(Math.round((month * 12 - year) / month)), label: 'Months free' },
        ],
      };
    },
  }),
  trial: Object.freeze({
    kind: 'deal',
    stamp: 'Deal',
    hook: `${TRIAL_DAYS} days free`,
    info: `Sign up, then try ${BUSINESS.name} or ${FIRST_CLASS.name} free for ${TRIAL_DAYS} days. Cancel any time before it ends.`,
    cta: 'Sign up free',
    to: () => SIGN_UP_PAGE_URL,
    picture: art(trialWebp, trialAvif),
    // As the pricing page's question about trying a plan says (utils/data/pricingData.js)
    ticket: () => ({
      theme: 'admit',
      corner: 'Free trial',
      art: { postmark: { top: 'FREE FOR', bottom: `${TRIAL_DAYS} DAYS`, middle: 'compass' } },
      points: [
        `Try ${BUSINESS.name} or ${FIRST_CLASS.name}, each once`,
        `A trial takes a card; nothing is charged for ${TRIAL_DAYS} days`,
        `Cancel on your account page before the ${TRIAL_DAYS} days end`,
        `${ECONOMY.name}, the free plan, is always free`,
      ],
      stats: [
        { value: String(TRIAL_DAYS), label: 'Days free' },
        { value: '2', label: 'Plans to try' },
        { value: '0', label: 'To pay today' },
      ],
    }),
  }),
  ownMap: Object.freeze({
    kind: 'join',
    stamp: 'Free',
    hook: 'Make a map like this of your own',
    info: 'Mark the countries you’ve been to and keep your travel photos on them. Free, with nothing to install.',
    cta: JOIN_ACTION,
    to: () => SIGN_UP_PAGE_URL,
    picture: art(ownMapWebp, ownMapAvif),
    // Filling a box, drawn as the map itself (components/plans/HouseOwnMapFill.jsx): the home
    // page's short lines of what the site does (its free one is in the info)
    ownMapFill: Object.freeze({ points: Object.freeze(homeHeroTickets.filter(({ id }) => id !== 'free').map(({ stub, line }) => Object.freeze({ stub, line }))) }),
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
    ticket: shopTicket('cream', 'Posters', 'poster', [
      { value: String(shopSizes('poster').length), label: 'Sizes' },
      { value: `${Math.round(longestCm('poster'))} cm`, label: 'Biggest' },
      { value: 'Matte', label: 'Paper' },
    ]),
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
    // Short enough for the narrowest box (a phone's album card, 180 wide; 31 Dec 2026): 'Shop framed prints' ran off it
    cta: 'Frame a photo',
    to: () => shopProductPath('framed-poster'),
    picture: art(shopFramedWebp, shopFramedAvif),
    product: 'framed-poster',
    ticket: shopTicket('admit', 'Framed prints', 'framed-poster', [
      { value: String(SHOP_FRAMES.length), label: 'Frames' },
      { value: String(shopSizes('framed-poster').length), label: 'Sizes' },
      { value: `${Math.round(longestCm('framed-poster'))} cm`, label: 'Biggest' },
    ]),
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
    ticket: shopTicket('navy', 'Canvases', 'canvas', [
      { value: String(shopSizes('canvas').length), label: 'Sizes' },
      { value: `${Math.round(longestCm('canvas') / 2.54)} in`, label: 'Biggest' },
      { value: 'Ready', label: 'To hang' },
    ]),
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
    ticket: shopTicket('cream', 'Mugs', 'mug', [
      { value: String(shopSizes('mug').length), label: 'Sizes' },
      { value: shopSizes('mug').at(-1), label: 'Biggest' },
      { value: String(MUG_LAYOUTS.length), label: 'Layouts' },
    ]),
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
    ticket: shopTicket('admit', 'Postcards', 'postcard', [
      { value: shopSizes('postcard')[0], label: 'Card' },
      { value: '2', label: 'Sides' },
      { value: 'Thick', label: 'Card stock' },
    ]),
  }),
  gift: Object.freeze({
    kind: 'shop',
    stamp: 'Gift',
    hook: 'Give a year of travel memories',
    info: `${BUSINESS.name} or ${FIRST_CLASS.name} as a gift, for the traveller in your family.`,
    cta: 'Buy a gift',
    to: () => GIFTS_PAGE_URL,
    picture: art(giftWebp, giftAvif),
    // As the pricing page's gifts say (utils/data/pricingData.js giftsFor)
    ticket: (currency) => ({
      theme: 'navy',
      corner: 'A gift',
      art: { postmark: { top: 'A YEAR OF', bottom: 'TRAVEL', middle: 'globe' } },
      points: [
        `A year of ${BUSINESS.name} or ${FIRST_CLASS.name}, paid once`,
        'For Christmas, a wedding or a birthday',
        'Its code comes to you, with a page to print or send on',
        'Their year starts the day they redeem it',
      ],
      stats: [
        { value: '12', label: 'Months' },
        { value: formatPrice(money(BUSINESS.id, 'YEAR', currency), currency), label: BUSINESS.name },
        { value: formatPrice(money(FIRST_CLASS.id, 'YEAR', currency), currency), label: FIRST_CLASS.name },
      ],
    }),
  }),
  dailyGame: Object.freeze({
    kind: 'play',
    stamp: 'Play',
    hook: 'Can you guess today’s landmark?',
    info: 'A new landmark every day. How many tries will it take you?',
    cta: 'Play now',
    to: () => DAILY_LANDMARK_PAGE_URL,
    picture: art(dailyGameWebp, dailyGameAvif),
    // Filling a box, drawn as the game itself (components/plans/HouseGameFill.jsx): the rules, as
    // How to play says them (components/daily/DailyHowToPlay.jsx)
    game: Object.freeze({
      points: Object.freeze(['Six guesses to find its country', 'After each miss, how far it is and which way to look', 'Free, with nothing to sign up for']),
    }),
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
    // Filling a box, drawn as the travel showdown itself (components/plans/HouseShowdownFill.jsx):
    // what it is as the showdown's fields (its top's words, utils/vs/vsWords.js), and an example
    // head to head between you and a friend, the friend ahead on countries
    showdown: Object.freeze({
      fields: Object.freeze([
        Object.freeze({ label: 'Friends', value: 'Up to 7' }),
        Object.freeze({ label: 'Medals', value: 'Gold, silver, bronze' }),
        Object.freeze({ label: 'Your map', value: 'Never shown' }),
      ]),
      rivals: Object.freeze(['You', 'A friend']),
      scores: Object.freeze([
        Object.freeze({ category: 'countries', values: Object.freeze([18, 23]) }),
        Object.freeze({ category: 'continents', values: Object.freeze([5, 4]) }),
        Object.freeze({ category: 'landmarks', values: Object.freeze([31, 27]) }),
      ]),
    }),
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
    // Filling a box, drawn as a challenge's own ticket (components/plans/HouseChallengeFill.jsx):
    // what it counts, when, and a sample race's leaderboard, "You" ahead of two made-up friends
    challenge: Object.freeze({
      measure: 'COUNTRIES',
      when: 'This year',
      board: Object.freeze([
        Object.freeze({ name: 'You', count: 14, isYou: true }),
        Object.freeze({ name: 'Your best friend', count: 12, gain: 2 }),
        Object.freeze({ name: 'Your sister', count: 9 }),
      ]),
    }),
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
    // As About's "A passport that fills itself" says (utils/data/aboutData.js), with a row of the
    // site's own country stamps (the map's loading screen's, as the passport page's top has them;
    // none of that top's four), no two side by side in one ink
    ticket: () => ({
      theme: 'cream',
      corner: 'Free on every plan',
      art: { stamps: PASSPORT_STAMPS },
      points: [
        'A page and an entry stamp for every country you visit',
        'A stamp for every landmark you photograph or tick off',
        'Bronze, silver and gold medals for a country’s set',
        'Everyone on the map in the one book, its cover in your colour',
      ],
      stats: [
        { value: ABOUT_NUMBERS.landmarks.toLocaleString('en-GB'), label: 'Landmarks' },
        { value: ABOUT_NUMBERS.heritageSites.toLocaleString('en-GB'), label: 'UNESCO sites' },
        { value: '3', label: 'Medals a country' },
      ],
    }),
    // Drawn as a page of the passport itself (components/plans/HouseCardPassport.jsx; 29 Dec 2026,
    // the user's wish: the features "a different style", then "a passport has nothing to do with the
    // scrap book"): Japan's visa page, its entry stamp and three of its landmarks ticked "been here"
    // (their ids pick their inks, as the book's own do: blue, purple and green, never the red)
    passportPage: Object.freeze({
      note: 'Free on every plan',
      entry: Object.freeze({ countryCode: 'JP', enteredOn: '2025-04-12' }),
      stamps: Object.freeze([
        Object.freeze({ landmarkId: 'house-card-fuji', name: 'Mount Fuji', stampedOn: '2025-04-13', ticked: true, isUnesco: true }),
        Object.freeze({ landmarkId: 'house-card-himeji-castle', name: 'Himeji Castle', stampedOn: '2025-04-16', ticked: true, isUnesco: true }),
        Object.freeze({ landmarkId: 'house-card-itsukushima', name: 'Itsukushima Shrine', stampedOn: '2025-04-17', ticked: true, isUnesco: true }),
      ]),
      points: Object.freeze([
        'A page and an entry stamp for every country you visit',
        'A stamp for every landmark you photograph or tick off',
        `${ABOUT_NUMBERS.landmarks.toLocaleString('en-GB')} landmarks to collect, all ${ABOUT_NUMBERS.heritageSites.toLocaleString('en-GB')} UNESCO sites among them`,
        'Bronze, silver and gold medals for a country’s set',
      ]),
    }),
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
    // Filling a box, drawn in the bucket list page's own look (HouseBucketFill; 31 Dec 2026, the
    // user: "i cant have every set the same"): a sample of its list, the page's own sample's (the
    // mock's DEMO_BUCKET_LIST), drawn as its rows, and its points, each after the list's tick
    bucket: Object.freeze({
      items: Object.freeze([
        Object.freeze({ title: 'Ride a gondola in Venice', place: 'Italy', done: true }),
        Object.freeze({ title: 'See the Northern Lights', place: 'Iceland', done: false }),
        Object.freeze({ title: 'Climb Kilimanjaro', place: 'Tanzania', done: false }),
        Object.freeze({ title: 'See the cherry blossom in Kyoto', place: 'Japan', done: false }),
      ]),
      points: Object.freeze([`Tick each one off with its story and up to ${BUCKET_PHOTOS_MAX} photos`, 'Pin each one on your map where you did it', 'Free on every plan']),
    }),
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
    // Filling a box, drawn as a page of the scrapbook's kraft journal (HouseScrapFill; 31 Dec 2026,
    // the user: "i cant have every set the same"): three landmarks' models stuck on as the cover's
    // stickers (the middle one first; each `aspect` its picture's width over its height), its note
    // card's points and typed facts
    scrapFill: () => ({
      doodle: 'plane',
      models: [
        { src: scrapTajMahal, aspect: 493 / 320 },
        { src: scrapEiffelTower, aspect: 284 / 320 },
        { src: scrapStatueOfLiberty, aspect: 359 / 320 },
      ],
      points: ['Each landmark’s model, its story and your photos', 'A page for every country too', 'Any page saved as a picture'],
      facts: [
        { label: 'Books', value: 'Four to choose from' },
        { label: 'Landmarks', value: `${ABOUT_NUMBERS.landmarks.toLocaleString('en-GB')} to see` },
        { label: 'Price', value: 'Free on every plan' },
      ],
    }),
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
    // Filling a box, drawn as a trip itself (components/plans/HouseTripFill.jsx): an example trip,
    // as the demo map's "Japan in spring", its stops on its map with their days (far enough apart
    // that their pins never cover each other at an advert's size), and the countdown to it, a fixed
    // example number (so a page never reads the date)
    tripPlan: Object.freeze({
      title: 'Japan in spring',
      dates: '1–14 Apr',
      countdown: 12,
      stops: Object.freeze([
        Object.freeze({ place: 'Tokyo', days: '1–5 Apr', latitude: 35.68, longitude: 139.69 }),
        Object.freeze({ place: 'Kyoto', days: '5–10 Apr', latitude: 35.01, longitude: 135.77 }),
        Object.freeze({ place: 'Hiroshima', days: '10–14 Apr', latitude: 34.39, longitude: 132.46 }),
      ]),
    }),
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
    // Filling a box, drawn as the import page itself (components/plans/HouseImportFill.jsx): its
    // three steps as its cards, what comes over ticked, and what it promises (docs/API.md "Importing from Polarsteps")
    importSteps: Object.freeze({
      steps: Object.freeze([
        Object.freeze({ title: 'Your Polarsteps download', words: 'In Polarsteps, choose “Download my data”: a zip comes by email.' }),
        Object.freeze({ title: 'What to bring', alone: 'What comes over', ticks: Object.freeze(['Your trips', 'Their photos', 'Each step’s story']) }),
        Object.freeze({ title: 'On your map', words: 'Each trip with its stops, each story a moment.' }),
      ]),
      note: 'It’s read on your device. Polarsteps keeps everything it has.',
    }),
  }),
});

const SHOP_CARDS = Object.freeze(['shopPoster', 'shopFramed', 'shopCanvas', 'shopMug', 'shopPostcard', 'gift']);
const PLAY_CARDS = Object.freeze(['dailyGame', 'compare', 'challenges']);
const TRY_CARDS = Object.freeze(['passport', 'bucketList', 'scrapbook', 'trips', 'import']);

/**
 * The cards drawn to fill any box (docs/adverts/PLACEMENTS.md): the plans and deals, as share
 * cards' tickets (HouseTicketFill; 29 Dec 2026, the user's OK: "those all look great"), and the
 * features, each in its own look (31 Dec 2026, the user: "yes the looks work for me"). The places
 * sized to the boxes show only these; the shop's own five aren't dealt in yet.
 */
export const HOUSE_FILL_CARDS = Object.freeze([
  'founding',
  'business',
  'firstClass',
  'yearly',
  'trial',
  'gift',
  'dailyGame',
  'compare',
  'challenges',
  'passport',
  'bucketList',
  'scrapbook',
  'trips',
  'import',
  'ownMap',
]);
export const houseCardCanFill = (key) => HOUSE_FILL_CARDS.includes(key);

/** Who's looking: the map's owner, else someone signed in, else someone signed out. */
// A sentence ended with a full stop, unless it ends in its own (a question: "Can you guess today’s landmark?")
const sentence = (words) => (/[.?!]$/.test(words) ? words : `${words}.`);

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
  return { stamp: card.stamp, hook, info, points, cta, label: `From My Planet View: ${sentence(hook)} ${info} ${points.map(sentence).join(' ')} ${cta}`.replace(/\s+/g, ' ') };
}

/**
 * The cards a gallery may show `audience`, by kind (HOUSE_CARD_TURNS' kinds), each a list of keys.
 * The plans are the founding card while places are left, else Business's, and First Class's; a
 * `try` card goes once its part is in `tried` (utils/plans/triedParts.js), but never for someone
 * signed out, who has no map to have opened it on.
 */
export function houseCardsByKind({ audience = 'owner', founding = null, tried = new Set(), only = null }) {
  const plan = [foundingOffered(founding) ? 'founding' : 'business', 'firstClass'];
  const untried = TRY_CARDS.filter((key) => !tried.has(key));
  const byKind =
    audience === 'owner'
      ? { shop: [...SHOP_CARDS], plan, play: [...PLAY_CARDS], try: untried }
      : audience === 'member'
        ? { plan, deal: ['yearly', 'gift'], feature: [...PLAY_CARDS, ...untried] }
        : { plan, deal: ['yearly', 'trial', 'gift'], feature: ['ownMap', ...PLAY_CARDS, ...TRY_CARDS] };
  if (!only) return byKind;
  // `only`: the cards a place can show (houseCardCanFill for a box), each kind's list cut to them
  return Object.fromEntries(Object.entries(byKind).map(([kind, keys]) => [kind, keys.filter(only)]));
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
 * `only`: the cards the place can show (houseCardCanFill for a box); the kinds with none are skipped.
 */
export function houseCardFor({ audience = 'owner', founding = null, tried, seed = '', slot = 0, only = null }) {
  const byKind = houseCardsByKind({ audience, founding, tried, only });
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

/** A card's scrapbook page (`scrap`, HouseCardScrap's) in `currency`, or null for one drawn another way. */
export function houseScrap(key, currency = DEFAULT_CURRENCY) {
  const scrap = HOUSE_CARDS[key]?.scrap;
  return scrap ? scrap(currency) : null;
}

/** A card's share-card ticket (`ticket`, HouseCardTicket's) in `currency`, or null for one drawn as the navy banner. */
export function houseTicket(key, currency = DEFAULT_CURRENCY) {
  const ticket = HOUSE_CARDS[key]?.ticket;
  return ticket ? ticket(currency) : null;
}

/**
 * The founding card's ticket (HouseCardTicket's) in `currency`: the navy look, the passport
 * office's stamp, as the pricing page's founding banner has it, and its numbers: what it takes off
 * Business, the places left and the places in all.
 */
export function foundingTicket(founding, currency = DEFAULT_CURRENCY) {
  const price = foundingPrice(founding, BUSINESS.id, 'MONTH', currency);
  const usual = money(BUSINESS.id, 'MONTH', currency);
  const places = founding?.places ?? FOUNDING_PLACES;
  return {
    theme: 'navy',
    corner: 'Founding member',
    art: { office: true },
    points: [
      `${BUSINESS.limits.photosPerCountry} photos of each country, instead of ${ECONOMY.limits.photosPerCountry}`,
      'Your full-size originals, untouched, for posters and canvases',
      'No ad cards for you, on any map',
      'Your price stays the same for as long as you keep paying',
    ],
    stats: [
      { value: `${Math.round(100 * (1 - price / usual))}%`, label: `Off ${BUSINESS.name}` },
      { value: String(founding?.left ?? places), label: 'Places left' },
      { value: String(places), label: 'Places in all' },
    ],
    amount: formatPrice(price, currency),
    note: 'a month',
  };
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
