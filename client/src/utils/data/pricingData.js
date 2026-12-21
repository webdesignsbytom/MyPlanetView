// The Pricing page's words (docs/FEATURE-PLAN.md, "The pitch" and "Tiers"). It sells the
// map, its looks and private sharing; the photo limits are a line on each ticket. Every
// number comes from the plan constants, so a price or a limit changes in one place.
// Every price is in a currency (docs/API.md "Prices in your currency"): the words with prices in
// them are made by `…For(currency)`, and the plain names are DEFAULT_CURRENCY's, as the
// pre-rendered page has them.
//
// `soon: true` marks a feature that isn't built yet (the launch list in FEATURE-PLAN.md,
// "Phases"): the page shows it with a clock and "Coming soon" (PricingFeature), never as
// there. Take the flag off once it's live.
import { CompanyName } from '../constants/constants.js';
import {
  CURRENCY_NAMES,
  DEFAULT_CURRENCY,
  EDITORS_PER_MAP,
  FREE_MAPS,
  INCLUDED_MAPS,
  PLANS,
  currencyOf,
  extraMapPrice,
  formatPrice,
  planPrice,
} from '../constants/plans.js';
import { REFUND_DAYS, monthsFreeWords } from '../plans/billing.js';
import { TRIAL_DAYS } from '../plans/trials.js';
import { travelClass } from '../plans/planStamp.js';

const count = (n) => n.toLocaleString('en-GB');
const perCountry = (planId) => `${count(PLANS[planId].limits.photosPerCountry)} photos of each country, on each map`;
// Saved slideshows (27 Nov 2026, the user's wish: 2, 10 and 25 a map; 29 Nov 2026: 2, 25 and 100)
const slideshows = (planId) => `${count(PLANS[planId].limits.photoShows)} saved slideshows of your photos on each map, each with a link to share`;
const GB = 1000 ** 3;
const photos = (planId) => count(PLANS[planId].limits.photosPerCountry);
const shows = (planId) => count(PLANS[planId].limits.photoShows);
// A price in a currency, as people read it ("$7.99"), and a paid plan's two prices
const price = (planId, interval, currency) => formatPrice(planPrice(planId, interval, currency), currency);
const extraPrice = (planId, interval, currency) => formatPrice(extraMapPrice(planId, interval, currency), currency);
const pricesOf = (planId, currency) => ({ MONTH: planPrice(planId, 'MONTH', currency), YEAR: planPrice(planId, 'YEAR', currency) });

// The page's top (19 Dec 2026, the user's design: the site's name between gold lines, "Choose your
// travel plan", a line in italics and the words, two photos in frames as the About page's, then
// three things every plan does, each with its icon)
export const pricingHero = {
  kicker: `${CompanyName} pricing`,
  title: 'Choose your travel plan',
  tagline: 'One map of your travels, in the class that suits you.',
  highlights: [
    { id: 'map', text: 'Map your travels' },
    { id: 'photos', text: 'Add photos and stories' },
    { id: 'share', text: 'Keep it private, or share it' },
  ],
};

export const pricingIntro = `Every map starts in Economy, free. Business and First Class keep your full-size originals and far more photos of each country. Your private map, its looks and its sharing come with every plan.`;

// Each paid ticket opens with it (29 Nov 2026, the user's wish); the lines further down say
// who else sees ad cards on the member's maps
const AD_FREE = { text: 'Ad free' };

// A ticket's three boarding-pass fields (19 Dec 2026, the user's wish: "a travel ticket style"):
// the photos each country holds, how they're kept, and videos, from the plans. The account page's
// plan tickets print the same (components/account/PlanChoices.jsx; 21 Dec 2026)
export const ticketFields = (planId) => {
  const { limits } = PLANS[planId];
  return [
    { label: 'Photos per country', value: count(limits.photosPerCountry) },
    { label: 'Photos kept as', value: planId === 'FREE' ? 'Print copies' : 'Originals' },
    { label: 'Videos per country', value: limits.videosPerCountry ? count(limits.videosPerCountry) : 'None' },
  ];
};

// Each plan's fare class, as an airline's ticket writes it: Y economy, J business, F first (for
// the look; no plan is recommended over another, the user's word, 19 Dec 2026). The plans'
// tickets, "Which plan is right for you?" and members' quotes print it
export const FARE_CLASSES = Object.freeze({ FREE: 'Y', REGULAR: 'J', PREMIUM: 'F' });

