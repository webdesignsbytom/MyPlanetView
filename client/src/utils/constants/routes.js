// The continents' pages' own words, for their sitemap dates (no @ alias: the build's scripts read this file)
import { CONTINENT_INTROS, CONTINENT_INTROS_WRITTEN } from '../countries/continentIntros.js';

// Pages
export const HOME_PAGE_URL = '/';
export const ABOUT_PAGE_URL = '/about';
// The About page's words on who writes the country guides: their id, and the address each guide's
// byline links and its structured data gives as the author's (the SEO review of 26 Dec 2026, 2.4)
export const GUIDE_AUTHOR_ANCHOR = 'guide-writer';
export const GUIDE_AUTHOR_PAGE_URL = `${ABOUT_PAGE_URL}#${GUIDE_AUTHOR_ANCHOR}`;
export const CONTACT_PAGE_URL = '/contact';
export const FAQ_PAGE_URL = '/faq';
export const PRICING_PAGE_URL = '/pricing';
// The daily landmark game (docs/history/HISTORY.md job 16): public, pre-rendered, played in the browser.
// At /daily until 19 Dec 2026 (the user's wish: an address that says what the page is, for
// search); MOVED_PAGES sends the old one on
export const DAILY_LANDMARK_PAGE_URL = '/daily-landmark-game';
export const OLD_DAILY_LANDMARK_PAGE_URL = '/daily';

// The travel guides (public, pre-rendered). At /countries until 26 Dec 2026 (the user's wish:
// "the link in the nav is travel and the hero and url should say that as well"): /travel, the
// continents' cards; a page per continent with guides (/travel/europe), its guides' cards; and
// each guide under its continent's (/travel/europe/france), but a guide that is its continent
// (Antarctica's) at the continent's own address (/travel/antarctica). Not in
// PUBLIC_STATIC_ROUTES: they're built from the checked files in src/content/countries/
// (scripts/country-pages.mjs), and with none checked there's no page at all. A guide's address
// from its slug alone is countryPagePath (utils/countries/countryPages.js), which knows each
// guide's continent
export const TRAVEL_PAGE_URL = '/travel';
export const continentPagePath = (continent) => `${TRAVEL_PAGE_URL}/${continent}`;
export const countryGuidePath = (continent, slug) =>
  slug === continent ? continentPagePath(continent) : `${continentPagePath(continent)}/${slug}`;
// The old index; each old guide address (/countries/<slug>) moves too (countryGuideMoves in
// utils/countries/countryRoutes.js)
export const OLD_COUNTRIES_PAGE_URL = '/countries';

// Public pages that moved: each old address goes on to the new one with a permanent redirect,
// from the hosts (utils/seo/movedPages.js, written into the build by scripts/prerender.mjs) and
// in the app (App.jsx, as on the dev server). Every link of ours names the new one.
export const MOVED_PAGES = Object.freeze([
  Object.freeze({ from: OLD_DAILY_LANDMARK_PAGE_URL, to: DAILY_LANDMARK_PAGE_URL }),
  Object.freeze({ from: OLD_COUNTRIES_PAGE_URL, to: TRAVEL_PAGE_URL }),
]);

// "Where to go in <month>" (public, pre-rendered): built from the checked files in
// src/content/months/ and the checked country guides (scripts/month-pages.mjs); a month
// with too few countries at their best isn't built. No index page: each links the others
export const WHERE_TO_GO_URL = '/where-to-go';
export const monthPagePath = (slug) => `${WHERE_TO_GO_URL}/${slug}`;

// Terms and Conditions
export const LEGAL_AGREEMENTS_PAGE_URL = '/user-agreements';
export const TERMS_AND_CONDITIONS_PAGE_URL = '/user-agreements#terms-and-conditions';
export const PRIVACY_POLICIES_PAGE_URL = '/user-agreements#privacy-policy';
// Who took the site's photos and their licences (18 Dec 2026, the user's wish): public, browser-only
export const CREDITS_PAGE_URL = '/credits';
// A section of the credits (/credits/landmarks) and, for a section whose photos are by country,
// one country's (/credits/landmarks/japan): 1 Jan 2027, the user's wish, so the credits page no
// longer loads every photo on the site at once
export const CREDITS_SECTION_PAGE_URL = '/credits/:section';
export const CREDITS_PLACE_PAGE_URL = '/credits/:section/:place';
export const creditsSectionPath = (section) => `${CREDITS_PAGE_URL}/${encodeURIComponent(section)}`;
export const creditsPlacePath = (section, place) => `${creditsSectionPath(section)}/${encodeURIComponent(place)}`;

