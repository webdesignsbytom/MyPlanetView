// The upgrade dialog's words (docs/API.md "Map limits"; 7 Dec 2026, the user's wish: one dialog
// that tells people to upgrade wherever a limit is hit). One entry per limit: what was hit, and
// what each plan gives for it. The server names the limit on each refusal (`limit`, `used`,
// `max`: server/src/utils/planLimits.js PLAN_LIMITS); `originals` (Economy's print copies) and
// `ads` (the travel ads Economy shows) are the site's own. A test checks every limit the server
// can send has words here.
import { PAID_PLAN_IDS, VIDEO_MAX_SECONDS, planOf } from '@/utils/constants/plans';
import { countryName } from '@/utils/map/countries';

const number = (n) => Number(n).toLocaleString('en-GB');
const gigabytes = (bytes) => `${number(Math.round(Number(bytes) / 1000 ** 3))} GB`;
const limitsOf = (planId) => planOf(planId).limits;

// Each limit: `title` (what was hit), `detail` (its numbers, when known), and `amount(planId)`,
// how much of it a plan gives (a bigger number lifts it; 0 none), with `gives(planId)` in words
const REASONS = Object.freeze({
  photosPerCountry: {
    title: ({ place }) => (place ? `${countryName(place)} is full` : 'This country is full'),
    detail: ({ used, max, place }) =>
      `${number(used)} of ${number(max)} photos ${place ? `of ${countryName(place)}` : 'of this country'} on this map.`,
    why: 'That’s the most this map’s plan keeps of one country. Every photo already there stays.',
    amount: (planId) => limitsOf(planId).photosPerCountry,
    gives: (planId) => `${number(limitsOf(planId).photosPerCountry)} photos of each country`,
  },
  videosPerCountry: {
    title: ({ place }) => (place ? `${countryName(place)}’s videos are full` : 'This country’s videos are full'),
    detail: ({ used, max, place }) =>
      `${number(used)} of ${number(max)} videos ${place ? `of ${countryName(place)}` : 'of this country'} on this map.`,
    why: 'That’s the most any plan keeps of one country.',
    amount: (planId) => limitsOf(planId).videosPerCountry,
    gives: (planId) => `${number(limitsOf(planId).videosPerCountry)} videos of each country`,
  },
  storage: {
    title: () => 'This map’s storage is full',
    detail: ({ used, max }) => `${gigabytes(used)} of ${gigabytes(max)} of photos on this map.`,
    why: 'Full-size originals take room: this is the most this map’s plan keeps.',
    // Economy keeps print copies and has no storage limit, so it never lifts one
    amount: (planId) => limitsOf(planId).storageCapBytes || 0,
    gives: (planId) => `${gigabytes(limitsOf(planId).storageCapBytes)} of photos on each map`,
  },
  videos: {
    title: () => 'Videos are part of First Class',
    detail: () => 'This map’s plan keeps photos only.',
    why: 'Videos play in every browser, and each keeps its own place on the map.',
    amount: (planId) => (limitsOf(planId).videos ? limitsOf(planId).videosPerCountry : 0),
    gives: (planId) =>
      `videos: ${number(limitsOf(planId).videosPerCountry)} of each country, up to ${Math.round(VIDEO_MAX_SECONDS / 60)} minutes each`,
  },
  photoShows: {
    title: () => 'Every saved slideshow is in use',
    detail: ({ used, max }) => `${number(used)} of ${number(max)} slideshows saved on this map.`,
    why: 'Delete one you no longer share, or keep more with a bigger plan.',
    amount: (planId) => limitsOf(planId).photoShows,
    gives: (planId) => `${number(limitsOf(planId).photoShows)} saved slideshows on each map`,
  },
  postcardFront: {
    title: () => 'Landmark and photo fronts are part of Business',
    detail: () => 'On Economy a postcard’s front is a city, the wilderness or the place’s poster.',
    why: 'Send a famous landmark, or one of your own photos, on the front of your postcards.',
    amount: (planId) => (planOf(planId).rank >= planOf('REGULAR').rank ? 1 : 0),
    gives: () => 'famous landmarks and your own photos on postcards',
  },
  extraMap: {
    title: () => 'Your free maps are in use',
    detail: ({ used, max }) => `${number(used)} of ${number(max)} maps in use.`,
    why: 'Each map past the free ones is an extra map, paid for on its own.',
    // An extra map is its own purchase (ExtraMapDialog): no plan lifts it
    amount: () => 0,
    gives: () => '',
  },
  originals: {
    title: () => 'Economy keeps a print copy',
    detail: () => 'Each photo is kept as a print-quality copy, good up to A4.',
    why: 'Keep every photo as you took it, full size, to download or print any size.',
    amount: (planId) => (limitsOf(planId).keepsOriginals ? 1 : 0),
    gives: () => 'your full-size originals, as you took them',
  },
  // "No ads with Business" under a travel ad (components/plans/NoAdsLink.jsx; 9 Dec 2026): the
  // account's own plan, as a viewer who pays sees none on any map (the server's adEveryFor)
  ads: {
    title: () => 'No ads with Business or First Class',
    detail: () => `On Economy, photo galleries show a travel offer after every ${planOf('FREE').adEvery} photos, and slideshows one at the end.`,
    why: 'Business and First Class show none, on your maps or anyone else’s.',
    amount: (planId) => (planOf(planId).rank > 0 ? 1 : 0),
    gives: () => 'no ads, on any map you open',
  },
});