// The three tickets, side by side, each with its fare class
export const planTickets = [
  {
    id: 'FREE',
    fareClass: FARE_CLASSES.FREE,
    fields: ticketFields('FREE'),
    tagline: 'Start your map',
    features: [
      { text: 'Your private travel map, with every country you’ve been coloured in' },
      // A map's own design (docs/API.md "Map designs"; 21 Nov 2026): free on every plan
      { text: 'Your own map design: a picture of yours on the sea, and your colours for every country' },
      { text: perCountry('FREE') },
      { text: slideshows('FREE') },
      { text: 'A print-quality copy of every photo, good up to A4' },
      { text: 'Travel offer cards in your photo galleries keep it free' },
    ],
  },
  {
    id: 'REGULAR',
    fareClass: FARE_CLASSES.REGULAR,
    fields: ticketFields('REGULAR'),
    tagline: 'For the photos you keep',
    features: [
      AD_FREE,
      { text: 'Everything in Economy' },
      { text: perCountry('REGULAR') },
      { text: slideshows('REGULAR') },
      { text: 'Your full-size originals, untouched: for posters, canvases, cropping and re-editing' },
      { text: 'No ad cards for you, on any map; fewer for the people you share with' },
      // Postcards (26 Nov 2026, the user's decision): a country's card is free, these are paid
      { text: 'Postcards of landmarks, and of your own photos' },
      // Every plan picks its passport's leather (26 Nov 2026); the lettering and the frame stay
      // the plan's, so they're what's sold (the audit, 26 Nov 2026)
      { text: 'Silver lettering and a pressed frame on your passport’s cover' },
    ],
  },
  {
    id: 'PREMIUM',
    fareClass: FARE_CLASSES.PREMIUM,
    fields: ticketFields('PREMIUM'),
    tagline: 'The whole journey',
    features: [
      AD_FREE,
      { text: 'Everything in Business' },
      { text: perCountry('PREMIUM') },
      { text: slideshows('PREMIUM') },
      { text: 'Videos of your trips, beside the photos' },
      // Each plan has its own passport cover (16 Nov); since 26 Nov 2026 every plan picks the
      // leather, so it's the foil frame and gilt edges that are First Class's. "Extra map
      // styles" (never built) gave way to every map's own design, free (21 Nov 2026, the user's wish)
      { text: 'A gold foil frame and gilt page edges on your passport' },
      { text: 'No ad cards on your maps, for anyone who looks' },
    ],
  },
];

// Worded as FEATURE-PLAN.md allows ("Ads by tier", "Travel Desk"): not "no ads anywhere",
// which the Travel Desk would break, and "on a map", as the public country guides show
// their two partner cards to every visitor
export const adsLine = {
  // Not "paying members": an Economy account paying for an extra map still sees them
  lead: 'Business and First Class members never see ad cards on a map.',
  text: 'Not on their own maps or anyone else’s. On a First Class map nobody does: no adverts in your albums or on your shared maps, and travel offers only when you ask for them, at the Travel Desk.',
};

// The ads line's stamps, one for each class with no ad cards (20 Dec 2026, the user's wish: "a
// stamp for each class"): the class round the top, what it means round the foot (as the line
// says: a Business member sees none on any map; on a First Class map nobody does), each at its
// own angle. Decoration: the line says it in words
export const adFreeStamps = [
  { planId: 'REGULAR', top: travelClass('REGULAR').toUpperCase(), foot: 'FOR YOU, ON ANY MAP', tilt: -9 },
  { planId: 'PREMIUM', top: travelClass('PREMIUM').toUpperCase(), foot: 'FOR ANYONE WHO LOOKS', tilt: 7 },
];