// Maintainance
export const MAINTENANCE_PAGE_URL = '/down-for-maintenance';

// Error
export const ERROR_404_PAGE_URL = '*';

// User pages
export const SIGN_UP_PAGE_URL = '/sign-up';
export const LOGIN_PAGE_URL = '/login';
export const VERIFY_EMAIL_PAGE_URL =
  '/verify-email-address/:userId/:uniqueString';
export const FORGOT_PASS_PAGE_URL = '/forgot-password';
export const RESET_PASS_PAGE_URL = '/reset-password/:userId/:token';

// Accounts pages
export const ACCOUNT_PAGE_URL = '/account';

// The travel app (signed in, or a share link): never indexed
export const MAP_PAGE_URL = '/map'; // your default map
export const MAP_BY_ID_PAGE_URL = '/maps/:mapId';
export const TRIP_PAGE_URL = '/trips/:tripId';
export const WELCOME_PAGE_URL = '/welcome'; // onboarding after sign-up
// Straight after sign-up, before the map's setup (25 Dec 2026, the user's wish): pick a plan and
// go on to pay, or carry on with Economy. Under /welcome, so browser-only with it.
export const WELCOME_PLAN_PAGE_URL = '/welcome/plan';
export const SHARED_PAGE_URL = '/shared/:code'; // a share link, no sign-in
// A map with link access on, framed on someone's own website (23 Nov 2026): the map alone
export const EMBED_PAGE_URL = '/embed/:code';
export const embedPath = (code) => `/embed/${encodeURIComponent(code)}`;
// A "Guess where I was" game (23 Nov 2026): anyone with its link plays, no sign-in
export const GUESS_PAGE_URL = '/guess/:code';
export const guessPath = (code) => `/guess/${encodeURIComponent(code)}`;
// A slideshow of chosen photos (25 Nov 2026): anyone with its link watches it, no sign-in
export const SHOW_PAGE_URL = '/show/:code';
export const showPath = (code) => `/show/${encodeURIComponent(code)}`;
// A postcard (26 Nov 2026): anyone with its link sees it and downloads it, no sign-in
export const POSTCARD_PAGE_URL = '/postcard/:code';
export const postcardPath = (code) => `/postcard/${encodeURIComponent(code)}`;
/** Is this address a framed map? (App shows no cookie pop-up there: it's someone else's page.) */
export const isEmbedPath = (pathname) => String(pathname).toLowerCase().startsWith(`${EMBED_PAGE_URL.split('/:')[0]}/`);
export const INVITE_PAGE_URL = '/invite/:token'; // accept an emailed invite
// A trip sent to someone who was there (docs/API.md "Sending a trip"): its emailed token, or its id
// from "Sent to you" in Your maps
export const SENT_TRIP_PAGE_URL = '/sent-trip/:key';

