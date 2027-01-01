import React from 'react';
import { describe, expect, it, vi } from 'vitest';
import { act, render, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import App from '@/App';
import { AuthContext } from '@/auth/AuthContext';
import { sendPageView, stopGA, trackAddress } from '@/utils/analytics/initGA';
import { authValue, signedIn } from './pages/renderPage';
import useSignedInPreloads from '@/hooks/useSignedInPreloads';

// A page's code still downloading: its stub waits on this promise while it's set
const downloading = vi.hoisted(() => ({ page: null, promise: null }));

// Every page is a stub naming itself and the state.from it was sent with, so the test checks
// App's route table and guards, not the pages
vi.mock('@/utils/navigation/lazyPages', async () => {
  const { createElement, use } = await import('react');
  const { useLocation } = await import('react-router-dom');
  const stub = (name) =>
    function StubPage() {
      const location = useLocation();
      if (downloading.page === name) use(downloading.promise);
      return createElement('div', { 'data-page': name, 'data-from': location.state?.from ?? '' });
    };
  const names = [
    'AboutPage',
    'FaqPage',
    'AdminDashboardPage',
    'ContactFormAdminPage',
    'AdminUsersPage',
    'AdminEventsPage',
    'AdminPromoCodesPage',
    'AdminOffersPage',
    'AdminOfferResultsPage',
    'AdminFeedbackPage',
    'AdminGiftsPage',
    'AdminCreatorsPage',
    'AdminShopPage',
    'ContactPage',
    'PricingPage',
    'DailyLandmarkPage',
    'TermAndPoliciesPage',
    'AccountPage',
    'LoginPage',
    'RegisterPage',
    'VerifyEmailPage',
    'ForgettenPasswordPage',
    'ResetLostPasswordPage',
    'MaintenancePage',
    'Error404',
    'SelectLabPage',
    'DesignLabPage',
    'ButtonColourLabPage',
    'ShareCardLabPage',
    'PictureLabPage',
    'StampLabPage',
    'ScrapbookLabPage',
    'PostageStampLabPage',
    'HeroLabPage',
    'CelebrationLabPage',
    'MapErrorDraftPage',
    'HouseCardLabPage',
    'MapPage',
    'TripPage',
    'MapTripsPage',
    'WelcomePage',
    'WelcomePlanPage',
    'SharedPage',
    'EmbedPage',
    'GuessPage',
    'ShowPage',
    'PostcardPage',
    'InviteAcceptPage',
    'SentTripPage',
    'ChallengesPage',
    'ChallengePage',
    'ChallengeJoinPage',
    'VsPage',
    'VsGroupPage',
    'VsJoinPage',
    'GiftsPage',
    'ComparePage',
    'GiftPage',
    'ImportPage',
    'ScanPage',
    'BucketListPage',
    'ScrapbookPage',
    'UnsubscribePage',
    'CreditsPage',
    'CreditsSectionPage',
    'CreditsPlacePage',
    'PassportPage',
    'CountriesIndexPage',
    'ShopPage',
    'ShopProductPage',
    'ShopOrdersPage',
    'ShopOrderPage',
  ];
  return {
    ...Object.fromEntries(names.map((name) => [name, stub(name)])),
    CONTINENT_GUIDE_PAGES: [{ continent: 'europe', path: '/travel/europe', Page: stub('ContinentPage:europe') }],
    COUNTRY_GUIDE_PAGES: [{ slug: 'france', path: '/travel/europe/france', Page: stub('CountryPage:france') }],
    MONTH_GUIDE_PAGES: [{ slug: 'january', path: '/where-to-go/january', Page: stub('MonthPage:january') }],
  };
});
vi.mock('@/pages/home/HomePage', () => ({ default: () => <div data-page='HomePage' data-from='' /> }));
// What staff without two-step sign-in are shown instead of an admin page (its own test draws it)
vi.mock('@/components/admin/StaffTwoStepNeeded', () => ({ default: () => <div data-staff-two-step-needed /> }));
vi.mock('@/components/utils/LoadingScreen', () => ({ default: () => <div data-loading-screen /> }));
// The map's own loading screen (its stamps), in App's own code, never a chunk to wait for
vi.mock('@/components/map/MapLoadingScreen', () => ({ default: () => <div data-map-loading-screen /> }));
vi.mock('@/components/utils/OfflineNotice', () => ({ default: () => null }));
vi.mock('@/utils/functions/scrollToTop', () => ({ default: () => {} }));
vi.mock('@/hooks/FocusMainOnRouteChange', () => ({ default: () => {} }));
vi.mock('@/hooks/useRememberPromoCode', () => ({ default: () => {} }));
vi.mock('@/hooks/useRememberVisitSource', () => ({ default: () => {} }));
vi.mock('@/hooks/useSignedInPreloads', () => ({ default: vi.fn() }));
vi.mock('@/utils/analytics/initGA', () => ({ initGA: vi.fn(), sendPageView: vi.fn(), stopGA: vi.fn(), trackAddress: vi.fn() }));
// A "no" from an earlier visit: no cookie pop-up is ever opened
vi.mock('@/utils/analytics/consent', () => ({ readConsent: () => 'denied', onCookieSettings: () => () => {}, openCookieSettings: () => {} }));

const visit = (at, auth = authValue()) =>
  render(
    <AuthContext.Provider value={auth}>
      <MemoryRouter initialEntries={[at]}>
        <App />
      </MemoryRouter>
    </AuthContext.Provider>,
  );

// Staff signed in with two-step sign-in, as the admin pages need (31 Dec 2026, SEC-3)
const staff = (role) => signedIn({ role, twoFactorEnabled: true, twoFactorVerified: true });

const shown = () => {
  const page = document.querySelector('[data-page]');
  return page ? { page: page.getAttribute('data-page'), from: page.getAttribute('data-from') } : null;
};

const PUBLIC = [
  ['/', 'HomePage'],
  ['/about', 'AboutPage'],
  ['/faq', 'FaqPage'],
  ['/pricing', 'PricingPage'],
  ['/daily-landmark-game', 'DailyLandmarkPage'],
  // Its old address (until 19 Dec 2026), sent on
  ['/daily', 'DailyLandmarkPage'],
  ['/contact', 'ContactPage'],
  ['/travel', 'CountriesIndexPage'],
  ['/travel/europe', 'ContinentPage:europe'],
  ['/travel/europe/france', 'CountryPage:france'],
  // The old addresses (until 26 Dec 2026), sent on
  ['/countries', 'CountriesIndexPage'],
  ['/countries/france', 'CountryPage:france'],
  ['/where-to-go/january', 'MonthPage:january'],
  ['/user-agreements', 'TermAndPoliciesPage'],
  ['/down-for-maintenance', 'MaintenancePage'],
  ['/login', 'LoginPage'],
  ['/sign-up', 'RegisterPage'],
  ['/verify-email-address/user-1/abc', 'VerifyEmailPage'],
  ['/forgot-password', 'ForgettenPasswordPage'],
  ['/reset-password/user-1/tok', 'ResetLostPasswordPage'],
  ['/shared/ABCD-EFGH-JKMN', 'SharedPage'],
  ['/embed/ABCD-EFGH-JKMN', 'EmbedPage'],
  ['/guess/ABCD-EFGH-JKMN', 'GuessPage'],
  ['/show/ABCD-EFGH-JKMN', 'ShowPage'],
  ['/postcard/ABCD-EFGH-JKMN', 'PostcardPage'],
  ['/shared/ABCD-EFGH-JKMN/passport', 'PassportPage'],
  ['/invite/tok-1', 'InviteAcceptPage'],
  ['/sent-trip/tok-1', 'SentTripPage'],
  ['/challenges/join/CHA2-YR5R-DTRP', 'ChallengeJoinPage'],
  ['/travel-showdown/join/VS22-FRND-8MAX', 'VsJoinPage'],
  // Its old address (until 19 Dec 2026), sent on
  ['/vs/join/VS22-FRND-8MAX', 'VsJoinPage'],
  ['/gift/AAAA-BBBB-CCCC', 'GiftPage'],
  ['/unsubscribe?u=1&t=2', 'UnsubscribePage'],
  ['/credits', 'CreditsPage'],
  ['/credits/landmarks', 'CreditsSectionPage'],
  ['/credits/landmarks/japan', 'CreditsPlacePage'],
  ['/shop', 'ShopPage'],
  ['/shop/canvas', 'ShopProductPage'],
  ['/dev/select-lab', 'SelectLabPage'],
  ['/dev/design-lab', 'DesignLabPage'],
  ['/dev/button-lab', 'DesignLabPage'],
  ['/dev/stamps', 'StampLabPage'],
  ['/dev/map-error/session', 'MapErrorDraftPage'],
  ['/dev/map-error/not-found', 'MapErrorDraftPage'],
  ['/dev/map-error/offline', 'MapErrorDraftPage'],
  ['/no-such-page', 'Error404'],
  ['/countries/atlantis', 'Error404'],
];

const SIGNED_IN = [
  ['/map', 'MapPage'],
  ['/maps/map-1', 'MapPage'],
  ['/maps/map-1/passport', 'PassportPage'],
  ['/passport', 'PassportPage'],
  ['/trips/trip-1', 'TripPage'],
  // Every trip on a map, and your own map's (21 Dec 2026)
  ['/maps/map-1/trips', 'MapTripsPage'],
  ['/trips', 'MapTripsPage'],
  ['/welcome', 'WelcomePage'],
  ['/welcome/plan', 'WelcomePlanPage'],
  ['/challenges', 'ChallengesPage'],
  ['/challenges/ch-1', 'ChallengePage'],
  ['/travel-showdown', 'VsPage'],
  ['/travel-showdown/vs-1', 'VsGroupPage'],
  ['/gifts', 'GiftsPage'],
  ['/compare?a=map-1&b=map-2', 'ComparePage'],
  ['/import?map=map-1', 'ImportPage'],
  ['/scan?map=map-1', 'ScanPage'],
  ['/maps/map-1/bucket-list', 'BucketListPage'],
  ['/bucket-list', 'BucketListPage'],
  ['/maps/map-1/scrapbook', 'ScrapbookPage'],
  ['/scrapbook', 'ScrapbookPage'],
  ['/shop/orders', 'ShopOrdersPage'],
  ['/shop/orders/order-1', 'ShopOrderPage'],
  ['/account', 'AccountPage'],
];

const ADMIN = [
  ['/admin', 'AdminDashboardPage'],
  ['/admin/contact-forms', 'ContactFormAdminPage'],
  ['/admin/users', 'AdminUsersPage'],
  ['/admin/promo-codes', 'AdminPromoCodesPage'],
  ['/admin/offers', 'AdminOffersPage'],
  ['/admin/offer-results', 'AdminOfferResultsPage'],
  ['/admin/feedback', 'AdminFeedbackPage'],
  ['/admin/gifts', 'AdminGiftsPage'],
  ['/admin/creators', 'AdminCreatorsPage'],
  ['/admin/shop', 'AdminShopPage'],
];

describe('App: the route table', () => {
  it.each(PUBLIC)('%s opens %s for anyone', (at, page) => {
    visit(at);
    expect(shown()).toEqual({ page, from: '' });
  });

  it.each(SIGNED_IN)('%s opens %s when signed in', (at, page) => {
    visit(at, signedIn());
    expect(shown().page).toBe(page);
  });

  it.each(SIGNED_IN)('%s sends a signed-out visitor to sign in with state.from', (at) => {
    visit(at);
    expect(shown()).toEqual({ page: 'LoginPage', from: at });
  });

  // 19 Dec 2026, the user's wish: Vs mode moved from /vs, whose pages go on to the new ones
  it.each([
    ['/vs', 'VsPage', '/travel-showdown'],
    ['/vs/vs-1', 'VsGroupPage', '/travel-showdown/vs-1'],
    ['/VS/vs-1', 'VsGroupPage', '/travel-showdown/vs-1'],
  ])('%s, Vs mode’s old address, opens %s at its new one', (at, page, now) => {
    const first = visit(at, signedIn());
    expect(shown().page).toBe(page);
    first.unmount();
    visit(at);
    expect(shown()).toEqual({ page: 'LoginPage', from: now });
  });

  // 16 Dec 2026, the user's report: signed in, both still showed their forms
  it.each(['/login', '/sign-up', '/sign-up?code=SAMTRAVELS'])('%s sends someone signed in on to their map', (at) => {
    visit(at, signedIn());
    expect(shown().page).toBe('MapPage');
  });

  it.each(ADMIN)('%s opens %s for an admin and a developer', (at, page) => {
    const admin = visit(at, staff('ADMIN'));
    expect(shown().page).toBe(page);
    admin.unmount();
    visit(at, staff('DEVELOPER'));
    expect(shown().page).toBe(page);
  });

  // 31 Dec 2026 (SEC-3): staff without two-step sign-in, or whose code didn't open this session,
  // are asked for it instead
  it.each(ADMIN)('%s is kept from staff not signed in with two-step sign-in', (at) => {
    const asked = () => document.querySelector('[data-staff-two-step-needed]') !== null;
    const none = visit(at, signedIn({ role: 'ADMIN' }));
    expect(shown()).toBeNull();
    expect(asked()).toBe(true);
    none.unmount();
    visit(at, signedIn({ role: 'DEVELOPER', twoFactorEnabled: true, twoFactorVerified: false }));
    expect(shown()).toBeNull();
    expect(asked()).toBe(true);
  });

  it.each(ADMIN)('%s sends an ordinary user home and a signed-out one to sign in', (at) => {
    const first = visit(at, signedIn({ role: 'USER' }));
    expect(shown()).toEqual({ page: 'HomePage', from: '' });
    first.unmount();
    visit(at);
    expect(shown()).toEqual({ page: 'LoginPage', from: at });
  });

  // 19 Dec 2026, the user's wish: the monthly photo themes deleted, their admin page with them
  it('has no photo themes page, for an admin either', () => {
    visit('/admin/themes', signedIn({ role: 'ADMIN' }));
    expect(shown().page).toBe('Error404');
  });

  // 14 Dec 2026, the user's wish: your challenges and bucket list fetched once signed in
  it('loads your challenges and bucket list in the background, never in a map framed elsewhere', () => {
    const page = visit('/about', signedIn());
    expect(useSignedInPreloads).toHaveBeenLastCalledWith(true);
    page.unmount();
    visit('/embed/ABCD-EFGH-JKMN', signedIn());
    expect(useSignedInPreloads).toHaveBeenLastCalledWith(false);
  });

  it('opens the events page for developers only', () => {
    const developer = visit('/admin/events', staff('DEVELOPER'));
    expect(shown().page).toBe('AdminEventsPage');
    developer.unmount();
    const admin = visit('/admin/events', staff('ADMIN'));
    expect(shown().page).toBe('HomePage');
    admin.unmount();
    visit('/admin/events');
    expect(shown()).toEqual({ page: 'LoginPage', from: '/admin/events' });
  });

  // 21 Dec 2026, the user's wish: no loading page; the page's frame (LoadingScreen) instead
  it('shows the page’s frame, no page, while the session is being read', () => {
    visit('/account', authValue({ loading: true }));
    expect(shown()).toBeNull();
    expect(document.querySelector('[data-loading-screen]')).toBeTruthy();
  });

  // 13 Dec 2026, the user's wish: straight into the map's own loading screen, never a spinner page
  it.each(['/map', '/maps/map-1'])('%s shows the map’s own loading screen, no spinner, while the session is being read', (at) => {
    visit(at, authValue({ loading: true }));
    expect(shown()).toBeNull();
    expect(document.querySelector('[data-map-loading-screen]')).toBeTruthy();
    expect(document.querySelector('[role="status"]')).toBeNull();
  });

  // A page whose code is still downloading suspends, so its render is awaited (React warned of
  // an act that wasn't; 31 Dec 2026, the audit's TST-4)
  const visitWhileDownloading = (at, auth) =>
    act(async () => {
      visit(at, auth);
    });

  it.each(['/map', '/maps/map-1'])('%s shows the map’s own loading screen, not the app’s, while the map page’s code downloads', async (at) => {
    downloading.page = 'MapPage';
    downloading.promise = new Promise(() => {});
    try {
      await visitWhileDownloading(at, signedIn());
      expect(shown()).toBeNull();
      expect(document.querySelector('[data-map-loading-screen]')).toBeTruthy();
      expect(document.querySelector('[data-loading-screen]')).toBeNull();
    } finally {
      downloading.page = null;
    }
  });

  it('keeps the app’s loading screen for any other page whose code is downloading', async () => {
    downloading.page = 'AccountPage';
    downloading.promise = new Promise(() => {});
    try {
      await visitWhileDownloading('/account', signedIn());
      expect(document.querySelector('[data-loading-screen]')).toBeTruthy();
      expect(document.querySelector('[data-map-loading-screen]')).toBeNull();
    } finally {
      downloading.page = null;
    }
  });
});

describe('App: analytics', () => {
  it('stops GA after a "no", and tracks each address with a page view', async () => {
    visit('/about');
    await waitFor(() => expect(stopGA).toHaveBeenCalled());
    expect(trackAddress).toHaveBeenCalled();
    expect(sendPageView).toHaveBeenCalled();
  });
});
