// The icons on a comparison's page (21 Dec 2026, the user's wish: "now this page need style updates"):
// each category's on its ticket's gold stamp, and each badge's as its sticker has it
// (utils/achievements/badgeIcons.js), found from its key alone, as a comparison sends keys only.
import {
  FaBinoculars,
  FaCalendarAlt,
  FaFlag,
  FaGlobeAmericas,
  FaGlobeEurope,
  FaLandmark,
  FaMedal,
  FaPlane,
  FaRoute,
  FaUniversity,
} from 'react-icons/fa';
import { badgeIcon } from '@/utils/achievements/badgeIcons';

export const VS_CATEGORY_ICONS = Object.freeze({
  countries: FaGlobeEurope,
  unCountries: FaFlag,
  continents: FaGlobeAmericas,
  landmarks: FaLandmark,
  worldHeritage: FaUniversity,
  oneShots: FaBinoculars,
  badges: FaMedal,
  flights: FaPlane,
  daysAway: FaCalendarAlt,
  distanceKm: FaRoute,
});

/** A category's icon (a medal for one it doesn't know). */
export const vsCategoryIcon = (category) => VS_CATEGORY_ICONS[category] || FaMedal;

// A badge's group from its key (the server's utils/badges.js keys), longest first
const KEY_GROUPS = [
  ['challenge-wins-', 'challenges'],
  ['countries-', 'countries'],
  ['continents-', 'continents'],
  ['continent-', 'continents'],
  ['region-', 'regions'],
  ['landmarks-', 'landmarks'],
  ['unesco-', 'landmarks'],
  ['oneshots-', 'oneShots'],
  ['big-five', 'oneShots'],
  ['capitals-', 'capitals'],
  ['photos-', 'photos'],
  ['bucket-', 'bucket'],
];
const SPECIAL = new Set(['antarctica', 'north-pole', 'south-pole']);

/** A badge's icon from its key alone: a country collection's medal a medal, else its sticker's. */
export function vsBadgeIcon(key) {
  const text = String(key);
  if (text.startsWith('collect-')) return FaMedal;
  const group = SPECIAL.has(text) ? 'special' : KEY_GROUPS.find(([prefix]) => text.startsWith(prefix))?.[1];
  return badgeIcon({ key: text, group });
}
