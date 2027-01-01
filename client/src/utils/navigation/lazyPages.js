import { createElement, lazy } from 'react';
import { matchPath } from 'react-router-dom';
// Constants
import {
  ABOUT_PAGE_URL,
  FAQ_PAGE_URL,
  ACCOUNT_PAGE_URL,
  ADMIN_CONTACT_FORM_PAGE_URL,
  ADMIN_EVENTS_PAGE_URL,
  ADMIN_OFFERS_PAGE_URL,
  ADMIN_OFFER_RESULTS_PAGE_URL,
  ADMIN_FEEDBACK_PAGE_URL,
  ADMIN_GIFTS_PAGE_URL,
  ADMIN_CREATORS_PAGE_URL,
  ADMIN_SHOP_PAGE_URL,
  SHOP_PAGE_URL,
  SHOP_ORDERS_PAGE_URL,
  CHALLENGES_PAGE_URL,
  VS_PAGE_URL,
  GIFTS_PAGE_URL,
  COMPARE_PAGE_URL,
  IMPORT_PAGE_URL,
  SCAN_PAGE_URL,
  CREDITS_PAGE_URL,
  CREDITS_PLACE_PAGE_URL,
  CREDITS_SECTION_PAGE_URL,
  ADMIN_PAGE_URL,
  ADMIN_PROMO_CODES_PAGE_URL,
  ADMIN_USERS_PAGE_URL,
  CONTACT_PAGE_URL,
  DEV_SELECT_LAB_PAGE_URL,
  DEV_DESIGN_LAB_PAGE_URL,
  DEV_HERO_LAB_PAGE_URL,
  DEV_CELEBRATION_LAB_PAGE_URL,
  DEV_SHARE_CARD_LAB_PAGE_URL,
  DEV_PICTURE_LAB_PAGE_URL,
  DEV_STAMP_LAB_PAGE_URL,
  DEV_SCRAPBOOK_LAB_PAGE_URL,
  DEV_POSTAGE_STAMP_LAB_PAGE_URL,
  DEV_HOUSE_CARD_LAB_PAGE_URL,
  DEV_MAP_ERROR_SESSION_PAGE_URL,
  DEV_MAP_ERROR_NOT_FOUND_PAGE_URL,
  DEV_MAP_ERROR_OFFLINE_PAGE_URL,
  DEV_BUTTON_COLOUR_LAB_PAGE_URL,
  FORGOT_PASS_PAGE_URL,
  LEGAL_AGREEMENTS_PAGE_URL,
  LOGIN_PAGE_URL,
  MAINTENANCE_PAGE_URL,
  PRICING_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  SIGN_UP_PAGE_URL,
  MAP_PAGE_URL,
  PASSPORT_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  TRIPS_PAGE_URL,
  WELCOME_PAGE_URL,
  WELCOME_PLAN_PAGE_URL,
  UNSUBSCRIBE_PAGE_URL,
  MAP_BY_ID_PAGE_URL,
  MAP_PASSPORT_PAGE_URL,
  SHARED_PASSPORT_PAGE_URL,
  MAP_BUCKET_LIST_PAGE_URL,
  MAP_SCRAPBOOK_PAGE_URL,
  MAP_TRIPS_PAGE_URL,
  TRIP_PAGE_URL,
  SHARED_PAGE_URL,
  EMBED_PAGE_URL,
  GUESS_PAGE_URL,
  SHOW_PAGE_URL,
  POSTCARD_PAGE_URL,
  INVITE_PAGE_URL,
  SENT_TRIP_PAGE_URL,
  CHALLENGE_JOIN_PAGE_URL,
  CHALLENGE_PAGE_URL,
  VS_JOIN_PAGE_URL,
  VS_GROUP_PAGE_URL,
  GIFT_PAGE_URL,
  SHOP_ORDER_PAGE_URL,
  SHOP_PRODUCT_PAGE_URL,
  RESET_PASS_PAGE_URL,
  VERIFY_EMAIL_PAGE_URL,
  TRAVEL_PAGE_URL,
  continentPagePath,
  monthPagePath,
} from '../constants/routes';
// Country guides
import { COUNTRY_PAGES, HAS_COUNTRY_PAGES, loadCountryIndex, loadCountryPage } from '../countries/countryPages';
import { continentsWithPages, guidePathOf } from '../countries/countryRoutes';
import { HAS_MONTH_PAGES, MONTH_PAGES, loadMonthPage } from '../months/monthPages';
// Stylesheets
import { ensureFullSheet } from './fullSheet';