// What every plan has
export const everyPlanFeatures = [
  { text: 'Private by default: your map is seen only by the people you add, or give the link to.' },
  { text: 'No followers, no public profiles and no feed. Nobody comes across your map unless you send it to them.' },
  { text: 'The map is the album: every photo sits in the country it was taken in.' },
  { text: 'Share links anyone can open in their browser, with no app to download and no account to make.' },
  { text: `As many viewers as you like, and up to ${EDITORS_PER_MAP} editors on each map, each with their own login.` },
  { text: 'One trip shared on its own, so friends from one holiday see only that holiday.' },
  { text: 'Trips with their stops, dates and route drawn on the map.' },
  { text: 'Landmarks suggested from where each photo was taken.' },
  { text: 'Five looks for the map, or a design of your own: your picture on the sea and your colours on the countries.' },
  { text: 'Every map other people share with you, free: they never count as yours.' },
  { text: 'A passport with a stamp for every landmark you photograph or tick, its cover in the colour you choose.' },
  { text: 'Slideshows of your whole map, one country or one trip.' },
  // Postcards (26 Nov 2026): a country's card on every plan; a landmark's or your own photo's on Business and First Class
  { text: 'Postcards from the places on your map, sent by a link for whoever you like to turn over and keep.' },
  { text: 'The Travel Desk: places to stay, tours and flights for a trip or a country, from our travel partners, only when you ask.' },
  { text: 'Badges as your map fills up, and goals of your own: a number of countries, a bucket list, a whole region.' },
  // Friends challenges and the first 20 country guides (checked 16 Nov)
  { text: 'Challenges with friends and country guides.' },
  // The map poster (22 Nov 2026)
  { text: 'A print-ready poster of your map, up to 70 × 50 cm, for any print shop.' },
  // The importer (docs/API.md "Importing from Polarsteps")
  { text: 'Coming from Polarsteps? Bring your trips, photos and stories with you.' },
];

// More than one map (FEATURE-PLAN.md, "Maps")
export const extraMapsFor = (currency = DEFAULT_CURRENCY) => ({
  kicker: 'More than one map',
  title: 'Create extra maps',
  // The words in the intro drawn as a gold label, so they stand out (21 Dec 2026, the user's wish)
  highlight: `${FREE_MAPS} maps free`,
  intro: `Every account has ${FREE_MAPS} maps free: your main map on your plan, and ${FREE_MAPS - INCLUDED_MAPS} more on Economy. Want another of them on your plan, or more maps? Each extra map you pay for is one more map with your plan’s full limits, and nothing is split between them.`,
  prices: [
    { plans: `${PLANS.FREE.name} and ${PLANS.REGULAR.name}`, month: extraPrice('REGULAR', 'MONTH', currency), year: extraPrice('REGULAR', 'YEAR', currency) },
    { plans: PLANS.PREMIUM.name, month: extraPrice('PREMIUM', 'MONTH', currency), year: extraPrice('PREMIUM', 'YEAR', currency), note: 'More, as it keeps videos' },
  ],
  example: `Sam keeps a solo map and “The Smiths” for the family, both free. When France fills up on the family map, Sam moves to ${PLANS.REGULAR.name} with it as the main map (${count(PLANS.REGULAR.limits.photosPerCountry)} photos of each country), and later upgrades the solo map too, for ${extraPrice('REGULAR', 'MONTH', currency)} a month.`,
});
export const extraMaps = extraMapsFor();

// Gifts (docs/API.md "Gifts"; 21 Nov 2026): a year of a paid plan, paid once
export const giftsFor = (currency = DEFAULT_CURRENCY) => ({
  kicker: 'Give it as a gift',
  title: 'A year of travel',
  intro: `Give someone a year of ${PLANS.REGULAR.name} (${price('REGULAR', 'YEAR', currency)}) or ${PLANS.PREMIUM.name} (${price('PREMIUM', 'YEAR', currency)}), paid once, for Christmas, a wedding or a birthday. Its code comes to you to give, with a page to print or send on, and their year starts the day they redeem it.`,
  cta: 'Give a year of travel',
});
export const gifts = giftsFor();

