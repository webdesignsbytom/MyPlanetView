import React, { Suspense, useEffect, useRef, useState } from 'react';
import { Routes, Route, Navigate, useLocation } from 'react-router-dom';
// Components
import LoadingScreen from './components/utils/LoadingScreen';
import MapLoadingScreen from './components/map/MapLoadingScreen';
import MapLoading from './components/map/MapLoading';
// Hooks
import useScrollToTopOnRouteChange from './utils/functions/scrollToTop';
import useFocusMainOnRouteChange from './hooks/FocusMainOnRouteChange';
import OfflineNotice from './components/utils/OfflineNotice';
import MovedPage from './components/utils/MovedPage';
import UpgradeDialogHost from './components/plans/UpgradeDialogHost';
import useRememberPromoCode from './hooks/useRememberPromoCode';
import useRememberVisitSource from './hooks/useRememberVisitSource';
import useSignedInPreloads from './hooks/useSignedInPreloads';
// Constants
import {
  ABOUT_PAGE_URL,
  ACCOUNT_PAGE_URL,
  ADMIN_PAGE_URL,
  ADMIN_CONTACT_FORM_PAGE_URL,
  ADMIN_EVENTS_PAGE_URL,
  ADMIN_PROMO_CODES_PAGE_URL,
  ADMIN_OFFERS_PAGE_URL,
  ADMIN_OFFER_RESULTS_PAGE_URL,
  ADMIN_FEEDBACK_PAGE_URL,
  ADMIN_GIFTS_PAGE_URL,
  ADMIN_CREATORS_PAGE_URL,
  ADMIN_SHOP_PAGE_URL,
  ADMIN_USERS_PAGE_URL,
  CONTACT_PAGE_URL,
  TRAVEL_PAGE_URL,
  FAQ_PAGE_URL,
  PRICING_PAGE_URL,
  DAILY_LANDMARK_PAGE_URL,
  MOVED_PAGES,
  MOVED_APP_PAGES,
  FORGOT_PASS_PAGE_URL,
  HOME_PAGE_URL,
  LEGAL_AGREEMENTS_PAGE_URL,
  LOGIN_PAGE_URL,
  MAINTENANCE_PAGE_URL,
  RESET_PASS_PAGE_URL,
  SIGN_UP_PAGE_URL,
  VERIFY_EMAIL_PAGE_URL,
  DEV_SELECT_LAB_PAGE_URL,
  DEV_DESIGN_LAB_PAGE_URL,
  DEV_HERO_LAB_PAGE_URL,
  DEV_CELEBRATION_LAB_PAGE_URL,
  DEV_OLD_BUTTON_LAB_PAGE_URL,
  DEV_BUTTON_COLOUR_LAB_PAGE_URL,
  DEV_SHARE_CARD_LAB_PAGE_URL,
  DEV_PICTURE_LAB_PAGE_URL,
  DEV_STAMP_LAB_PAGE_URL,
  DEV_SCRAPBOOK_LAB_PAGE_URL,
  DEV_POSTAGE_STAMP_LAB_PAGE_URL,
  DEV_HOUSE_CARD_LAB_PAGE_URL,
  DEV_MAP_ERROR_SESSION_PAGE_URL,
  DEV_MAP_ERROR_NOT_FOUND_PAGE_URL,
  DEV_MAP_ERROR_OFFLINE_PAGE_URL,
  MAP_PAGE_URL,
  MAP_BY_ID_PAGE_URL,
  TRIP_PAGE_URL,
  WELCOME_PAGE_URL,
  WELCOME_PLAN_PAGE_URL,
  SHARED_PAGE_URL,
  EMBED_PAGE_URL,
  GUESS_PAGE_URL,
  SHOW_PAGE_URL,
  POSTCARD_PAGE_URL,
  isEmbedPath,
  INVITE_PAGE_URL,
  SENT_TRIP_PAGE_URL,
  CHALLENGES_PAGE_URL,
  CHALLENGE_PAGE_URL,
  CHALLENGE_JOIN_PAGE_URL,
  VS_PAGE_URL,
  VS_GROUP_PAGE_URL,
  VS_JOIN_PAGE_URL,
  GIFTS_PAGE_URL,
  COMPARE_PAGE_URL,
  GIFT_PAGE_URL,
  SHOP_PAGE_URL,
  SHOP_PRODUCT_PAGE_URL,
  SHOP_ORDERS_PAGE_URL,
  SHOP_ORDER_PAGE_URL,
  IMPORT_PAGE_URL,
  SCAN_PAGE_URL,
  UNSUBSCRIBE_PAGE_URL,
  CREDITS_PAGE_URL,
  CREDITS_PLACE_PAGE_URL,
  CREDITS_SECTION_PAGE_URL,
  MAP_PASSPORT_PAGE_URL,
  PASSPORT_PAGE_URL,
  SHARED_PASSPORT_PAGE_URL,
  MAP_BUCKET_LIST_PAGE_URL,
  BUCKET_LIST_PAGE_URL,
  MAP_SCRAPBOOK_PAGE_URL,
  SCRAPBOOK_PAGE_URL,
  MAP_TRIPS_PAGE_URL,
  TRIPS_PAGE_URL,
} from '@/utils/constants/routes';
import { COOKIE_CONSENT_STYLE, COOKIE_TIMER } from './utils/constants/constants';
// Analytics
import { initGA, sendPageView, stopGA, trackAddress } from './utils/analytics/initGA';
import { onCookieSettings, readConsent } from './utils/analytics/consent';
import { isAnalyticsExcluded } from './utils/analytics/privacy';
import { markTriedPath } from './utils/plans/triedParts';
// Guards
import {
  AuthenticateAdmin,
  AuthenticateDeveloper,
  AuthenticateUser,
  RedirectIfSignedIn,
} from './utils/user/AuthenticateUser';
// Eager page (entry/critical)
import HomePage from './pages/home/HomePage';
// Lazy pages (listed once in lazyPages.js)
import {
  AboutPage,
  FaqPage,
  AdminDashboardPage,
  ContactFormAdminPage,
  AdminUsersPage,
  AdminEventsPage,
  AdminPromoCodesPage,
  AdminOffersPage,
  AdminOfferResultsPage,
  AdminFeedbackPage,
  AdminGiftsPage,
  AdminCreatorsPage,
  AdminShopPage,
  ContactPage,
  PricingPage,
  DailyLandmarkPage,
  TermAndPoliciesPage,
  AccountPage,
  LoginPage,
  RegisterPage,
  VerifyEmailPage,
  ForgettenPasswordPage,
  ResetLostPasswordPage,
  MaintenancePage,
  Error404,
  SelectLabPage,
  DesignLabPage,
  HeroLabPage,
  CelebrationLabPage,
  ShareCardLabPage,
  PictureLabPage,
  StampLabPage,
  ScrapbookLabPage,
  PostageStampLabPage,
  HouseCardLabPage,
  MapErrorDraftPage,
  ButtonColourLabPage,
  MapPage,
  TripPage,
  WelcomePage,
  WelcomePlanPage,
  SharedPage,
  EmbedPage,
  GuessPage,
  ShowPage,
  PostcardPage,
  InviteAcceptPage,
  SentTripPage,
  ChallengesPage,
  ChallengePage,
  ChallengeJoinPage,
  VsPage,
  VsGroupPage,
  VsJoinPage,
  GiftsPage,
  ComparePage,
  GiftPage,
  ShopPage,
  ShopProductPage,
  ShopOrdersPage,
  ShopOrderPage,
  ImportPage,
  ScanPage,
  UnsubscribePage,
  CreditsPage,
  CreditsPlacePage,
  CreditsSectionPage,
  PassportPage,
  BucketListPage,
  ScrapbookPage,
  MapTripsPage,
  CountriesIndexPage,
  CONTINENT_GUIDE_PAGES,
  COUNTRY_GUIDE_PAGES,
  MONTH_GUIDE_PAGES,
} from './utils/navigation/lazyPages';
// Each guide's old address (/countries/<slug>), sent on to its new one
import { COUNTRY_GUIDE_MOVES } from './utils/countries/countryPages';

