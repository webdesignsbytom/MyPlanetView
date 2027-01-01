import { describe, expect, it } from 'vitest';
import * as routes from '@/utils/constants/routes';

const {
  ANALYTICS_EXCLUDED_PREFIXES,
  ANALYTICS_REDACTED_ROUTES,
  CLIENT_ONLY_ROUTE_PREFIXES,
  PUBLIC_STATIC_ROUTES,
} = routes;

const startsUnder = (path, prefix) => path === prefix || path.startsWith(`${prefix}/`);

describe('PUBLIC_STATIC_ROUTES', () => {
  it('is the seven indexed pages', () => {
    expect(PUBLIC_STATIC_ROUTES).toEqual(['/', '/about', '/faq', '/pricing', '/daily-landmark-game', '/contact', '/user-agreements']);
  });

  it('has no page that is browser-only', () => {
    for (const route of PUBLIC_STATIC_ROUTES) {
      expect(CLIENT_ONLY_ROUTE_PREFIXES.some((prefix) => startsUnder(route, prefix)), route).toBe(false);
    }
  });
});

describe('MOVED_PAGES', () => {
  it('sends the daily landmark’s and the guides’ index’s old addresses on to their new ones', () => {
    expect(routes.MOVED_PAGES).toEqual([
      { from: '/daily', to: '/daily-landmark-game' },
      { from: '/countries', to: '/travel' },
    ]);
    expect(routes.DAILY_LANDMARK_PAGE_URL).toBe('/daily-landmark-game');
  });

  it('moves only to an indexed page, never from one', () => {
    for (const { from, to } of routes.MOVED_PAGES) {
      // The guides' index is built from their content, not a static route
      expect([...PUBLIC_STATIC_ROUTES, routes.TRAVEL_PAGE_URL], to).toContain(to);
      expect(PUBLIC_STATIC_ROUTES, from).not.toContain(from);
      expect(CLIENT_ONLY_ROUTE_PREFIXES.some((prefix) => startsUnder(from, prefix)), from).toBe(false);
    }
  });
});

// 19 Dec 2026, the user's wish: Vs mode at an address that says what it is
describe('MOVED_APP_PAGES', () => {
  it('sends Vs mode’s old address, and every page under it, on to its new one', () => {
    expect(routes.MOVED_APP_PAGES).toEqual([{ from: '/vs', to: '/travel-showdown' }]);
    expect(routes.movedAppPath('/vs')).toBe('/travel-showdown');
    expect(routes.movedAppPath('/vs/')).toBe('/travel-showdown/');
    expect(routes.movedAppPath('/vs/vs-1')).toBe('/travel-showdown/vs-1');
    expect(routes.movedAppPath('/VS/join/VS22-FRND-8MAX')).toBe('/travel-showdown/join/VS22-FRND-8MAX');
  });

  it('leaves every other address as it is', () => {
    for (const path of ['/vsx', '/versus', '/travel-showdown/vs-1', '/maps/vs', '/', '']) expect(routes.movedAppPath(path)).toBe(path);
  });

  it('moves from no page of ours to a browser-only one', () => {
    for (const { from, to } of routes.MOVED_APP_PAGES) {
      expect(CLIENT_ONLY_ROUTE_PREFIXES, to).toContain(to);
      expect(CLIENT_ONLY_ROUTE_PREFIXES.some((prefix) => startsUnder(from, prefix) || startsUnder(prefix, from)), from).toBe(false);
      expect(PUBLIC_STATIC_ROUTES.some((route) => startsUnder(route, from)), from).toBe(false);
    }
  });
});

describe('CLIENT_ONLY_ROUTE_PREFIXES', () => {
  it('covers every signed-in, admin, share, invite and email-link page', () => {
    expect([...CLIENT_ONLY_ROUTE_PREFIXES].sort()).toEqual(
      [
        '/admin', '/account', '/login', '/sign-up', '/forgot-password', '/verify-email-address', '/reset-password',
        '/down-for-maintenance', '/map', '/maps', '/passport', '/trips', '/welcome', '/shared', '/invite', '/sent-trip', '/challenges', '/gifts',
        '/gift', '/import', '/scan', '/unsubscribe', '/compare', '/embed', '/guess', '/show', '/postcard', '/travel-showdown',
        '/bucket-list', '/scrapbook', '/shop', '/credits',
      ].sort(),
    );
  });

  it('holds prefixes only, never a parameter', () => {
    for (const prefix of CLIENT_ONLY_ROUTE_PREFIXES) expect(prefix).toMatch(/^\/[a-z-]+$/);
  });

  it('covers every route with a parameter in it', () => {
    const withParams = Object.values(routes).filter((value) => typeof value === 'string' && value.includes('/:'));
    expect(withParams.length).toBeGreaterThan(5);
    for (const route of withParams) {
      expect(CLIENT_ONLY_ROUTE_PREFIXES.some((prefix) => startsUnder(route, prefix)), route).toBe(true);
    }
  });
});