// The small print, kept honest
export const pricingNotesFor = (currency = DEFAULT_CURRENCY) => [
  { text: `Paying yearly gets you ${monthsFreeWords(pricesOf('REGULAR', currency))}: ${price('REGULAR', 'YEAR', currency)} a year for ${PLANS.REGULAR.name}, ${price('PREMIUM', 'YEAR', currency)} for ${PLANS.PREMIUM.name}.` },
  { text: 'Upgrade the day you need it. Changing plan never deletes anything: originals already kept stay, and a country over the new limit keeps its photos but takes no more.' },
  { text: `A fair-use limit of ${Math.round(PLANS.REGULAR.limits.storageCapBytes / GB)} GB of photos on each Business map, and ${Math.round(PLANS.PREMIUM.limits.storageCapBytes / GB)} GB on First Class, keeps things fair. Most people never get near it.` },
  { text: 'Invited to a Business or First Class map? Join within 7 days and that plan is half price for your first 3 months (or the same saving off a year). One welcome offer per account: not with a promo code.' },
  // Give a month, get a month (docs/API.md; 21 Nov 2026)
  { text: 'Give a month, get a month: send a friend your invite link from your account page. Their first month is free, and when they go on to pay, you get a month free too, up to 12 a year.' },
  { text: `Payments go through Stripe. Cancel any time from your account page, and the plan runs to the end of the period you’ve paid for. Changed your mind? Tell us within ${REFUND_DAYS} days of your first payment for a full refund.` },
  // "Download my data" is on the account page (docs/API.md, "Your data")
  { text: `Prices are in ${CURRENCY_NAMES[currencyOf(currency) ?? DEFAULT_CURRENCY]}. Getting a copy of all your data is free on every plan, as the law says it should be: it’s a button on your account page.` },
];
export const pricingNotes = pricingNotesFor();

// "Compare the plans at a glance" (19 Dec 2026, the user's design): a row per difference, each
// plan's value in its column, `true` a tick, `false` not on that plan. Every number from the plans
export const compareRowsFor = (currency = DEFAULT_CURRENCY) => [
  { id: 'basics', label: 'Your private map, passport, trips and share links', values: [true, true, true] },
  { id: 'photos', label: 'Photos of each country, on each map', values: [photos('FREE'), photos('REGULAR'), photos('PREMIUM')] },
  { id: 'kept', label: 'How your photos are kept', values: ['Print copies, good up to A4', 'Full-size originals', 'Full-size originals'] },
  { id: 'videos', label: 'Videos of your trips', values: [false, false, `${PLANS.PREMIUM.limits.videosPerCountry} of each country`] },
  { id: 'slideshows', label: 'Saved slideshows on each map', values: [shows('FREE'), shows('REGULAR'), shows('PREMIUM')] },
  { id: 'postcards', label: 'Postcards of landmarks and your own photos', values: [false, true, true] },
  { id: 'ads-you', label: 'No ad cards for you, on any map', values: [false, true, true] },
  { id: 'ads-shared', label: 'No ad cards for anyone who opens your maps', values: [false, false, true] },
  { id: 'passport', label: 'Your passport’s cover', values: ['Your colour', 'A pressed frame', 'A foil frame and gilt edges'] },
  { id: 'trial', label: 'Try it free', values: ['Always free', `${TRIAL_DAYS} days`, `${TRIAL_DAYS} days`] },
  { id: 'extra-map', label: 'Each extra map', values: ['FREE', 'REGULAR', 'PREMIUM'].map((id) => `${extraPrice(id, 'MONTH', currency)} a month`) },
];
export const compareRows = compareRowsFor();

// "Which plan is right for you?": who each plan suits, in a few sentences (the user, 19 Dec 2026:
// the design "is missing some important and needed text ... more explaining it so we have
// perfect seo"). Each is true of the plan as built
export const choosePlan = {
  kicker: 'Which plan?',
  title: 'Which plan is right for you?',
  intro: 'Every plan gives you the same map, passport, trips and sharing. What changes is how many photos each country holds, how they’re kept, and who sees ad cards.',
  items: [
    {
      id: 'FREE',
      title: `${PLANS.FREE.name}, if you’re starting out`,
      text: `Colour in every country you’ve been to, plan trips, fill your passport and share your map, free for as long as you like. Each country on a map holds ${photos('FREE')} photos, kept as print-quality copies good up to A4, so it suits a favourite few from each place. Travel offer cards in your photo galleries keep it free.`,
    },
    {
      id: 'REGULAR',
      title: `${PLANS.REGULAR.name}, for the photos you keep`,
      text: `For people whose photos are the point: ${photos('REGULAR')} of each country on every map, each kept as the full-size original you uploaded, ready for a poster, a canvas or a re-edit. You never see ad cards, on your maps or anyone else’s, and you can send postcards of landmarks and of your own photos.`,
    },
    {
      id: 'PREMIUM',
      title: `${PLANS.PREMIUM.name}, for the whole journey`,
      text: `For the trips you want to keep in full: ${photos('PREMIUM')} photos of each country on every map, with videos of your trips beside them and ${shows('PREMIUM')} saved slideshows. Nobody who opens your map sees an ad card, and your passport has a gold foil frame and gilt page edges.`,
    },
  ],
};