export const mapPath = (mapId) => `/maps/${encodeURIComponent(mapId)}`;
// The passport (landmark book) of a map, and of a map opened from its share link
export const MAP_PASSPORT_PAGE_URL = '/maps/:mapId/passport';
export const SHARED_PASSPORT_PAGE_URL = '/shared/:code/passport';
// Your own map's passport, as /map is your own map (the site bar's "Passport", signed in)
export const PASSPORT_PAGE_URL = '/passport';
export const mapPassportPath = (mapId) => `${mapPath(mapId)}/passport`;
// The map's bucket list (10 Dec 2026, the user's wish: "a page not on the map for editing and
// creating it"): a map's, and your own map's (found as /map finds it)
export const MAP_BUCKET_LIST_PAGE_URL = '/maps/:mapId/bucket-list';
export const BUCKET_LIST_PAGE_URL = '/bucket-list';
export const mapBucketListPath = (mapId) => `${mapPath(mapId)}/bucket-list`;
// The scrapbook of the landmarks seen on a map (15 Dec 2026, the user's wish: a page outside the map, a link on the
// passport page): a map's, and your own map's (found as /map finds it)
export const MAP_SCRAPBOOK_PAGE_URL = '/maps/:mapId/scrapbook';
export const SCRAPBOOK_PAGE_URL = '/scrapbook';
export const mapScrapbookPath = (mapId) => `${mapPath(mapId)}/scrapbook`;
// Every trip on a map, a page of its own (21 Dec 2026, the user's wish: the trip page's "All trips"
// opens it, and the map's trips panel has a button to it): a map's, and your own map's (found as
// /map finds it; the footer's "Trips", the same day)
export const MAP_TRIPS_PAGE_URL = '/maps/:mapId/trips';
export const TRIPS_PAGE_URL = '/trips';
export const mapTripsPath = (mapId) => `${mapPath(mapId)}/trips`;
export const sharedPath = (code) => `/shared/${encodeURIComponent(code)}`;
export const sharedPassportPath = (code) => `/shared/${encodeURIComponent(code)}/passport`;
export const tripPath = (tripId) => `/trips/${encodeURIComponent(tripId)}`;
export const sentTripPath = (key) => `/sent-trip/${encodeURIComponent(key)}`;
// Friends challenges (signed in), and a challenge's join link (anyone; the code is a secret)
export const CHALLENGES_PAGE_URL = '/challenges';
export const CHALLENGE_PAGE_URL = '/challenges/:challengeId';
export const CHALLENGE_JOIN_PAGE_URL = '/challenges/join/:code';
// Vs mode (26 Nov 2026; docs/API.md "Vs mode"): your comparisons and one compared (signed in),
// and a comparison's join link (anyone; the code is a secret). At /vs until 19 Dec 2026 (the
// user's wish: an address that says what it is); MOVED_APP_PAGES sends the old ones on
export const VS_PAGE_URL = '/travel-showdown';
export const VS_GROUP_PAGE_URL = `${VS_PAGE_URL}/:groupId`;
export const VS_JOIN_PAGE_URL = `${VS_PAGE_URL}/join/:code`;
export const vsPath = (groupId) => `${VS_PAGE_URL}/${encodeURIComponent(groupId)}`;
export const vsJoinPath = (code) => `${VS_PAGE_URL}/join/${encodeURIComponent(code)}`;
export const OLD_VS_PAGE_URL = '/vs';

// Browser-only pages that moved, each with every page under it: the hosts answer the old
// address, and any under it, with a 301 to the same page under the new one
// (utils/seo/movedPages.js), and the app does the same (App.jsx), so a join link sent before
// still opens. Analytics reads an old address as its new one (movedAppPath), so an old join
// link's code is never reported on the way.
export const MOVED_APP_PAGES = Object.freeze([Object.freeze({ from: OLD_VS_PAGE_URL, to: VS_PAGE_URL })]);

/** An address under a moved browser-only page as its new one ('/vs/join/X' -> '/travel-showdown/join/X'), any other as it is. */
export function movedAppPath(pathname) {
  const path = String(pathname);
  const lower = path.toLowerCase();
  const move = MOVED_APP_PAGES.find(({ from }) => lower === from || lower.startsWith(`${from}/`));
  return move ? `${move.to}${path.slice(move.from.length)}` : path;
}
// Gifts of a year of a plan (docs/API.md "Gifts"): buying and yours (signed in), and a
// gift's own page (anyone with its code)
export const GIFTS_PAGE_URL = '/gifts';
// The print shop (HISTORY.md job 20; docs/API.md "The print shop"): the products and each one's
// maker (anyone; ordering signed in), your orders and one order (signed in)
export const SHOP_PAGE_URL = '/shop';
export const SHOP_PRODUCT_PAGE_URL = '/shop/:productKey';
export const SHOP_ORDERS_PAGE_URL = '/shop/orders';
export const SHOP_ORDER_PAGE_URL = '/shop/orders/:orderId';
export const shopProductPath = (productKey) => `/shop/${encodeURIComponent(productKey)}`;
export const shopOrderPath = (orderId) => `/shop/orders/${encodeURIComponent(orderId)}`;
// Bringing your travels from Polarsteps (docs/API.md "Importing from Polarsteps"; signed in)
export const IMPORT_PAGE_URL = '/import';
// The photo scan from a folder (job 17; docs/API.md "The photo scan"; signed in): ?map=<id>
export const SCAN_PAGE_URL = '/scan';
export const scanPath = (mapId) => (mapId ? `${SCAN_PAGE_URL}?map=${encodeURIComponent(mapId)}` : SCAN_PAGE_URL);
// Comparing two maps (22 Nov 2026; signed in): ?a=&b= are map ids
export const COMPARE_PAGE_URL = '/compare';
export const comparePath = (mapId) => `${COMPARE_PAGE_URL}?a=${encodeURIComponent(mapId)}`;
// An email's unsubscribe link (docs/API.md "Emails"; anyone, with its signed ?u=&t=)
export const UNSUBSCRIBE_PAGE_URL = '/unsubscribe';
export const importPath = (mapId) => (mapId ? `${IMPORT_PAGE_URL}?map=${encodeURIComponent(mapId)}` : IMPORT_PAGE_URL);
export const GIFT_PAGE_URL = '/gift/:code';
export const giftPath = (code) => `/gift/${encodeURIComponent(code)}`;
export const challengePath = (challengeId) => `/challenges/${encodeURIComponent(challengeId)}`;
export const challengeJoinPath = (code) => `/challenges/join/${encodeURIComponent(code)}`;