/** Every limit the dialog has words for. */
export const UPGRADE_LIMITS = Object.freeze(Object.keys(REASONS));

export const hasUpgradeWords = (limit) => Object.hasOwn(REASONS, limit);

/**
 * The paid plans above `planId` that give more of `limit`, cheapest first:
 * `[{ plan, name, gives }]` (none on First Class, or for a limit no plan lifts).
 */
export function upgradeChoices(limit, planId = 'FREE') {
  const reason = REASONS[limit];
  if (!reason) return [];
  const now = reason.amount(planOf(planId).id);
  return PAID_PLAN_IDS.filter((id) => planOf(id).rank > planOf(planId).rank && reason.amount(id) > now).map((id) => ({
    plan: id,
    name: planOf(id).name,
    gives: reason.gives(id),
  }));
}

// The limits whose refusal counts something ("30 of 30 photos of France on this map.")
const COUNTED = ['photosPerCountry', 'videosPerCountry', 'storage', 'photoShows', 'extraMap'];

/**
 * The words for a limit hit: `{ title, detail, why }`. `numbers`: `{ used, max, place,
 * message }`. A counted limit's `detail` is the server's `message` when there is one (a
 * refusal's, which names the country), else its numbers in words; any other limit's is its own
 * line.
 */
export function upgradeWords(limit, numbers = {}) {
  const reason = REASONS[limit] || REASONS.photosPerCountry;
  const { used = null, max = null, place = null, message = null } = numbers;
  const known = used !== null && used !== undefined && max !== null && max !== undefined;
  const detail = !COUNTED.includes(limit) ? reason.detail({}) : message || (known ? reason.detail({ used, max, place }) : '');
  return { title: reason.title({ place }), detail, why: reason.why };
}

/** Who can lift it, for someone who isn't the owner: "Ask Charlie, the map’s owner, to upgrade it." */
export const askOwnerText = (ownerName) =>
  `A map’s plan is its owner’s. Ask ${ownerName ? `${ownerName}, the map’s owner,` : 'the map’s owner'} if they’d like to upgrade it.`;

/** One of the free maps, which stay on Economy whatever the account's plan. */
export const ECONOMY_MAP_TEXT =
  'This is one of your two free maps, which keep Economy’s limits whatever your plan. Your plan’s limits are on your main map and the maps you pay for: make this your main map, or move it onto your plan, under This map in Settings.';

/** First Class at a limit: nothing to upgrade to. */
export const TOP_PLAN_TEXT = 'First Class is our top plan, so this is the most any map keeps.';
