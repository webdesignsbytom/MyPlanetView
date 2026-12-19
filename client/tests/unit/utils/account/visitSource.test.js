// @vitest-environment node
// Where a visit started (src/utils/account/visitSource.js, docs/API.md "Where sign-ups come
// from"): the order, the first page winning, and nothing secret kept. Its lists are the
// server's (server/src/utils/signupSources.js), compared here.
import { afterEach, beforeEach, describe, expect, it } from 'vitest';
import * as server from '../../../../../server/src/utils/signupSources.js';
import {
  DIRECT_SOURCE,
  REFERRER_SOURCES,
  SHARE_PAGE_SOURCES,
  cleanSource,
  refineVisitSource,
  rememberVisitSource,
  rememberedVisitSource,
  sourceFor,
} from '@/utils/account/visitSource';

const ORIGIN = 'https://myplanetview.me';
const page = (pathname, search = '', referrer = '') => ({ pathname, search, referrer, origin: ORIGIN });

describe('the lists', () => {
  it('are the server’s', () => {
    expect(SHARE_PAGE_SOURCES).toEqual(server.SHARE_PAGE_SOURCES);
    expect(REFERRER_SOURCES).toEqual(server.REFERRER_SOURCES);
    expect(DIRECT_SOURCE).toBe(server.DIRECT_SOURCE);
    for (const value of ['shared-map', ' Creator ', 'has space', 'a'.repeat(41), '', null, 'https://x.com']) {
      expect(cleanSource(value)).toBe(server.cleanSignupSource(value));
    }
  });
});

describe('sourceFor', () => {
  it('names each share page by its kind', () => {
    expect(sourceFor(page('/shared/ABCD-2345-EFGH'))).toBe('shared-map');
    expect(sourceFor(page('/show/SPN2-SHW8-TRP5'))).toBe('show');
    expect(sourceFor(page('/postcard/PST2-CRD8-FRNC'))).toBe('postcard');
    expect(sourceFor(page('/guess/GWHR-2WAS-7MAP'))).toBe('guess');
    expect(sourceFor(page('/embed/ABCD-2345-EFGH'))).toBe('embed');
    expect(sourceFor(page('/challenges/join/CHA2-YR5R-DTRP'))).toBe('challenge');
    expect(sourceFor(page('/travel-showdown/join/VS22-FRND-8MAX'))).toBe('vs');
    // Its old address (until 19 Dec 2026)
    expect(sourceFor(page('/vs/join/VS22-FRND-8MAX'))).toBe('vs');
    expect(sourceFor(page('/invite/a-long-token'))).toBe('invite');
    expect(sourceFor(page('/gift/GFT2-ABCD-2345'))).toBe('gift');
    expect(sourceFor(page('/Shared/abcd'))).toBe('shared-map');
    // Not the pages they start like
    expect(sourceFor(page('/challenges'))).toBe('direct');
    expect(sourceFor(page('/gifts'))).toBe('direct');
  });

  it('puts a share page before a campaign tag, a tag before the referrer, and the referrer before direct', () => {
    expect(sourceFor(page('/shared/ABCD', '?utm_source=creator', 'https://www.google.com/'))).toBe('shared-map');
    expect(sourceFor(page('/', '?utm_source=creator&utm_medium=tiktok', 'https://www.google.com/'))).toBe('creator');
    expect(sourceFor(page('/pricing', '', 'https://www.google.co.uk/'))).toBe('google');
    expect(sourceFor(page('/pricing'))).toBe('direct');
  });

  it('knows a member’s invite link from a creator’s', () => {
    expect(sourceFor(page('/sign-up', '?code=ROBIN2345'))).toBe('referral');
    expect(sourceFor(page('/sign-up', '?code=SAMTRAVELS&utm_source=creator&utm_medium=youtube'))).toBe('creator');
    expect(sourceFor(page('/sign-up'))).toBe('direct');
    // A creator's code on another page is no member's link
    expect(sourceFor(page('/', '?code=SAMTRAVELS'))).toBe('direct');
  });

  it('names the sites on its list, any other as `other-site`, and never this site', () => {
    expect(sourceFor(page('/', '', 'https://l.instagram.com/'))).toBe('instagram');
    expect(sourceFor(page('/', '', 'https://www.tiktok.com/'))).toBe('tiktok');
    expect(sourceFor(page('/', '', 'https://pin.it/'))).toBe('pinterest');
    expect(sourceFor(page('/', '', 'https://out.reddit.com/x'))).toBe('reddit');
    expect(sourceFor(page('/', '', 'https://lm.facebook.com/'))).toBe('facebook');
    expect(sourceFor(page('/', '', 'https://youtu.be/abc'))).toBe('youtube');
    expect(sourceFor(page('/', '', 'https://someones-blog.example/post'))).toBe('other-site');
    // Gmail's app isn't Google's search
    expect(sourceFor(page('/', '', 'android-app://com.google.android.gm/'))).toBe('other-site');
    expect(sourceFor(page('/', '', `${ORIGIN}/faq`))).toBe('direct');
    expect(sourceFor(page('/', '', 'not a url'))).toBe('direct');
  });

  it('keeps only a kind, a cleaned tag or a site’s name: never a code, an id or an address', () => {
    const sources = [
      sourceFor(page('/shared/ABCD-2345-EFGH', '?utm_source=x')),
      sourceFor(page('/sign-up', '?code=ROBIN2345')),
      sourceFor(page('/', '?utm_source=ABCD-2345-EFGH%2Fsecret')),
      sourceFor(page('/', '?utm_source=https://evil.example/?token=1')),
      sourceFor(page('/', '', 'https://someones-blog.example/post?id=123')),
    ];
    expect(sources).toEqual(['shared-map', 'referral', 'direct', 'direct', 'other-site']);
    for (const source of sources) expect(source).not.toMatch(/ABCD|2345|ROBIN|blog|123|token/i);
  });
});

describe('remembering it for the visit', () => {
  const store = new Map();
  beforeEach(() => {
    globalThis.window = {
      sessionStorage: {
        getItem: (key) => (store.has(key) ? store.get(key) : null),
        setItem: (key, value) => store.set(key, String(value)),
        removeItem: (key) => store.delete(key),
      },
    };
  });
  afterEach(() => {
    store.clear();
    delete globalThis.window;
  });

  it('keeps the first page’s, whatever comes after', () => {
    expect(rememberedVisitSource()).toBeNull();
    rememberVisitSource(page('/shared/ABCD'));
    rememberVisitSource(page('/', '?utm_source=creator'));
    expect(rememberedVisitSource()).toBe('shared-map');
    expect(store.get('mpv:signupSource')).toBe('shared-map');
  });

  it('makes a shared link a trip once the page knows, only while it still says a map', () => {
    rememberVisitSource(page('/shared/ABCD'));
    refineVisitSource('shared-map', 'shared-trip');
    expect(rememberedVisitSource()).toBe('shared-trip');
    store.set('mpv:signupSource', 'google');
    refineVisitSource('shared-map', 'shared-trip');
    expect(rememberedVisitSource()).toBe('google');
  });

  it('ignores anything stored that isn’t a source', () => {
    store.set('mpv:signupSource', 'has space');
    expect(rememberedVisitSource()).toBeNull();
  });

  it('carries on when storage is blocked', () => {
    globalThis.window = {
      sessionStorage: {
        getItem: () => {
          throw new Error('SecurityError');
        },
        setItem: () => {
          throw new Error('SecurityError');
        },
      },
    };
    expect(() => rememberVisitSource(page('/shared/ABCD'))).not.toThrow();
    expect(rememberedVisitSource()).toBeNull();
  });
});