// Admin pages
export const ADMIN_PAGE_URL = '/admin';
export const ADMIN_CONTACT_FORM_PAGE_URL = `${ADMIN_PAGE_URL}/contact-forms`;
export const ADMIN_USERS_PAGE_URL = `${ADMIN_PAGE_URL}/users`;
export const ADMIN_EVENTS_PAGE_URL = `${ADMIN_PAGE_URL}/events`;
export const ADMIN_PROMO_CODES_PAGE_URL = `${ADMIN_PAGE_URL}/promo-codes`;
export const ADMIN_OFFERS_PAGE_URL = `${ADMIN_PAGE_URL}/offers`;
// How often each travel offer card was seen and clicked (docs/API.md "Travel offers")
export const ADMIN_OFFER_RESULTS_PAGE_URL = `${ADMIN_PAGE_URL}/offer-results`;
// Feedback sent from the map (docs/API.md "Feedback")
export const ADMIN_FEEDBACK_PAGE_URL = `${ADMIN_PAGE_URL}/feedback`;
// Gift codes and referral rewards (docs/API.md "Admin")
export const ADMIN_GIFTS_PAGE_URL = `${ADMIN_PAGE_URL}/gifts`;
// What each creator's code has earned, and marking it paid (docs/API.md "Creator payouts")
export const ADMIN_CREATORS_PAGE_URL = `${ADMIN_PAGE_URL}/creators`;
// The print shop's orders: sending one to the printer again, refunding (docs/API.md "The print shop")
export const ADMIN_SHOP_PAGE_URL = `${ADMIN_PAGE_URL}/shop`;

