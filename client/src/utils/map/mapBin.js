// The bin for deleted maps (docs/API.md "Deleting a map"; 14 Dec 2026, the user's wish: "30 days is
// fine"): a map its owner deletes is kept MAP_BIN_DAYS, for its owner to restore or a co-owner to
// keep, then deleted for good. The server's rule (server/src/utils/mapBin.js), compared by a test.
// Relative, as the legal page's words (utils/data/termsData.js) use MAP_BIN_DAYS
import { plural, pluralWord } from '../functions/plural.js';

export const MAP_BIN_DAYS = 30;

/** "12 days left", "1 day left", "Its last day" (a binned map's `daysLeft`). */
export const binDaysWords = (daysLeft) => (daysLeft > 0 ? `${plural(daysLeft, 'day')} left` : 'Its last day');

/** The co-owners from a map's sharing settings (GET …/sharing), longest-standing first. */
export const coOwnersOf = (sharing) => (sharing?.members || []).filter((m) => m.role === 'CO_OWNER');

/** "Sam", "Sam and Alex", "Sam, Alex and Jo". */
export function namesWords(names) {
  if (names.length <= 1) return names[0] || '';
  return `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}`;
}

/** What deleting a map does, for the delete section: `coOwners` their names. */
export function deleteMapWords(mapName, coOwnerNames = []) {
  const lines = [
    `“${mapName}” goes in the bin for ${MAP_BIN_DAYS} days, out of sight of everyone it’s shared with. You can restore it from Your maps until then; after that its trips, photos and visited countries are deleted for good.`,
  ];
  if (coOwnerNames.length) {
    const who = namesWords(coOwnerNames);
    lines.push(`We’ll email ${who}, and ${pluralWord(coOwnerNames.length, 'they', 'any of them')} can keep the map as their own.`);
  }
  return lines;
}

// What's typed before a map is deleted (14 Dec 2026, the user's wish): DELETE MAP, in any case,
// spaces round and between the words tidied, so a phone's capital first letter still counts
export const DELETE_MAP_WORDS = 'DELETE MAP';
export const typedDeleteWords = (text) => (text || '').trim().replace(/\s+/g, ' ').toUpperCase() === DELETE_MAP_WORDS;
