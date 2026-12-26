// The parts of the site this browser has opened (26 Dec 2026, the user's wish: our own cards in a
// gallery's ad slot show "map extras they've not tried", utils/plans/houseCards.js). Kept in this
// browser only, never sent anywhere: localStorage TRIED_PARTS_KEY, a list of the parts' names.
// App.jsx marks a part each time its page opens (markTriedPath).
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

export const TRIED_PARTS_KEY = 'mpv:triedParts';

/** The parts a house card may offer to try, each with the pages that count as trying it. */
export const TRIED_PARTS = Object.freeze(['passport', 'bucketList', 'scrapbook', 'trips', 'import']);

// A map's own pages (never a share link's: someone else's passport isn't trying your own)
const PART_PATHS = [
  ['passport', /^\/(maps\/[^/]+\/)?passport\/?$/],
  ['bucketList', /^\/(maps\/[^/]+\/)?bucket-list\/?$/],
  ['scrapbook', /^\/(maps\/[^/]+\/)?scrapbook\/?$/],
  // The trips list, or a trip of one's own opened
  ['trips', /^\/((maps\/[^/]+\/)?trips|trips\/[^/]+)\/?$/],
  ['import', /^\/import\/?$/],
];

/** The part a page's address opens, or null. */
export function partForPath(pathname) {
  const path = String(pathname || '').toLowerCase();
  return PART_PATHS.find(([, pattern]) => pattern.test(path))?.[0] ?? null;
}

/** The parts tried in this browser, as a Set (empty when storage is blocked or the record is bad). */
export function readTriedParts() {
  try {
    const list = JSON.parse(getStoredItem(TRIED_PARTS_KEY) || '[]');
    return new Set(Array.isArray(list) ? list.filter((part) => TRIED_PARTS.includes(part)) : []);
  } catch {
    return new Set();
  }
}

/** Mark `part` tried in this browser (a no-op for one not in TRIED_PARTS, or one already there). */
export function markTriedPart(part) {
  if (!TRIED_PARTS.includes(part)) return;
  const tried = readTriedParts();
  if (tried.has(part)) return;
  tried.add(part);
  setStoredItem(TRIED_PARTS_KEY, JSON.stringify([...tried]));
}

/** Mark the part a page's address opens, if any. */
export const markTriedPath = (pathname) => markTriedPart(partForPath(pathname));
