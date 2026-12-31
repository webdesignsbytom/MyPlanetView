import { createElement, Suspense } from 'react';
import { act, render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

// Stand-ins for the pages' code: the real pages would pull in the whole app
vi.mock('@/pages/about/AboutPage', () => ({ default: () => createElement('p', null, 'About page') }));
vi.mock('@/pages/faq/FaqPage', () => ({ default: () => createElement('p', null, 'FAQ page') }));
vi.mock('@/pages/contact/ContactPage', () => {
  throw new Error('The chunk could not be downloaded');
});
vi.mock('@/pages/countries/CountryPage', () => ({ default: ({ page }) => createElement('p', null, `Guide to ${page.code}`) }));
vi.mock('@/pages/countries/CountriesIndexPage', () => ({ default: ({ pages }) => createElement('p', null, `${pages.length} guides`) }));
vi.mock('@/pages/countries/ContinentPage', () => ({ default: ({ pages }) => createElement('p', null, `${pages[0].continent}: ${pages.length} guides`) }));
vi.mock('@/pages/months/MonthPage', () => ({ default: ({ page }) => createElement('p', null, `Month ${page.slug}`) }));
vi.mock('@/pages/map/MapPage', () => ({ default: () => createElement('p', null, 'Map page') }));
vi.mock('@/pages/trips/TripPage', () => ({ default: () => createElement('p', null, 'Trip page') }));
vi.mock('@/pages/trips/MapTripsPage', () => ({ default: () => createElement('p', null, 'Map trips page') }));
vi.mock('@/pages/challenges/ChallengePage', () => ({ default: () => createElement('p', null, 'Challenge page') }));
vi.mock('@/pages/challenges/ChallengeJoinPage', () => ({ default: () => createElement('p', null, 'Join page') }));
vi.mock('@/pages/shop/ShopOrdersPage', () => ({ default: () => createElement('p', null, 'Orders page') }));
vi.mock('@/pages/shop/ShopProductPage', () => ({ default: () => createElement('p', null, 'Product page') }));

import {
  AboutPage,
  FaqPage,
  MapPage,
  TripPage,
  MapTripsPage,
  ChallengePage,
  ChallengeJoinPage,
  ShopOrdersPage,
  ShopProductPage,
  isMapPagePath,
  CONTINENT_GUIDE_PAGES,
  COUNTRY_GUIDE_PAGES,
  CountriesIndexPage,
  MONTH_GUIDE_PAGES,
  SelectLabPage,
  MapErrorDraftPage,
  preloadPage,
} from '@/utils/navigation/lazyPages';
import { COUNTRY_PAGES } from '@/utils/countries/countryPages';
import { continentsWithPages, guidePathOf } from '@/utils/countries/countryRoutes';
import { MONTH_PAGES } from '@/utils/months/monthPages';

const inSuspense = (Page) => createElement(Suspense, { fallback: createElement('p', null, 'Loading…') }, createElement(Page));

describe('lazyPages', () => {
  it('gives every lazy page a preload', () => {
    expect(typeof AboutPage.preload).toBe('function');
    for (const { Page } of [...COUNTRY_GUIDE_PAGES, ...MONTH_GUIDE_PAGES]) expect(typeof Page.preload).toBe('function');
  });

  it('draws a page straight away, with no loading screen, once its code is preloaded', async () => {
    await preloadPage('/about');
    await act(async () => {
      render(inSuspense(AboutPage));
    });
    expect(screen.getByText('About page')).toBeTruthy();
    expect(screen.queryByText('Loading…')).toBeNull();
  });

  // Audit 2 (22 Dec 2026), P2: the FAQ is no longer in every page's first download
  it('loads the FAQ page’s code only when its address is opened', async () => {
    expect(typeof FaqPage.preload).toBe('function');
    await preloadPage('/faq');
    await act(async () => {
      render(inSuspense(FaqPage));
    });
    expect(screen.getByText('FAQ page')).toBeTruthy();
    expect(screen.queryByText('Loading…')).toBeNull();
  });

  it('loads the map page’s code for a map opened by its id, which has no static path', async () => {
    await expect(preloadPage('/maps/map-1')).resolves.toBeUndefined();
    await act(async () => {
      render(inSuspense(MapPage));
    });
    expect(screen.getByText('Map page')).toBeTruthy();
    expect(screen.queryByText('Loading…')).toBeNull();
  });

  // 13 Dec 2026: on a map's own address the first render draws the map's loading screen at once
  // (main.jsx), never waiting for the map page's code
  it('knows a map’s own address from its passport’s, its bucket list’s and other pages', () => {
    for (const path of ['/map', '/map/', '/Map', '/maps/map-1', '/maps/map-1/']) expect(isMapPagePath(path)).toBe(true);
    for (const path of ['/', '/maps', '/maps/map-1/passport', '/maps/map-1/bucket-list', '/maps/map-1/scrapbook', '/maps/map-1/trips', '/mapping', '/shared/ABCD', '/passport']) {
      expect(isMapPagePath(path)).toBe(false);
    }
  });

  it('never fails a preload, even when the code can’t be downloaded', async () => {
    await expect(preloadPage('/contact')).resolves.toBeUndefined();
  });

  // 21 Dec 2026, the user's report: a trip's address opened afresh showed "The content is loading,
  // please wait..." while its code downloaded, as the first render (main.jsx) waited only for
  // pages with a fixed address
  it('loads the page’s code for any address with an id or a code in it, as the router matches it', async () => {
    const drawn = async (Page, words) => {
      await act(async () => {
        render(inSuspense(Page));
      });
      expect(screen.getByText(words)).toBeTruthy();
      expect(screen.queryByText('Loading…')).toBeNull();
    };
    await expect(preloadPage('/trips/4cab3f37-9b30-4fae-89a4-0a2531db942b')).resolves.toBeUndefined();
    await drawn(TripPage, 'Trip page');
    // A map's trips page (21 Dec 2026), never the map page
    const mapPage = vi.spyOn(MapPage, 'preload');
    await preloadPage('/maps/map-1/trips');
    expect(mapPage).not.toHaveBeenCalled();
    await drawn(MapTripsPage, 'Map trips page');
    // Your own map's (the footer's "Trips"), never a trip called "trips"
    const tripPage = vi.spyOn(TripPage, 'preload');
    const tripsPage = vi.spyOn(MapTripsPage, 'preload');
    await preloadPage('/trips');
    expect(tripsPage).toHaveBeenCalledTimes(1);
    expect(tripPage).not.toHaveBeenCalled();
    // The router ignores case, so does this
    await preloadPage('/Challenges/C-1');
    await drawn(ChallengePage, 'Challenge page');
    await preloadPage('/challenges/join/CHA2-YR5R-DTRP');
    await drawn(ChallengeJoinPage, 'Join page');
    // A fixed address first: /shop/orders is the orders page, never a product called "orders"
    const orders = vi.spyOn(ShopOrdersPage, 'preload');
    const product = vi.spyOn(ShopProductPage, 'preload');
    await preloadPage('/shop/orders');
    expect(orders).toHaveBeenCalledTimes(1);
    expect(product).not.toHaveBeenCalled();
    await preloadPage('/shop/poster');
    expect(product).toHaveBeenCalledTimes(1);
  });

  it('does nothing for a path with no lazy page', async () => {
    await expect(preloadPage('/no-such-page/at-all')).resolves.toBeUndefined();
    await expect(preloadPage('/')).resolves.toBeUndefined();
  });

  it('routes one guide page per country page, with its content handed in', { timeout: 20000 }, async () => {
    expect(COUNTRY_GUIDE_PAGES.map(({ slug, path }) => [slug, path])).toEqual(COUNTRY_PAGES.map((page) => [page.slug, guidePathOf(page)]));
    expect(COUNTRY_GUIDE_PAGES.find(({ slug }) => slug === 'france').path).toBe('/travel/europe/france');
    const first = COUNTRY_GUIDE_PAGES[0];
    await act(async () => {
      render(inSuspense(first.Page));
    });
    const code = COUNTRY_PAGES.find((page) => page.slug === first.slug).code;
    await waitFor(() => expect(screen.getByText(`Guide to ${code}`)).toBeTruthy());
  });

  it('hands the index its rows', { timeout: 20000 }, async () => {
    expect(CountriesIndexPage).not.toBeNull();
    await act(async () => {
      render(inSuspense(CountriesIndexPage));
    });
    await waitFor(() => expect(screen.getByText(`${COUNTRY_PAGES.length} guides`)).toBeTruthy());
  });

  // 26 Dec 2026, the user's wish: a page per continent, handed only its own guides
  it('routes one page per continent with guides, with its rows handed in', { timeout: 20000 }, async () => {
    expect(CONTINENT_GUIDE_PAGES.map(({ continent, path }) => [continent, path])).toEqual(
      continentsWithPages(COUNTRY_PAGES).map((continent) => [continent, `/travel/${continent}`]),
    );
    const europe = CONTINENT_GUIDE_PAGES.find(({ continent }) => continent === 'europe');
    await act(async () => {
      render(inSuspense(europe.Page));
    });
    const count = COUNTRY_PAGES.filter((page) => page.continentSlug === 'europe').length;
    await waitFor(() => expect(screen.getByText(`Europe: ${count} guides`)).toBeTruthy());
  });

  it('routes one page per month page', { timeout: 20000 }, async () => {
    expect(MONTH_GUIDE_PAGES.map(({ path }) => path)).toEqual(MONTH_PAGES.map(({ slug }) => `/where-to-go/${slug}`));
    if (!MONTH_GUIDE_PAGES.length) return;
    await act(async () => {
      render(inSuspense(MONTH_GUIDE_PAGES[0].Page));
    });
    await waitFor(() => expect(screen.getByText(`Month ${MONTH_GUIDE_PAGES[0].slug}`)).toBeTruthy());
  });

  it('has the dropdown lab in development only', () => {
    expect(SelectLabPage === null).toBe(!import.meta.env.DEV);
  });

  it('has the map’s “can’t be opened” screen on its own in development only', () => {
    expect(MapErrorDraftPage === null).toBe(!import.meta.env.DEV);
  });
});

// A build's two stylesheets (31 Dec 2026, the audit's SPD-3; utils/navigation/fullSheet.js): an app
// page's code is ready only once the full one has loaded, while a public page draws with the public
// pages' one alone
describe('lazyPages and the stylesheets', () => {
  it('has an app page wait for the full stylesheet, and never a public page', async () => {
    const root = document.documentElement;
    const publicSheet = Object.assign(document.createElement('link'), { rel: 'stylesheet', href: '/assets/s-public.css' });
    publicSheet.dataset.siteSheet = 'public';
    document.head.append(publicSheet);
    root.dataset.fullSheet = '/assets/s-full.css';
    const fullSheet = () => document.querySelector('link[data-site-sheet="full"]');
    try {
      await preloadPage('/about');
      await preloadPage(COUNTRY_GUIDE_PAGES[0]?.path ?? '/faq');
      expect(fullSheet()).toBeNull();

      const mapCode = MapPage.preload();
      const link = await vi.waitFor(() => {
        if (!fullSheet()) throw new Error('no full sheet yet');
        return fullSheet();
      });
      expect(link.previousElementSibling).toBe(publicSheet);
      link.dispatchEvent(new Event('load'));
      await expect(mapCode).resolves.toBeTruthy();
    } finally {
      delete root.dataset.fullSheet;
      publicSheet.remove();
      fullSheet()?.remove();
    }
  });
});