// The four things the user's design puts first under "What every plan includes", over the whole list
export const everyPlanHighlights = [
  { id: 'private', title: 'Private by default', text: 'Seen only by the people you choose.' },
  { id: 'anywhere', title: 'No app to download', text: 'It works in the browser on your phone, tablet and computer.' },
  { id: 'data', title: 'Your data, your way', text: 'Download a copy of everything, free, whenever you like.' },
  { id: 'viewers', title: 'Free to look at', text: 'Nobody needs an account to open a map you share.' },
];

// The plans' questions, answered in full on the page (the same day, for people and search engines:
// clear answers in the text). Their numbers from the plans and the billing rules
export const pricingQuestionsFor = (currency = DEFAULT_CURRENCY) => ({
  title: 'Questions about the plans',
  items: [
    {
      id: 'free',
      question: `Is ${CompanyName} really free?`,
      answer: `Yes. Economy costs nothing for as long as you like, and needs no card. Your map, its passport, trips, badges, slideshows and sharing are all there. The paid plans add room for more photos, keep your originals and take the ad cards away.`,
    },
    {
      id: 'trial',
      question: `Can I try ${PLANS.REGULAR.name} or ${PLANS.PREMIUM.name} before paying?`,
      answer: `Yes. Once you’ve signed up, each can be tried free for ${TRIAL_DAYS} days. A trial takes a card, and the plan is charged when the ${TRIAL_DAYS} days end unless you cancel before then on your account page. Each plan can be tried once.`,
    },
    {
      id: 'difference',
      question: `What’s the difference between ${PLANS.REGULAR.name} and ${PLANS.PREMIUM.name}?`,
      answer: `${PLANS.PREMIUM.name} holds ${photos('PREMIUM')} photos of each country on each map instead of ${photos('REGULAR')}, adds videos of your trips and ${shows('PREMIUM')} saved slideshows instead of ${shows('REGULAR')}, and keeps ad cards off your maps for everyone who opens them, not just you. It’s ${formatPrice(planPrice('PREMIUM', 'MONTH', currency) - planPrice('REGULAR', 'MONTH', currency), currency)} a month more.`,
    },
    {
      id: 'yearly',
      question: 'Is it cheaper to pay yearly?',
      answer: `Yes. A year of ${PLANS.REGULAR.name} is ${price('REGULAR', 'YEAR', currency)} instead of ${formatPrice(planPrice('REGULAR', 'MONTH', currency) * 12, currency)} by the month, and a year of ${PLANS.PREMIUM.name} ${price('PREMIUM', 'YEAR', currency)} instead of ${formatPrice(planPrice('PREMIUM', 'MONTH', currency) * 12, currency)}: ${monthsFreeWords(pricesOf('REGULAR', currency))}.`,
    },
    {
      id: 'stop',
      question: 'What happens to my photos if I change plan or stop paying?',
      answer: 'Nothing is deleted. Originals already kept stay kept, videos stay, and a country holding more photos than the new plan allows keeps every one of them; it just takes no more until there’s room.',
    },
    {
      id: 'sharing',
      question: 'Do the people I share my map with need a plan?',
      answer: `No. Anyone you send the link to opens your map in their browser, with no account and no app. Editors log in with a free account of their own, and maps other people share with you never count as yours.`,
    },
    {
      id: 'maps',
      question: 'How many maps can I have?',
      answer: `Every account has ${FREE_MAPS} maps free: your main map on your plan, and ${FREE_MAPS - INCLUDED_MAPS} more on Economy, for a solo map beside a family one. Want more, or another on your plan? Each extra map is ${extraPrice('REGULAR', 'MONTH', currency)} a month, or ${extraPrice('PREMIUM', 'MONTH', currency)} on ${PLANS.PREMIUM.name}.`,
    },
    {
      id: 'cancel',
      question: 'Can I cancel at any time?',
      answer: `Yes, from your account page, and your plan runs to the end of the period you’ve paid for. Change your mind within ${REFUND_DAYS} days of your first payment and we refund it in full.`,
    },
  ],
});
export const pricingQuestions = pricingQuestionsFor();

export const pricingCta = {
  title: 'Start mapping your world today',
  text: `Creating your map is free. Sign up, colour in your first country and add your photos; ${CompanyName} shows how full each country is as you go, so you’ll know when a plan is worth it.`,
};