describe('the analytics lists', () => {
  it('pauses analytics on the pages whose address holds a secret', () => {
    expect([...ANALYTICS_EXCLUDED_PREFIXES].sort()).toEqual(
      ['/shared', '/embed', '/guess', '/show', '/postcard', '/challenges/join', '/travel-showdown/join', '/gift', '/unsubscribe', '/invite', '/sent-trip', '/reset-password', '/verify-email-address'].sort(),
    );
  });

  it('only pauses browser-only pages (a secret page is never pre-rendered)', () => {
    for (const prefix of ANALYTICS_EXCLUDED_PREFIXES) {
      expect(CLIENT_ONLY_ROUTE_PREFIXES.some((clientOnly) => startsUnder(prefix, clientOnly)), prefix).toBe(true);
    }
  });

  it('redacts every route with an id or a secret in its address', () => {
    // A print shop product's key is one of a fixed few words (poster, canvas, mug…), never an id;
    // so is a credits section's (home, landmarks…)
    const publicWords = new Set([routes.SHOP_PRODUCT_PAGE_URL, routes.CREDITS_SECTION_PAGE_URL]);
    const withParams = Object.values(routes).filter((value) => typeof value === 'string' && value.includes('/:') && !publicWords.has(value));
    expect([...ANALYTICS_REDACTED_ROUTES].sort()).toEqual([...new Set(withParams)].sort());
  });

  it('puts the challenge join link before the challenge page, so a join code is never read as an id', () => {
    expect(ANALYTICS_REDACTED_ROUTES.indexOf('/challenges/join/:code')).toBeLessThan(ANALYTICS_REDACTED_ROUTES.indexOf('/challenges/:challengeId'));
    expect(ANALYTICS_REDACTED_ROUTES.indexOf('/travel-showdown/join/:code')).toBeLessThan(ANALYTICS_REDACTED_ROUTES.indexOf('/travel-showdown/:groupId'));
  });
});

describe('the path helpers', () => {
  it('build addresses with their ids encoded', () => {
    expect(routes.mapPath('a b/c')).toBe('/maps/a%20b%2Fc');
    expect(routes.mapPassportPath('m1')).toBe('/maps/m1/passport');
    expect(routes.sharedPassportPath('K7QX-M2PA')).toBe('/shared/K7QX-M2PA/passport');
    expect(routes.sharedPath('K7QX M2PA')).toBe('/shared/K7QX%20M2PA');
    expect(routes.embedPath('K7QX-M2PA')).toBe('/embed/K7QX-M2PA');
    expect(routes.guessPath('GWHR-2WAS')).toBe('/guess/GWHR-2WAS');
    expect(routes.showPath('SPN2-SHW8')).toBe('/show/SPN2-SHW8');
    expect(routes.postcardPath('PST2-CRD8')).toBe('/postcard/PST2-CRD8');
    expect(routes.isEmbedPath('/embed/K7QX-M2PA')).toBe(true);
    expect(routes.isEmbedPath('/EMBED/K7QX-M2PA')).toBe(true);
    expect(routes.isEmbedPath('/embedded')).toBe(false);
    expect(routes.isEmbedPath('/shared/K7QX-M2PA')).toBe(false);
    expect(routes.tripPath('t/1')).toBe('/trips/t%2F1');
    expect(routes.challengePath('c1')).toBe('/challenges/c1');
    expect(routes.challengeJoinPath('CHA2-YR5R')).toBe('/challenges/join/CHA2-YR5R');
    expect(routes.vsPath('g/1')).toBe('/travel-showdown/g%2F1');
    expect(routes.vsJoinPath('VS22-FRND')).toBe('/travel-showdown/join/VS22-FRND');
    expect(routes.giftPath('ABCD EFGH')).toBe('/gift/ABCD%20EFGH');
    expect(routes.comparePath('m&1')).toBe('/compare?a=m%261');
    expect(routes.continentPagePath('europe')).toBe('/travel/europe');
    expect(routes.countryGuidePath('europe', 'spain')).toBe('/travel/europe/spain');
    // A guide that is its continent: at the continent's own address
    expect(routes.countryGuidePath('antarctica', 'antarctica')).toBe('/travel/antarctica');
    expect(routes.monthPagePath('june')).toBe('/where-to-go/june');
  });

  it('opens the importer with a map, or without one', () => {
    expect(routes.importPath('m 1')).toBe('/import?map=m%201');
    expect(routes.importPath()).toBe('/import');
  });

  it('opens the photo scan with a map, or without one', () => {
    expect(routes.scanPath('m 1')).toBe('/scan?map=m%201');
    expect(routes.scanPath()).toBe('/scan');
  });

  it('points the legal links at the sections of one page', () => {
    expect(routes.TERMS_AND_CONDITIONS_PAGE_URL).toBe(`${routes.LEGAL_AGREEMENTS_PAGE_URL}#terms-and-conditions`);
    expect(routes.PRIVACY_POLICIES_PAGE_URL).toBe(`${routes.LEGAL_AGREEMENTS_PAGE_URL}#privacy-policy`);
  });
});