// lazy() that renders straight away once its code is loaded (no loading screen)
const lazyLoaded = (load) => {
  let loaded = null;
  const preload = () => load().then((module) => (loaded = module));
  const Page = lazy(() => (loaded ? { then: (resolve) => resolve(loaded) } : preload()));
  Page.preload = preload;
  return Page;
};
// A page of the app: its code and the full stylesheet arrive together (fullSheet.js)
const lazyPage = (load) => lazyLoaded(() => Promise.all([load(), ensureFullSheet()]).then(([module]) => module));
// A public page (pre-rendered, or the sign-in pages one step from one): drawn with the public pages'
// stylesheet, which a build makes from the files these pages load. scripts/lib/publicPageFiles.mjs
// finds the pages by their publicPage calls, so a page that isn't public never takes one.
const publicPage = lazyLoaded;

// Public pages
export const AboutPage = publicPage(() => import('@/pages/about/AboutPage'));
// Lazy since audit 2 (22 Dec 2026): in the first download, every page paid for its words. Its
// FAQPage structured data is written at build time, so search is unaffected.
export const FaqPage = publicPage(() => import('@/pages/faq/FaqPage'));
export const ContactPage = publicPage(() => import('@/pages/contact/ContactPage'));
export const PricingPage = publicPage(() => import('@/pages/pricing/PricingPage'));
export const DailyLandmarkPage = publicPage(() => import('@/pages/daily/DailyLandmarkPage'));
export const TermAndPoliciesPage = publicPage(() => import('@/pages/policies/TermAndPoliciesPage'));
export const MaintenancePage = lazyPage(() => import('@/pages/maintenance/MaintenancePage'));
export const Error404 = publicPage(() => import('@/pages/error/Error404'));
// Admin
export const AdminDashboardPage = lazyPage(() => import('@/pages/admin/AdminDashboardPage'));
export const ContactFormAdminPage = lazyPage(() => import('@/pages/contact/admin/ContactFormAdminPage'));
export const AdminUsersPage = lazyPage(() => import('@/pages/admin/AdminUsersPage'));
export const AdminEventsPage = lazyPage(() => import('@/pages/admin/AdminEventsPage'));
export const AdminPromoCodesPage = lazyPage(() => import('@/pages/admin/AdminPromoCodesPage'));
export const AdminOffersPage = lazyPage(() => import('@/pages/admin/AdminOffersPage'));
export const AdminOfferResultsPage = lazyPage(() => import('@/pages/admin/AdminOfferResultsPage'));
export const AdminFeedbackPage = lazyPage(() => import('@/pages/admin/AdminFeedbackPage'));
export const AdminGiftsPage = lazyPage(() => import('@/pages/admin/AdminGiftsPage'));
export const AdminCreatorsPage = lazyPage(() => import('@/pages/admin/AdminCreatorsPage'));
export const AdminShopPage = lazyPage(() => import('@/pages/admin/AdminShopPage'));
// Users
export const AccountPage = lazyPage(() => import('@/pages/account/AccountPage'));
export const LoginPage = publicPage(() => import('@/users/login/LoginPage'));
export const RegisterPage = publicPage(() => import('@/users/register/RegisterPage'));
export const VerifyEmailPage = publicPage(() => import('@/users/verify/VerifyEmailPage'));
export const ForgettenPasswordPage = publicPage(() => import('@/users/password/ForgettenPasswordPage'));
export const ResetLostPasswordPage = publicPage(() => import('@/users/password/ResetLostPasswordPage'));
// The travel app (signed in, or a share link)
export const MapPage = lazyPage(() => import('@/pages/map/MapPage'));
export const TripPage = lazyPage(() => import('@/pages/trips/TripPage'));
export const WelcomePage = lazyPage(() => import('@/pages/onboarding/WelcomePage'));
// Straight after sign-up: pick a plan, then the map's setup (25 Dec 2026)
export const WelcomePlanPage = lazyPage(() => import('@/pages/onboarding/WelcomePlanPage'));
export const SharedPage = lazyPage(() => import('@/pages/shared/SharedPage'));
// A map framed on someone's website (23 Nov 2026)
export const EmbedPage = lazyPage(() => import('@/pages/embed/EmbedPage'));
// A "Guess where I was" game (23 Nov 2026)
export const GuessPage = lazyPage(() => import('@/pages/guess/GuessPage'));
export const ShowPage = lazyPage(() => import('@/pages/show/ShowPage'));
export const PostcardPage = lazyPage(() => import('@/pages/postcard/PostcardPage'));
export const InviteAcceptPage = lazyPage(() => import('@/pages/invite/InviteAcceptPage'));
export const SentTripPage = lazyPage(() => import('@/pages/sentTrip/SentTripPage'));
export const ChallengesPage = lazyPage(() => import('@/pages/challenges/ChallengesPage'));
export const ChallengePage = lazyPage(() => import('@/pages/challenges/ChallengePage'));
export const ChallengeJoinPage = lazyPage(() => import('@/pages/challenges/ChallengeJoinPage'));
export const VsPage = lazyPage(() => import('@/pages/vs/VsPage'));
export const VsGroupPage = lazyPage(() => import('@/pages/vs/VsGroupPage'));
export const VsJoinPage = lazyPage(() => import('@/pages/vs/VsJoinPage'));
// Gifts of a year of a plan (docs/API.md "Gifts")
export const GiftsPage = lazyPage(() => import('@/pages/gifts/GiftsPage'));
export const ComparePage = lazyPage(() => import('@/pages/compare/ComparePage'));
export const GiftPage = lazyPage(() => import('@/pages/gifts/GiftPage'));
// The print shop (docs/API.md "The print shop")
export const ShopPage = lazyPage(() => import('@/pages/shop/ShopPage'));
export const ShopProductPage = lazyPage(() => import('@/pages/shop/ShopProductPage'));
export const ShopOrdersPage = lazyPage(() => import('@/pages/shop/ShopOrdersPage'));
export const ShopOrderPage = lazyPage(() => import('@/pages/shop/ShopOrderPage'));
// Bringing your travels from Polarsteps (docs/API.md "Importing from Polarsteps")
export const ImportPage = lazyPage(() => import('@/pages/import/ImportPage'));
export const ScanPage = lazyPage(() => import('@/pages/scan/ScanPage'));
// An email's unsubscribe link (docs/API.md "Emails")
export const UnsubscribePage = lazyPage(() => import('@/pages/unsubscribe/UnsubscribePage'));
// Who took the site's photos, and their licences (/credits)
export const CreditsPage = lazyPage(() => import('@/pages/credits/CreditsPage'));
// A section of the credits (/credits/:section), and one country's photos in it (/credits/:section/:place)
export const CreditsSectionPage = lazyPage(() => import('@/pages/credits/CreditsSectionPage'));
export const CreditsPlacePage = lazyPage(() => import('@/pages/credits/CreditsPlacePage'));
// A map's passport (/maps/:mapId/passport, /shared/:code/passport, and your own at /passport)
export const PassportPage = lazyPage(() => import('@/pages/passport/PassportPage'));
// A map's bucket list, written and changed (/maps/:mapId/bucket-list, and your own at /bucket-list)
export const BucketListPage = lazyPage(() => import('@/pages/bucketList/BucketListPage'));
// The scrapbook of the landmarks seen on a map (/maps/:mapId/scrapbook, and your own at /scrapbook)
export const ScrapbookPage = lazyPage(() => import('@/pages/scrapbook/ScrapbookPage'));
// Every trip on a map (/maps/:mapId/trips, and your own at /trips)
export const MapTripsPage = lazyPage(() => import('@/pages/trips/MapTripsPage'));
// Dev server only: null in production builds, so the page isn't bundled
export const SelectLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/SelectLabPage')) : null;
export const DesignLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/DesignLabPage')) : null;
export const HeroLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/HeroLabPage')) : null;
export const CelebrationLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/CelebrationLabPage')) : null;
export const ShareCardLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/ShareCardLabPage')) : null;
export const PictureLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/PictureLabPage')) : null;
export const StampLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/StampLabPage')) : null;
export const ScrapbookLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/ScrapbookLabPage')) : null;
export const PostageStampLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/PostageStampLabPage')) : null;
export const HouseCardLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/HouseCardLabPage')) : null;
export const MapErrorDraftPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/MapErrorDraftPage')) : null;
export const ButtonColourLabPage = import.meta.env.DEV ? lazyPage(() => import('@/pages/dev/ButtonColourLabPage')) : null;

