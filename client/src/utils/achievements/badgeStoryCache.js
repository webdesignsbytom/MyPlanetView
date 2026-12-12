// Every earned badge's story, kept for the visit (8 Dec 2026, the user's wish: a badge's card
// opened again loaded its story again; "it should be stored in memory once loaded once", and as
// few spinners as possible). The map page loads them all in one request behind its loading
// screen (GET …/badge-stories, docs/API.md "Badges and goals"), each kept under its own key in
// the panel cache (utils/data/panelCache.js: in memory, shown for 20 minutes, cleared on signing
// in or out), and fetches them again whenever the badges are read again (a visit marked, photos
// uploaded), as what earned a badge can change with the map. BadgeStoryDialog shows a kept one at
// once. `where` is `{ mapId }` or `{ shareCode }`; `travellerId` one traveller's travel badge.
import { getBadgeStories, getBadgeStory } from '@/api/travelApi';
import { forget, inFlight, prefetch, recall, remember } from '@/utils/data/panelCache';

const whereKey = ({ mapId = null, shareCode = null } = {}) => (shareCode ? `share:${shareCode}` : `map:${mapId}`);
const storyKey = (where, badgeKey, travellerId = null) => `badge-story:${whereKey(where)}:${travellerId || '-'}:${badgeKey}`;
const allKey = (where) => `badge-stories:${whereKey(where)}`;

// Bumped by each fetch of a map's stories, so an older reply never replaces a newer one's
const generations = new Map();

/** A badge's story kept for this visit, or null. */
export const keptBadgeStory = (where, badgeKey, travellerId = null) => recall(storyKey(where, badgeKey, travellerId));

/**
 * Every earned badge's story on the map (and each traveller's), fetched in one request and kept,
 * unless they were fetched in the last 20 minutes or are on their way. Settles, never rejects.
 */
export function preloadBadgeStories(where) {
  return prefetch(allKey(where), async () => {
    const generation = (generations.get(whereKey(where)) || 0) + 1;
    generations.set(whereKey(where), generation);
    const { stories = {}, travellers = {} } = await getBadgeStories(where);
    if (generations.get(whereKey(where)) !== generation) return false;
    for (const [key, story] of Object.entries(stories)) remember(storyKey(where, key), story);
    for (const [travellerId, theirs] of Object.entries(travellers)) {
      for (const [key, story] of Object.entries(theirs)) remember(storyKey(where, key, travellerId), story);
    }
    return true;
  });
}

/** The same, fetched afresh: the badges were read again, so what earned them may have changed. */
export function refreshBadgeStories(where) {
  forget(allKey(where));
  return preloadBadgeStories(where);
}

/**
 * Once the badges are in (`earned`: `[{ key, travellerId? }]`, every badge earned): fetched afresh
 * when one of them has no story kept, as when a badge was awarded by the same load as the stories
 * were read. Waits for a fetch on its way first. Settles, never rejects.
 */
export async function ensureBadgeStories(where, earned) {
  await inFlight(allKey(where))?.catch(() => {});
  if (earned.every(({ key, travellerId = null }) => keptBadgeStory(where, key, travellerId))) return;
  await refreshBadgeStories(where);
}

/**
 * A badge's story: the one kept, else the one on its way with the rest, else asked for alone (and
 * kept). Rejects as getBadgeStory does.
 */
export async function loadBadgeStory(where, badgeKey, travellerId = null) {
  const kept = keptBadgeStory(where, badgeKey, travellerId);
  if (kept) return kept;
  const batch = inFlight(allKey(where));
  if (batch) {
    await batch.catch(() => {});
    const arrived = keptBadgeStory(where, badgeKey, travellerId);
    if (arrived) return arrived;
  }
  const { story } = await getBadgeStory(where, badgeKey, { travellerId });
  remember(storyKey(where, badgeKey, travellerId), story);
  return story;
}

/** The badges reply's earned badges, the map's and each traveller's: `[{ key, travellerId? }]`. */
export function earnedBadgeKeys({ badges = [], travellers = [] } = {}) {
  return [
    ...(badges || []).filter((badge) => badge.earnedAt).map((badge) => ({ key: badge.key })),
    ...(travellers || []).flatMap((person) => (person.badges || []).filter((badge) => badge.earned).map((badge) => ({ key: badge.key, travellerId: person.id }))),
  ];
}
