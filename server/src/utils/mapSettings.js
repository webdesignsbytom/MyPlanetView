// A user's map viewing preferences (Profile.mapSettings). Pure, so it's unit-tested.
import { isAskedYear } from './seasonStyles.js';

// Jupiter clouds and Galaxy were taken out on 16 Nov 2026 (the user's wish): a profile
// that saved one keeps it until the next save, and the client opens it as the animated sea
// 'mono' is Black and white, the world map in greys (19 Nov 2026: it was the switch
// blackAndWhite, which is now dropped like any unknown key)
// 'engraved' is the World map's countries on an engraved ocean (25 Nov 2026, the user's wish)
export const MAP_STYLES = Object.freeze(['animated', 'mono', 'old-map', 'starry', 'engraved']);
// 'detailed' shows country names, grid lines and landmarks at every zoom
export const MAP_TYPES = Object.freeze(['regular', 'detailed']);
// The landmark pins (17 Nov 2026): when zoomed in, at every zoom, only the passport's
// stamped ones, or none (the client's LANDMARK_PIN_MODES)
export const LANDMARK_PIN_MODES = Object.freeze(['zoomed', 'always', 'stamped', 'off']);
// The statistics' distances (24 Nov 2026, the user's wish: "Americans in miles always"):
// miles for a map whose home is in the United States, else kilometres; or always one of them
// (the client's DISTANCE_UNITS)
export const DISTANCE_UNITS = Object.freeze(['auto', 'km', 'miles']);
export const MAP_SETTING_FLAGS = Object.freeze([
  'showGrid',
  'showGridLabels',
  'animatedSea',
  'showCountryNames',
  // Each country's name in its own language and script on the map, its hover card and its
  // ticket's title (13 Dec 2026, the user's wish; off unless turned on). Only the view changes
  'ownCountryNames',
  'hoverPreview',
  // From my_planet: the visited / not-visited filters and the map's banner
  'showVisited',
  'showUnvisited',
  'showUserBanner',
  // Draw Antarctica and the south poles (on unless turned off); only the view changes
  'showAntarctica',
  // The pinned-note mark beside places with moments (on unless turned off)
  'showMoments',
  // The luggage tag under the map's title with the nearest unmet goal (on unless turned off)
  'showGoalTag',
  // The countdown to the next planned trip, and the map's key (25 Nov 2026, the user's wish;
  // both on unless turned off)
  'showTripCountdown',
  'showMapKey',
  // The tips the map opens with, once a visit (on unless turned off)
  'showTips',
  // The celebration screen for a landmark's first stamp or a country's first visit (24 Nov
  // 2026; on unless turned off)
  'showCelebrations',
  // The map's keyboard shortcuts (13 Dec 2026, the user's idea; on unless turned off): single
  // keys, so each viewer can turn them off (WCAG 2.1.4)
  'keyboardShortcuts',
  // The looks back at a year of travel (8 Dec 2026, the user's wish; both on unless turned
  // off): last year's, as the New Year starts, and the year since a birthday, on it
  'showNewYearReview',
  'showBirthdayReview',
  // Whether the map has offered "Where have you been?" (ticking countries; 22 Nov 2026): once
  // per account, the first time a map of theirs with few countries opens
  'countriesAsked',
  // Whether the map has shown its welcome (19 Dec 2026, the user's wish): once per account, the
  // first time a new person's map loads
  'welcomeShown',
  // The strings tied between places (docs/API.md "Strings"; on unless turned off): the visited
  // places' and, apart, the planned ones' (25 Nov 2026)
  'showStrings',
  'showPlannedStrings',
  // The owner's own: the supporter badge on the banner of every map they own, for everyone
  // who opens them (docs/API.md "The supporter badge"; 24 Nov 2026; on unless turned off)
  'showSupporterBadge',
  // The owner's own too: a free month from them, through their invite code, for anyone signed
  // out who opens one of their share links (docs/API.md "Where sign-ups come from"; 10 Dec
  // 2026, job 3; on unless turned off)
  'offerFreeMonth',
]);

// The year each look back last showed (whole numbers from 2026, as christmasAsked)
export const SHOWN_YEAR_KEYS = Object.freeze(['newYearReviewShown', 'birthdayReviewShown']);

/**
 * The style a map is shown in to everyone who opens it, share links too (docs/API.md "Map
 * styles"; 22 Nov 2026, the user's wish): its own (`TravelMap.style`, chosen in Settings by
 * the owner or a co-owner), else the owner's own style, else null (each viewer's own).
 * A style taken out since it was saved counts as none.
 */
export const mapStyleOf = (style, ownerSettings) => {
  if (MAP_STYLES.includes(style)) return style;
  const owners = ownerSettings && typeof ownerSettings === 'object' ? ownerSettings.style : null;
  return MAP_STYLES.includes(owners) ? owners : null;
};

const isPlainObject = (value) =>
  value !== null && typeof value === 'object' && !Array.isArray(value) && Object.getPrototypeOf(value) === Object.prototype;

/**
 * Keep only the known settings; anything else is dropped.
 * A known key with the wrong kind of value is refused.
 * -> { ok: true, value } or { ok: false }.
 */
export function cleanMapSettings(input) {
  if (!isPlainObject(input)) return { ok: false };
  const value = {};
  if (input.style !== undefined) {
    if (!MAP_STYLES.includes(input.style)) return { ok: false };
    value.style = input.style;
  }
  if (input.mapType !== undefined) {
    if (!MAP_TYPES.includes(input.mapType)) return { ok: false };
    value.mapType = input.mapType;
  }
  if (input.landmarkPins !== undefined) {
    if (!LANDMARK_PIN_MODES.includes(input.landmarkPins)) return { ok: false };
    value.landmarkPins = input.landmarkPins;
  }
  if (input.distanceUnit !== undefined) {
    if (!DISTANCE_UNITS.includes(input.distanceUnit)) return { ok: false };
    value.distanceUnit = input.distanceUnit;
  }
  // The year the map last offered its Christmas style (the December pop-up, docs/API.md
  // "Seasonal map styles"): once a season per account
  if (input.christmasAsked !== undefined) {
    if (!isAskedYear(input.christmasAsked)) return { ok: false };
    value.christmasAsked = input.christmasAsked;
  }
  // The years the looks back last showed (8 Dec 2026): the New Year's, and the birthday's
  // (the birthday's own year), each once a year per account
  for (const key of SHOWN_YEAR_KEYS) {
    if (input[key] === undefined) continue;
    if (!isAskedYear(input[key])) return { ok: false };
    value[key] = input[key];
  }
  for (const flag of MAP_SETTING_FLAGS) {
    if (input[flag] === undefined) continue;
    if (typeof input[flag] !== 'boolean') return { ok: false };
    value[flag] = input[flag];
  }
  return { ok: true, value };
}