// Build-time pre-render: no cookie modal, no analytics
const IS_PRERENDER = Boolean(window.__PRERENDER__);

const GA_ID = import.meta.env.VITE_ANALYTICS_ID;

// Cookie pop-ups by COOKIE_CONSENT_STYLE; only the chosen one is downloaded
const COOKIE_POPUPS = {
  banner: () => import('./components/modals/CookieConsentBanner'),
  notice: () => import('./components/modals/CookieConsentBanner'),
  modal: () => import('./components/modals/CookieConsentModal'),
};

// The map's routes go straight into the map's own loading screen (the stamps), never a page
// before it: while the map page's code downloads (this Suspense, in place of App's
// LoadingScreen) and while the session is read (the guard's `waiting`; 13 Dec 2026, the user's
// wish). Its code is here, ready to go, never a chunk to wait for; and on a map's address the
// first render doesn't wait for the map page's code either (main.jsx), so the stamps are the
// first thing drawn. One loading screen round it all (MapLoading; 14 Dec 2026, the user's wish:
// "Just functions lined up on one loading screen"): each wait is a step on it, never a screen of
// its own, so the stamps and the bar are drawn once and carry on to the map.
const MAP_WAITING = <MapLoadingScreen />;

function MapRoute() {
  return (
    <MapLoading>
      <Suspense fallback={MAP_WAITING}>
        <AuthenticateUser waiting={MAP_WAITING}>
          <MapPage />
        </AuthenticateUser>
      </Suspense>
    </MapLoading>
  );
}