// Country guides (src/content/countries/): a page's code and its content load together, so
// its first render is complete, as the pre-render needs. One page per guide, from the
// checked files (drafts too on the dev server); with none, no index, no routes, no chunks.
const withContent = (loadPage, loadContent, prop) => () =>
  Promise.all([loadPage(), loadContent()]).then(([module, content]) => ({
    default: function PageWithContent() {
      return createElement(module.default, { [prop]: content });
    },
  }));

export const CountriesIndexPage = HAS_COUNTRY_PAGES
  ? publicPage(withContent(() => import('@/pages/countries/CountriesIndexPage'), loadCountryIndex, 'pages'))
  : null;
// A page per continent with guides (/travel/europe; 26 Dec 2026, the user's wish), with that
// continent's rows of the index
export const CONTINENT_GUIDE_PAGES = HAS_COUNTRY_PAGES
  ? continentsWithPages(COUNTRY_PAGES).map((continent) => ({
      continent,
      path: continentPagePath(continent),
      Page: publicPage(
        withContent(
          () => import('@/pages/countries/ContinentPage'),
          () => loadCountryIndex().then((rows) => rows.filter((row) => row.continentSlug === continent)),
          'pages',
        ),
      ),
    }))
  : [];
export const COUNTRY_GUIDE_PAGES = HAS_COUNTRY_PAGES
  ? COUNTRY_PAGES.map((page) => ({
      slug: page.slug,
      path: guidePathOf(page),
      Page: publicPage(withContent(() => import('@/pages/countries/CountryPage'), () => loadCountryPage(page.slug), 'page')),
    }))
  : [];

