// Where a visit started (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3): the
// share pages pause Google Analytics (their addresses are secret), and GA only counts people
// who accept cookies, so the first page of a visit notes how the person found us, kept for the
// visit (sessionStorage), and the sign-up sends it (`signupSource`) for the server to keep on
// the account. Only the kind of page, a campaign tag or a site's name: never a code, an id or
// an address. The lists are the server's (src/utils/signupSources.js), compared by a test.
import {
  CHALLENGE_JOIN_PAGE_URL,
  EMBED_PAGE_URL,
  GIFT_PAGE_URL,
  GUESS_PAGE_URL,
  INVITE_PAGE_URL,
  POSTCARD_PAGE_URL,
  SHARED_PAGE_URL,
  SHOW_PAGE_URL,
  SIGN_UP_PAGE_URL,
  VS_JOIN_PAGE_URL,
  movedAppPath,
} from '@/utils/constants/routes';
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

/** The share pages, each the kind of page a visit started on (the server's list). */
export const SHARE_PAGE_SOURCES = Object.freeze([
  'shared-map',
  'shared-trip',
  'show',
  'postcard',
  'guess',
  'embed',
  'challenge',
  'vs',
  'invite',
  'gift',
  // A member's invite link (`/sign-up?code=…` with no campaign tag: "Give a month, get a month")
  'referral',
]);

/** The referring sites named, from their address; any other site is `other-site`. */
export const REFERRER_SOURCES = Object.freeze(['google', 'instagram', 'tiktok', 'pinterest', 'reddit', 'facebook', 'youtube', 'other-site']);

/** No share page, campaign tag or referring site. */
export const DIRECT_SOURCE = 'direct';

// A campaign tag, as the server keeps one: letters, digits, `-` and `_`, 40 at most
const CAMPAIGN_TAG = /^[a-z0-9][a-z0-9_-]{0,39}$/;

/** A campaign tag or source cleaned as the server cleans it, or null. */
export function cleanSource(value) {
  if (typeof value !== 'string') return null;
  const source = value.trim().toLowerCase();
  return CAMPAIGN_TAG.test(source) ? source : null;
}

const prefixOf = (route) => `${route.split('/:')[0]}/`;

// Each share page's start, longest first. A shared map and a shared trip share an address: the
// page says `shared-map`, and the shared page makes it `shared-trip` once it knows (refineVisitSource)
const SHARE_PAGES = [
  [prefixOf(CHALLENGE_JOIN_PAGE_URL), 'challenge'],
  [prefixOf(VS_JOIN_PAGE_URL), 'vs'],
  [prefixOf(SHARED_PAGE_URL), 'shared-map'],
  [prefixOf(SHOW_PAGE_URL), 'show'],
  [prefixOf(POSTCARD_PAGE_URL), 'postcard'],
  [prefixOf(GUESS_PAGE_URL), 'guess'],
  [prefixOf(EMBED_PAGE_URL), 'embed'],
  [prefixOf(INVITE_PAGE_URL), 'invite'],
  [prefixOf(GIFT_PAGE_URL), 'gift'],
];

// The sites named, by the end of their host name
const SITES = [
  [/(^|\.)google\.(com|[a-z]{2}|co\.[a-z]{2}|com\.[a-z]{2})$/, 'google'],
  [/(^|\.)instagram\.com$/, 'instagram'],
  [/(^|\.)tiktok\.com$/, 'tiktok'],
  [/(^|\.)(pinterest\.(com|[a-z]{2}|co\.[a-z]{2}|com\.[a-z]{2})|pin\.it)$/, 'pinterest'],
  [/(^|\.)(reddit\.com|redd\.it)$/, 'reddit'],
  [/(^|\.)(facebook\.com|fb\.com|fb\.me)$/, 'facebook'],
  [/(^|\.)(youtube\.com|youtu\.be)$/, 'youtube'],
];

/** The site a referrer names, or null for none or this site's own pages. */
function referrerSource(referrer, origin) {
  if (!referrer) return null;
  let url;
  try {
    url = new URL(referrer);
  } catch {
    return null;
  }
  if (url.origin === origin) return null;
  if (url.protocol !== 'https:' && url.protocol !== 'http:') return 'other-site';
  const host = url.hostname.toLowerCase();
  return SITES.find(([pattern]) => pattern.test(host))?.[1] ?? 'other-site';
}

/**
 * How a visit that starts on this page found us, in this order (docs/history/HISTORY.md job 3): a share
 * page's kind, else the address's `utm_source`, else the referring site, else `direct`.
 * `{ pathname, search, referrer, origin }`: the page's address and `document.referrer`.
 */
export function sourceFor({ pathname = '', search = '', referrer = '', origin = '' } = {}) {
  // An old address (a Vs join link sent before it moved) as its new one
  const path = movedAppPath(pathname).toLowerCase();
  const params = new URLSearchParams(search);
  const tag = cleanSource(params.get('utm_source'));
  const page = SHARE_PAGES.find(([start]) => path.startsWith(start))?.[1];
  if (page) return page;
  // A member's invite link carries a code and no campaign tag (a creator's carries one)
  if (!tag && (path === SIGN_UP_PAGE_URL || path === `${SIGN_UP_PAGE_URL}/`) && params.get('code')) return 'referral';
  return tag ?? referrerSource(referrer, origin) ?? DIRECT_SOURCE;
}

const SOURCE_KEY = 'mpv:signupSource';

/** The source noted for this visit, or null. */
export const rememberedVisitSource = () => cleanSource(getStoredItem(SOURCE_KEY, 'sessionStorage'));

/** Notes the visit's source from its first page; a later page never replaces it. */
export function rememberVisitSource(page) {
  if (rememberedVisitSource()) return;
  setStoredItem(SOURCE_KEY, sourceFor(page), 'sessionStorage');
}

/**
 * Makes the visit's source more exact once a page knows more: a shared link's address can't
 * say whether it's a map or a trip, so the shared page swaps `shared-map` for `shared-trip`.
 * Only while the source is still `from`.
 */
export function refineVisitSource(from, to) {
  if (rememberedVisitSource() === from) setStoredItem(SOURCE_KEY, to, 'sessionStorage');
}