// Dev server only (not routed in production builds)
export const DEV_SELECT_LAB_PAGE_URL = '/dev/select-lab';
// The design lab: designs drawn several ways, to pick from (15 Dec 2026, the user's wish; named
// the button lab until 16 Dec 2026, whose address still opens it)
export const DEV_DESIGN_LAB_PAGE_URL = '/dev/design-lab';
export const DEV_OLD_BUTTON_LAB_PAGE_URL = '/dev/button-lab';
// The hero lab: the home page's top drawn radically different ways, to pick from (22 Dec 2026, the
// user's wish)
export const DEV_HERO_LAB_PAGE_URL = '/dev/hero-lab';
// The celebration lab: the screen a country marked visited plays, drawn new ways, to pick from (24
// Dec 2026, the user's wish)
export const DEV_CELEBRATION_LAB_PAGE_URL = '/dev/celebration-lab';
// New looks for the medal, share and social images, to pick from (22 Dec 2026)
export const DEV_SHARE_CARD_LAB_PAGE_URL = '/dev/share-cards';
// The site's other pictures, as drawn today (24 Dec 2026): the poster, postcards, stories, videos
export const DEV_PICTURE_LAB_PAGE_URL = '/dev/pictures';
// The map page's "This map can't be opened" screen, a page for each reason it shows, to design with
export const DEV_MAP_ERROR_SESSION_PAGE_URL = '/dev/map-error/session';
export const DEV_MAP_ERROR_NOT_FOUND_PAGE_URL = '/dev/map-error/not-found';
export const DEV_MAP_ERROR_OFFLINE_PAGE_URL = '/dev/map-error/offline';
// The main button tried in other colours on copies of a few containers (21 Dec 2026, the user's wish)
export const DEV_BUTTON_COLOUR_LAB_PAGE_URL = '/dev/button-colours';
// Every stamp the site draws, grouped by kind (22 Dec 2026, the user's wish)
export const DEV_STAMP_LAB_PAGE_URL = '/dev/stamps';
// The scrapbook's cover and pages, to design with: one look, its pages laid out several ways (24 Dec
// 2026, the user's wish)
export const DEV_SCRAPBOOK_LAB_PAGE_URL = '/dev/scrapbook-lab';
// Every postage stamp the scrapbook sticks on, one for every country (25 Dec 2026, the user's wish)
export const DEV_POSTAGE_STAMP_LAB_PAGE_URL = '/dev/postage-stamps';
// Our own adverts, each as it shows, and the scenes their pictures are photographed from (29 Dec
// 2026, the user: "just create a dev page and make them there so we can take a proper photo")
export const DEV_HOUSE_CARD_LAB_PAGE_URL = '/dev/house-cards';
// For site map
export const PUBLIC_STATIC_ROUTES = [
  HOME_PAGE_URL,
  ABOUT_PAGE_URL,
  FAQ_PAGE_URL,
  PRICING_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  CONTACT_PAGE_URL,
  LEGAL_AGREEMENTS_PAGE_URL,
];

// Browser-only pages (signed in, admin, email links)
// Hosts send these to the app shell; any other unknown URL gets the real 404
export const CLIENT_ONLY_ROUTE_PREFIXES = [
  ADMIN_PAGE_URL,
  ACCOUNT_PAGE_URL,
  LOGIN_PAGE_URL,
  SIGN_UP_PAGE_URL,
  FORGOT_PASS_PAGE_URL,
  VERIFY_EMAIL_PAGE_URL.split('/:')[0],
  RESET_PASS_PAGE_URL.split('/:')[0],
  MAINTENANCE_PAGE_URL,
  MAP_PAGE_URL,
  MAP_BY_ID_PAGE_URL.split('/:')[0],
  PASSPORT_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  TRIP_PAGE_URL.split('/:')[0],
  WELCOME_PAGE_URL,
  SHARED_PAGE_URL.split('/:')[0],
  EMBED_PAGE_URL.split('/:')[0],
  GUESS_PAGE_URL.split('/:')[0],
  SHOW_PAGE_URL.split('/:')[0],
  POSTCARD_PAGE_URL.split('/:')[0],
  INVITE_PAGE_URL.split('/:')[0],
  SENT_TRIP_PAGE_URL.split('/:')[0],
  CHALLENGES_PAGE_URL,
  VS_PAGE_URL,
  GIFTS_PAGE_URL,
  GIFT_PAGE_URL.split('/:')[0],
  // The print shop, browser-only for now (its product list could be pre-rendered later)
  SHOP_PAGE_URL,
  IMPORT_PAGE_URL,
  SCAN_PAGE_URL,
  UNSUBSCRIBE_PAGE_URL,
  COMPARE_PAGE_URL,
  // The credits, browser-only: built from the photo credits and the landmark list as it opens
  CREDITS_PAGE_URL,
];

// Browser-only pages robots.txt leaves open (19 Dec 2026, the SEO review: playbook S5). The
// public pages link to them, so blocked they could be listed in Google with no content; open,
// Google reads the app shell's noindex and leaves them out. None has a secret in its address.
// Every other browser-only page stays blocked (scripts/lib/robotsTxt.mjs).
export const ROBOTS_CRAWLED_PAGES = [
  LOGIN_PAGE_URL,
  SIGN_UP_PAGE_URL,
  FORGOT_PASS_PAGE_URL,
  ACCOUNT_PAGE_URL,
  GIFTS_PAGE_URL,
  SHOP_PAGE_URL,
  IMPORT_PAGE_URL,
  CREDITS_PAGE_URL,
];

// Not pages, but kept out of the crawl too: an offer card's link (`/go/<id>`), which counts a
// click and sends on to the partner (docs/API.md "Travel offers")
export const ROBOTS_BLOCKED_PATHS = ['/go/'];