function App() {
  const [consent, setConsent] = useState(readConsent);
  // The cookie pop-up showing: { Cmp, fromSettings } (none on the first render, so the
  // pre-rendered pages hydrate)
  const [cookiePopup, setCookiePopup] = useState(null);
  const settingsOpener = useRef(null);
  const location = useLocation();

  useScrollToTopOnRouteChange();
  useFocusMainOnRouteChange();
  // A creator's ?code= link, kept for the visit until they sign up (in an effect)
  useRememberPromoCode();
  // Where the visit started, sent with a sign-up (docs/API.md "Where sign-ups come from")
  useRememberVisitSource();

  // A map framed on someone's website (/embed/:code) never shows our cookie pop-up: it's
  // their page, and nothing there sets a cookie or loads analytics
  const embedded = isEmbedPath(location.pathname);
  // Signed in: your challenges and bucket list fetched in the background, so their pages
  // open with them (hooks/useSignedInPreloads.js); never in a map framed elsewhere
  useSignedInPreloads(!embedded);

  // Lazy-import the cookie pop-up after the timer, until they've chosen
  useEffect(() => {
    if (consent !== null || IS_PRERENDER || embedded) return undefined;
    const t = setTimeout(async () => {
      const m = await (COOKIE_POPUPS[COOKIE_CONSENT_STYLE] || COOKIE_POPUPS.banner)();
      setCookiePopup((open) => open || { Cmp: m.default, fromSettings: false });
    }, COOKIE_TIMER);
    return () => clearTimeout(t);
  }, [consent, embedded]);

  // The footer's Cookie settings: the banner at once, showing the current choice, so a yes
  // can be withdrawn (the 'modal' style's "I Disagree" leaves the site, so it's always the banner)
  useEffect(
    () =>
      onCookieSettings(async () => {
        settingsOpener.current = document.activeElement;
        const m = await COOKIE_POPUPS.banner();
        setCookiePopup({ Cmp: m.default, fromSettings: true });
      }),
    [],
  );

  const closeCookiePopup = () => {
    const opener = cookiePopup?.fromSettings ? settingsOpener.current : null;
    setCookiePopup(null);
    if (opener?.isConnected) requestAnimationFrame(() => opener.focus());
  };
  const chooseCookies = (choice) => {
    setConsent(choice);
    closeCookiePopup();
  };

  // A no, or a yes withdrawn: GA stops sending and its cookies are deleted (initGA.js)
  useEffect(() => {
    if (consent === 'denied' && !IS_PRERENDER) stopGA(GA_ID);
  }, [consent]);

  // Every address change: GA paused on a page with a secret in its address (share, invite,
  // reset and verify links) and resumed after; then the page view, with the address
  // redacted to its route pattern (sent once GA has loaded; never for a secret page)
  useEffect(() => {
    if (IS_PRERENDER) return;
    trackAddress(GA_ID);
    sendPageView();
  }, [location.pathname, location.search]);

  // A part of a map opened (the passport, the bucket list…): its gallery card to try it stops
  // showing in this browser (utils/plans/triedParts.js)
  useEffect(() => {
    if (!IS_PRERENDER) markTriedPath(location.pathname);
  }, [location.pathname]);

  // GA only after a yes, on idle, and never first loaded on a page with a secret address
  const excluded = isAnalyticsExcluded(location.pathname);
  useEffect(() => {
    if (consent !== 'granted' || IS_PRERENDER || excluded) return;
    const id = window.requestIdleCallback
      ? requestIdleCallback(() => initGA(GA_ID))
      : setTimeout(() => initGA(GA_ID), 0);
    return () =>
      window.cancelIdleCallback ? cancelIdleCallback(id) : clearTimeout(id);
  }, [consent, excluded]);

  return (
    <>
      <OfflineNotice />
      {cookiePopup && (
        <Suspense fallback={null}>
          <cookiePopup.Cmp
            onChoice={chooseCookies}
            current={consent}
            fromSettings={cookiePopup.fromSettings}
            onClose={closeCookiePopup}
          />
        </Suspense>
      )}

      {/* The upgrade dialog, opened wherever a plan's limit is hit (useUpgradeDialog) */}
      <UpgradeDialogHost>
        <Suspense fallback={<LoadingScreen />}>
          <Routes>
            <Route path={HOME_PAGE_URL} element={<HomePage />} />
            <Route path={ABOUT_PAGE_URL} element={<AboutPage />} />
            <Route path={FAQ_PAGE_URL} element={<FaqPage />} />
            <Route path={PRICING_PAGE_URL} element={<PricingPage />} />
            <Route path={DAILY_LANDMARK_PAGE_URL} element={<DailyLandmarkPage />} />
            {/* Public pages that moved: on to the new address (the hosts send a 301 first) */}
            {[...MOVED_PAGES, ...COUNTRY_GUIDE_MOVES].map(({ from, to }) => (
              <Route key={from} path={from} element={<MovedPage to={to} />} />
            ))}
            <Route path={CONTACT_PAGE_URL} element={<ContactPage />} />

            {/* Travel guides: built from the checked content files (drafts too in development):
                /travel, a page per continent and each guide under its continent's. None checked:
                no index and no country routes, so those addresses are 404s */}
            {CountriesIndexPage ? <Route path={TRAVEL_PAGE_URL} element={<CountriesIndexPage />} /> : null}
            {CONTINENT_GUIDE_PAGES.map((continent) => (
              <Route key={continent.continent} path={continent.path} element={<continent.Page />} />
            ))}
            {COUNTRY_GUIDE_PAGES.map((guide) => (
              <Route key={guide.slug} path={guide.path} element={<guide.Page />} />
            ))}
            {/* "Where to go in <month>": the checked month files with enough countries (drafts in development) */}
            {MONTH_GUIDE_PAGES.map((month) => (
              <Route key={month.slug} path={month.path} element={<month.Page />} />
            ))}

            <Route
              path={ADMIN_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminDashboardPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_CONTACT_FORM_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <ContactFormAdminPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_USERS_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminUsersPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_PROMO_CODES_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminPromoCodesPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_OFFERS_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminOffersPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_OFFER_RESULTS_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminOfferResultsPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_FEEDBACK_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminFeedbackPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_GIFTS_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminGiftsPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_CREATORS_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminCreatorsPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_SHOP_PAGE_URL}
              element={
                <AuthenticateAdmin>
                  <AdminShopPage />
                </AuthenticateAdmin>
              }
            />
            <Route
              path={ADMIN_EVENTS_PAGE_URL}
              element={
                <AuthenticateDeveloper>
                  <AdminEventsPage />
                </AuthenticateDeveloper>
              }
            />

            {/* The travel app */}
            <Route path={MAP_PAGE_URL} element={<MapRoute />} />
            <Route path={MAP_BY_ID_PAGE_URL} element={<MapRoute />} />
            <Route
              path={TRIP_PAGE_URL}
              element={
                <AuthenticateUser>
                  <TripPage />
                </AuthenticateUser>
              }
            />
            <Route
              path={WELCOME_PAGE_URL}
              element={
                <AuthenticateUser>
                  <WelcomePage />
                </AuthenticateUser>
              }
            />
            <Route
              path={WELCOME_PLAN_PAGE_URL}
              element={
                <AuthenticateUser>
                  <WelcomePlanPage />
                </AuthenticateUser>
              }
            />
            <Route
              path={MAP_PASSPORT_PAGE_URL}
              element={
                <AuthenticateUser>
                  <PassportPage />
                </AuthenticateUser>
              }
            />
            {/* Your own map's passport (the site bar's "Passport") */}
            <Route
              path={PASSPORT_PAGE_URL}
              element={
                <AuthenticateUser>
                  <PassportPage />
                </AuthenticateUser>
              }
            />
            {/* A map's bucket list, written and changed off the map (10 Dec 2026), and your own map's */}
            <Route
              path={MAP_BUCKET_LIST_PAGE_URL}
              element={
                <AuthenticateUser>
                  <BucketListPage />
                </AuthenticateUser>
              }
            />
            <Route
              path={BUCKET_LIST_PAGE_URL}
              element={
                <AuthenticateUser>
                  <BucketListPage />
                </AuthenticateUser>
              }
            />
            {/* The scrapbook of the landmarks seen on a map, a page each (15 Dec 2026), and your own map's */}
            <Route
              path={MAP_SCRAPBOOK_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ScrapbookPage />
                </AuthenticateUser>
              }
            />
            <Route
              path={SCRAPBOOK_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ScrapbookPage />
                </AuthenticateUser>
              }
            />
            {/* Every trip on a map (21 Dec 2026), from a trip's "All trips" and the map's trips panel,
                and your own map's (the footer's "Trips") */}
            <Route
              path={MAP_TRIPS_PAGE_URL}
              element={
                <AuthenticateUser>
                  <MapTripsPage />
                </AuthenticateUser>
              }
            />
            <Route
              path={TRIPS_PAGE_URL}
              element={
                <AuthenticateUser>
                  <MapTripsPage />
                </AuthenticateUser>
              }
            />
            <Route path={SHARED_PAGE_URL} element={<SharedPage />} />
            <Route path={EMBED_PAGE_URL} element={<EmbedPage />} />
            <Route path={GUESS_PAGE_URL} element={<GuessPage />} />
            <Route path={SHOW_PAGE_URL} element={<ShowPage />} />
            <Route path={POSTCARD_PAGE_URL} element={<PostcardPage />} />
            <Route path={SHARED_PASSPORT_PAGE_URL} element={<PassportPage />} />
            <Route path={INVITE_PAGE_URL} element={<InviteAcceptPage />} />
            <Route path={SENT_TRIP_PAGE_URL} element={<SentTripPage />} />

            {/* Friends challenges: yours (signed in), and a challenge's join link (anyone) */}
            <Route
              path={CHALLENGES_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ChallengesPage />
                </AuthenticateUser>
              }
            />
            <Route path={CHALLENGE_JOIN_PAGE_URL} element={<ChallengeJoinPage />} />
            <Route
              path={CHALLENGE_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ChallengePage />
                </AuthenticateUser>
              }
            />

            {/* Vs mode: your comparisons and one compared (signed in), and a join link (anyone) */}
            <Route
              path={VS_PAGE_URL}
              element={
                <AuthenticateUser>
                  <VsPage />
                </AuthenticateUser>
              }
            />
            <Route path={VS_JOIN_PAGE_URL} element={<VsJoinPage />} />
            <Route
              path={VS_GROUP_PAGE_URL}
              element={
                <AuthenticateUser>
                  <VsGroupPage />
                </AuthenticateUser>
              }
            />
            {/* Browser-only pages that moved (Vs mode's /vs): every page under the old address
                on to the same page under the new one (the hosts send a 301 first) */}
            {MOVED_APP_PAGES.map(({ from }) => (
              <Route key={from} path={`${from}/*`} element={<MovedPage />} />
            ))}

            {/* Gifts of a year of a plan: buying and yours (signed in), and a gift's page (anyone) */}
            <Route
              path={GIFTS_PAGE_URL}
              element={
                <AuthenticateUser>
                  <GiftsPage />
                </AuthenticateUser>
              }
            />
            <Route path={GIFT_PAGE_URL} element={<GiftPage />} />

            {/* The print shop: the products and each one's maker (anyone; ordering signed in), your orders (signed in) */}
            <Route path={SHOP_PAGE_URL} element={<ShopPage />} />
            <Route
              path={SHOP_ORDERS_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ShopOrdersPage />
                </AuthenticateUser>
              }
            />
            <Route
              path={SHOP_ORDER_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ShopOrderPage />
                </AuthenticateUser>
              }
            />
            <Route path={SHOP_PRODUCT_PAGE_URL} element={<ShopProductPage />} />

            {/* Comparing two maps the person can open (signed in) */}
            <Route
              path={COMPARE_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ComparePage />
                </AuthenticateUser>
              }
            />

            {/* An email's unsubscribe link (anyone) */}
            <Route path={UNSUBSCRIBE_PAGE_URL} element={<UnsubscribePage />} />

            {/* Who took the site's photos, and their licences (anyone) */}
            <Route path={CREDITS_PAGE_URL} element={<CreditsPage />} />
            <Route path={CREDITS_SECTION_PAGE_URL} element={<CreditsSectionPage />} />
            <Route path={CREDITS_PLACE_PAGE_URL} element={<CreditsPlacePage />} />

            {/* Bringing your travels from Polarsteps (signed in) */}
            <Route
              path={IMPORT_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ImportPage />
                </AuthenticateUser>
              }
            />

            {/* The photo scan from a folder (signed in) */}
            <Route
              path={SCAN_PAGE_URL}
              element={
                <AuthenticateUser>
                  <ScanPage />
                </AuthenticateUser>
              }
            />

            {/* Users */}
            <Route
              path={ACCOUNT_PAGE_URL}
              element={
                <AuthenticateUser>
                  <AccountPage />
                </AuthenticateUser>
              }
            />
            <Route
              path={LOGIN_PAGE_URL}
              element={
                <RedirectIfSignedIn>
                  <LoginPage />
                </RedirectIfSignedIn>
              }
            />
            <Route
              path={SIGN_UP_PAGE_URL}
              element={
                <RedirectIfSignedIn>
                  <RegisterPage />
                </RedirectIfSignedIn>
              }
            />
            <Route path={VERIFY_EMAIL_PAGE_URL} element={<VerifyEmailPage />} />
            <Route
              path={FORGOT_PASS_PAGE_URL}
              element={<ForgettenPasswordPage />}
            />
            <Route
              path={RESET_PASS_PAGE_URL}
              element={<ResetLostPasswordPage />}
            />

            {/* Terms and conditions */}
            <Route
              path={LEGAL_AGREEMENTS_PAGE_URL}
              element={<TermAndPoliciesPage />}
            />

            {/* Maintainance */}
            <Route path={MAINTENANCE_PAGE_URL} element={<MaintenancePage />} />

            {/* Dev server only */}
            {SelectLabPage ? <Route path={DEV_SELECT_LAB_PAGE_URL} element={<SelectLabPage />} /> : null}
            {DesignLabPage ? <Route path={DEV_DESIGN_LAB_PAGE_URL} element={<DesignLabPage />} /> : null}
            {HeroLabPage ? <Route path={DEV_HERO_LAB_PAGE_URL} element={<HeroLabPage />} /> : null}
            {CelebrationLabPage ? <Route path={DEV_CELEBRATION_LAB_PAGE_URL} element={<CelebrationLabPage />} /> : null}
            {/* Its old name's address (the button lab until 16 Dec 2026) */}
            {DesignLabPage ? <Route path={DEV_OLD_BUTTON_LAB_PAGE_URL} element={<Navigate to={DEV_DESIGN_LAB_PAGE_URL} replace />} /> : null}
            {ShareCardLabPage ? <Route path={DEV_SHARE_CARD_LAB_PAGE_URL} element={<ShareCardLabPage />} /> : null}
            {PictureLabPage ? <Route path={DEV_PICTURE_LAB_PAGE_URL} element={<PictureLabPage />} /> : null}
            {StampLabPage ? <Route path={DEV_STAMP_LAB_PAGE_URL} element={<StampLabPage />} /> : null}
            {ScrapbookLabPage ? <Route path={DEV_SCRAPBOOK_LAB_PAGE_URL} element={<ScrapbookLabPage />} /> : null}
            {PostageStampLabPage ? <Route path={DEV_POSTAGE_STAMP_LAB_PAGE_URL} element={<PostageStampLabPage />} /> : null}
            {HouseCardLabPage ? <Route path={DEV_HOUSE_CARD_LAB_PAGE_URL} element={<HouseCardLabPage />} /> : null}
            {ButtonColourLabPage ? <Route path={DEV_BUTTON_COLOUR_LAB_PAGE_URL} element={<ButtonColourLabPage />} /> : null}
            {MapErrorDraftPage ? (
              <>
                <Route path={DEV_MAP_ERROR_SESSION_PAGE_URL} element={<MapErrorDraftPage reason='session' />} />
                <Route path={DEV_MAP_ERROR_NOT_FOUND_PAGE_URL} element={<MapErrorDraftPage reason='notFound' />} />
                <Route path={DEV_MAP_ERROR_OFFLINE_PAGE_URL} element={<MapErrorDraftPage reason='offline' />} />
              </>
            ) : null}

            {/* Error */}
            <Route path='*' element={<Error404 />} />
          </Routes>
        </Suspense>
      </UpgradeDialogHost>
    </>
  );
}

export default App;