// "Where to go in <month>" (src/content/months/): the same, one page per month this build
// has; with none, no routes and no chunk
export const MONTH_GUIDE_PAGES = HAS_MONTH_PAGES
  ? MONTH_PAGES.map(({ slug }) => ({
      slug,
      path: monthPagePath(slug),
      Page: publicPage(withContent(() => import('@/pages/months/MonthPage'), () => loadMonthPage(slug), 'page')),
    }))
  : [];

// Static paths -> page ('*' is the 404 page)
const PAGES_BY_PATH = {
  [ABOUT_PAGE_URL]: AboutPage,
  [FAQ_PAGE_URL]: FaqPage,
  [CONTACT_PAGE_URL]: ContactPage,
  [PRICING_PAGE_URL]: PricingPage,
  [DAILY_LANDMARK_PAGE_URL]: DailyLandmarkPage,
  [LEGAL_AGREEMENTS_PAGE_URL]: TermAndPoliciesPage,
  [MAINTENANCE_PAGE_URL]: MaintenancePage,
  [ADMIN_PAGE_URL]: AdminDashboardPage,
  [ADMIN_CONTACT_FORM_PAGE_URL]: ContactFormAdminPage,
  [ADMIN_USERS_PAGE_URL]: AdminUsersPage,
  [ADMIN_EVENTS_PAGE_URL]: AdminEventsPage,
  [ADMIN_PROMO_CODES_PAGE_URL]: AdminPromoCodesPage,
  [ADMIN_OFFERS_PAGE_URL]: AdminOffersPage,
  [ADMIN_OFFER_RESULTS_PAGE_URL]: AdminOfferResultsPage,
  [ADMIN_FEEDBACK_PAGE_URL]: AdminFeedbackPage,
  [ADMIN_GIFTS_PAGE_URL]: AdminGiftsPage,
  [ADMIN_CREATORS_PAGE_URL]: AdminCreatorsPage,
  [ADMIN_SHOP_PAGE_URL]: AdminShopPage,
  [CHALLENGES_PAGE_URL]: ChallengesPage,
  [VS_PAGE_URL]: VsPage,
  [GIFTS_PAGE_URL]: GiftsPage,
  [SHOP_PAGE_URL]: ShopPage,
  [SHOP_ORDERS_PAGE_URL]: ShopOrdersPage,
  [COMPARE_PAGE_URL]: ComparePage,
  [IMPORT_PAGE_URL]: ImportPage,
  [SCAN_PAGE_URL]: ScanPage,
  [CREDITS_PAGE_URL]: CreditsPage,
  [ACCOUNT_PAGE_URL]: AccountPage,
  [LOGIN_PAGE_URL]: LoginPage,
  [SIGN_UP_PAGE_URL]: RegisterPage,
  [FORGOT_PASS_PAGE_URL]: ForgettenPasswordPage,
  [MAP_PAGE_URL]: MapPage,
  [PASSPORT_PAGE_URL]: PassportPage,
  [BUCKET_LIST_PAGE_URL]: BucketListPage,
  [SCRAPBOOK_PAGE_URL]: ScrapbookPage,
  [TRIPS_PAGE_URL]: MapTripsPage,
  [WELCOME_PAGE_URL]: WelcomePage,
  [WELCOME_PLAN_PAGE_URL]: WelcomePlanPage,
  [UNSUBSCRIBE_PAGE_URL]: UnsubscribePage,
  ...(SelectLabPage ? { [DEV_SELECT_LAB_PAGE_URL]: SelectLabPage } : {}),
  ...(DesignLabPage ? { [DEV_DESIGN_LAB_PAGE_URL]: DesignLabPage } : {}),
  ...(HeroLabPage ? { [DEV_HERO_LAB_PAGE_URL]: HeroLabPage } : {}),
  ...(CelebrationLabPage ? { [DEV_CELEBRATION_LAB_PAGE_URL]: CelebrationLabPage } : {}),
  ...(ShareCardLabPage ? { [DEV_SHARE_CARD_LAB_PAGE_URL]: ShareCardLabPage } : {}),
  ...(PictureLabPage ? { [DEV_PICTURE_LAB_PAGE_URL]: PictureLabPage } : {}),
  ...(StampLabPage ? { [DEV_STAMP_LAB_PAGE_URL]: StampLabPage } : {}),
  ...(ScrapbookLabPage ? { [DEV_SCRAPBOOK_LAB_PAGE_URL]: ScrapbookLabPage } : {}),
  ...(PostageStampLabPage ? { [DEV_POSTAGE_STAMP_LAB_PAGE_URL]: PostageStampLabPage } : {}),
  ...(HouseCardLabPage ? { [DEV_HOUSE_CARD_LAB_PAGE_URL]: HouseCardLabPage } : {}),
  ...(ButtonColourLabPage ? { [DEV_BUTTON_COLOUR_LAB_PAGE_URL]: ButtonColourLabPage } : {}),
  ...(MapErrorDraftPage
    ? {
        [DEV_MAP_ERROR_SESSION_PAGE_URL]: MapErrorDraftPage,
        [DEV_MAP_ERROR_NOT_FOUND_PAGE_URL]: MapErrorDraftPage,
        [DEV_MAP_ERROR_OFFLINE_PAGE_URL]: MapErrorDraftPage,
      }
    : {}),
  ...(CountriesIndexPage ? { [TRAVEL_PAGE_URL]: CountriesIndexPage } : {}),
  ...Object.fromEntries(CONTINENT_GUIDE_PAGES.map(({ path, Page }) => [path, Page])),
  ...Object.fromEntries(COUNTRY_GUIDE_PAGES.map(({ path, Page }) => [path, Page])),
  ...Object.fromEntries(MONTH_GUIDE_PAGES.map(({ path, Page }) => [path, Page])),
  '*': Error404,
};