// Pages whose address carries a secret (share code, invite token, password-reset or
// email-verification link): analytics is paused there (utils/analytics/privacy.js)
export const ANALYTICS_EXCLUDED_PREFIXES = [
  SHARED_PAGE_URL.split('/:')[0],
  // A share code, on someone else's website (and its visitors never saw our cookie banner)
  EMBED_PAGE_URL.split('/:')[0],
  // A game's code: its players' guesses and names
  GUESS_PAGE_URL.split('/:')[0],
  // A slideshow's code: someone's own photos
  SHOW_PAGE_URL.split('/:')[0],
  // A postcard's code: someone's message, and perhaps their photo
  POSTCARD_PAGE_URL.split('/:')[0],
  CHALLENGE_JOIN_PAGE_URL.split('/:')[0],
  // A Vs mode comparison's join code
  VS_JOIN_PAGE_URL.split('/:')[0],
  // A gift's code is worth a year of a plan
  GIFT_PAGE_URL.split('/:')[0],
  // Its query is a signed link to someone's account
  UNSUBSCRIBE_PAGE_URL,
  INVITE_PAGE_URL.split('/:')[0],
  // A sent trip's token
  SENT_TRIP_PAGE_URL.split('/:')[0],
  RESET_PASS_PAGE_URL.split('/:')[0],
  VERIFY_EMAIL_PAGE_URL.split('/:')[0],
];

// Pages with an id or a secret in the address: analytics only ever sees the pattern. A
// pattern with something after its id (the passports) is matched whole; the others cover
// anything under their prefix (utils/analytics/privacy.js)
export const ANALYTICS_REDACTED_ROUTES = [
  CHALLENGE_JOIN_PAGE_URL,
  // Before the comparison's page, so a join code is never read as an id
  VS_JOIN_PAGE_URL,
  VS_GROUP_PAGE_URL,
  GIFT_PAGE_URL,
  CHALLENGE_PAGE_URL,
  SHOP_ORDER_PAGE_URL,
  MAP_PASSPORT_PAGE_URL,
  MAP_BUCKET_LIST_PAGE_URL,
  MAP_SCRAPBOOK_PAGE_URL,
  MAP_TRIPS_PAGE_URL,
  SHARED_PASSPORT_PAGE_URL,
  SHARED_PAGE_URL,
  EMBED_PAGE_URL,
  GUESS_PAGE_URL,
  SHOW_PAGE_URL,
  POSTCARD_PAGE_URL,
  INVITE_PAGE_URL,
  SENT_TRIP_PAGE_URL,
  RESET_PASS_PAGE_URL,
  VERIFY_EMAIL_PAGE_URL,
  MAP_BY_ID_PAGE_URL,
  TRIP_PAGE_URL,
  // A country's credits: a place, which analytics never carries
  CREDITS_PLACE_PAGE_URL,
];

// Sitemap lastmod per page (YYYY-MM-DD): the day its words last changed, never the build's, so
// move a page's date forward only when its writing changes (playbook S2; filled in 19 Dec 2026,
// the SEO review, from each page's history). The guides' index takes the later of its own date
// and its newest guide's check (scripts/lib/sitemapEntries.mjs).
export const ROUTE_SITEMAP_META = {
  [HOME_PAGE_URL]: { lastmod: '2027-01-01' },
  [ABOUT_PAGE_URL]: { lastmod: '2026-12-29' },
  [FAQ_PAGE_URL]: { lastmod: '2026-12-26' },
  [PRICING_PAGE_URL]: { lastmod: '2026-12-28' },
  [DAILY_LANDMARK_PAGE_URL]: { lastmod: '2026-12-26' },
  [CONTACT_PAGE_URL]: { lastmod: '2026-11-16' },
  [LEGAL_AGREEMENTS_PAGE_URL]: { lastmod: '2027-01-02' },
  [TRAVEL_PAGE_URL]: { lastmod: '2026-12-26' },
  // Each continent's page by its introduction's day (utils/countries/continentIntros.js), or its
  // newest guide's check when that's later
  ...Object.fromEntries(Object.keys(CONTINENT_INTROS).map((continent) => [continentPagePath(continent), { lastmod: CONTINENT_INTROS_WRITTEN }])),
};
