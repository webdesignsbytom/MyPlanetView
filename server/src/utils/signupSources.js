// Where sign-ups come from (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3). The
// share pages pause Google Analytics (their addresses are secret) and GA only counts people
// who accept cookies, so the server keeps how each account found us: the browser notes where
// the visit started (the client's utils/account/visitSource.js, a copy of these lists) and
// sends it with the sign-up (`signupSource`), kept on Profile.signupSource. Only the kind of
// page, a campaign tag or a site's name: never a code or an id. Pure, so it's tested on its
// own (tests/signupSources.test.js).

/** The share pages, each the kind of page a visit started on. */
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

// A campaign tag (`utm_source`): what our own and creators' links carry (creator, embed…),
// kept as written once cleaned
const CAMPAIGN_TAG = /^[a-z0-9][a-z0-9_-]{0,39}$/;

/**
 * A sign-up's `signupSource`, cleaned: lower case, trimmed, then one of the lists above or a
 * campaign tag (letters, digits, `-` and `_`, 40 at most). -> the source, or null for anything
 * else (left off the account; never a reason to refuse the sign-up).
 */
export function cleanSignupSource(value) {
  if (typeof value !== 'string') return null;
  const source = value.trim().toLowerCase();
  return CAMPAIGN_TAG.test(source) ? source : null;
}

/** Whether a source is one of the named kinds (a share page, a site, direct), not a campaign tag. */
export const isNamedSource = (source) =>
  SHARE_PAGE_SOURCES.includes(source) || REFERRER_SOURCES.includes(source) || source === DIRECT_SOURCE;

/** The funnel's steps, in order: each counts the accounts that got that far. */
export const FUNNEL_STEPS = Object.freeze(['signedUp', 'verified', 'markedCountry', 'addedPhoto', 'shared', 'trial', 'paying']);

const emptySteps = () => Object.fromEntries(FUNNEL_STEPS.map((step) => [step, 0]));

/**
 * The admin's sign-ups by source from the funnel query's rows (`{ source, recent, ...steps }`,
 * one per source and whether the account was made in the last 30 days; `source` '' for an
 * account made before sources were kept). -> `{ sources: [{ source, recent: steps, allTime:
 * steps }], totals: { recent: steps, allTime: steps } }`, the most sign-ups of all time first
 * (then by name), the accounts with no source last.
 */
export function signupSourcesView(rows) {
  const bySource = new Map();
  const totals = { recent: emptySteps(), allTime: emptySteps() };
  for (const row of rows || []) {
    const source = row.source || null;
    const entry = bySource.get(source) ?? { source, recent: emptySteps(), allTime: emptySteps() };
    for (const step of FUNNEL_STEPS) {
      const n = Number(row[step]) || 0;
      entry.allTime[step] += n;
      totals.allTime[step] += n;
      if (row.recent) {
        entry.recent[step] += n;
        totals.recent[step] += n;
      }
    }
    bySource.set(source, entry);
  }
  const sources = [...bySource.values()].sort((a, b) => {
    if (!a.source !== !b.source) return a.source ? -1 : 1;
    return b.allTime.signedUp - a.allTime.signedUp || String(a.source).localeCompare(String(b.source));
  });
  return { sources, totals };
}