// A map's own address, /map or /maps/:mapId (not its passport's or bucket list's): App draws the
// map's loading screen there at once, so main.jsx doesn't hold the first render for its code
const MAP_BY_ID_PATH = /^\/maps\/[^/]+\/?$/i;
export const isMapPagePath = (path) => /^\/map\/?$/i.test(path) || MAP_BY_ID_PATH.test(path);

// Addresses with an id or a code in them -> page, as App's routes have them (21 Dec 2026, the
// user's report: a trip's address, opened afresh, showed "The content is loading, please wait..."
// while its code downloaded, as the first render waited only for pages with a fixed address).
// Matched as the router matches, ignoring case; a fixed address (PAGES_BY_PATH) first, so
// /shop/orders is never a product
const PAGES_BY_PATTERN = [
  [MAP_BY_ID_PAGE_URL, MapPage],
  [MAP_PASSPORT_PAGE_URL, PassportPage],
  [SHARED_PASSPORT_PAGE_URL, PassportPage],
  [MAP_BUCKET_LIST_PAGE_URL, BucketListPage],
  [MAP_SCRAPBOOK_PAGE_URL, ScrapbookPage],
  [MAP_TRIPS_PAGE_URL, MapTripsPage],
  [TRIP_PAGE_URL, TripPage],
  [SHARED_PAGE_URL, SharedPage],
  [EMBED_PAGE_URL, EmbedPage],
  [GUESS_PAGE_URL, GuessPage],
  [SHOW_PAGE_URL, ShowPage],
  [POSTCARD_PAGE_URL, PostcardPage],
  [INVITE_PAGE_URL, InviteAcceptPage],
  [SENT_TRIP_PAGE_URL, SentTripPage],
  [CHALLENGE_JOIN_PAGE_URL, ChallengeJoinPage],
  [CHALLENGE_PAGE_URL, ChallengePage],
  [VS_JOIN_PAGE_URL, VsJoinPage],
  [VS_GROUP_PAGE_URL, VsGroupPage],
  [GIFT_PAGE_URL, GiftPage],
  [SHOP_ORDER_PAGE_URL, ShopOrderPage],
  [SHOP_PRODUCT_PAGE_URL, ShopProductPage],
  [CREDITS_PLACE_PAGE_URL, CreditsPlacePage],
  [CREDITS_SECTION_PAGE_URL, CreditsSectionPage],
  [RESET_PASS_PAGE_URL, ResetLostPasswordPage],
  [VERIFY_EMAIL_PAGE_URL, VerifyEmailPage],
];

// The lazy page an address opens, or null (the home page is in the first download)
const pageAt = (path) => PAGES_BY_PATH[path] ?? PAGES_BY_PATTERN.find(([pattern]) => matchPath(pattern, path))?.[1] ?? null;

// Load a page's code ahead of time (hover prefetch, and the first render, which waits for it so
// a page is drawn whole: main.jsx), whatever its address
export const preloadPage = (path) => {
  const page = pageAt(path);
  return page ? page.preload().then(() => undefined, () => undefined) : Promise.resolve();
};
