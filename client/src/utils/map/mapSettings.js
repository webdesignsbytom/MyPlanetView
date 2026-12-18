// A person's map viewing preferences. Saved to their profile (PUT /api/users/map-settings)
// when signed in, and to this browser either way. The server keeps the same keys
// (server/src/utils/mapSettings.js).
import { MAP_STYLE_IDS } from './mapStyles.js';
import { MAP_TYPE_IDS } from './mapTypes.js';
import { DISTANCE_UNIT_IDS } from './distanceUnits.js';
import { isAskedYear } from './seasonStyles.js';
import { getStoredItem } from '../functions/safeStorage.js';

export const MAP_SETTINGS_STORAGE_KEY = 'myPlanetViewMapSettings';

// The landmark pins (components/map/LandmarkPins.jsx, 17 Nov 2026, the user's wish: finer
// control of the dots): from zoom 3, more as the map zooms in (the default); at every zoom;
// only the landmarks stamped in the map's passport, at every zoom; or none. On either map
// type: the Detailed type no longer forces them on.
export const LANDMARK_PIN_MODES = [
  { id: 'zoomed', label: 'When zoomed in' },
  { id: 'always', label: 'Always, at every zoom' },
  { id: 'stamped', label: 'Only the landmarks in your passport' },
  { id: 'off', label: 'Off' },
];
export const LANDMARK_PIN_MODE_IDS = LANDMARK_PIN_MODES.map((mode) => mode.id);

export const DEFAULT_MAP_SETTINGS = {
  style: 'animated',
  mapType: 'regular',
  // Only the passport's landmarks, at every zoom (18 Nov 2026, the user's wish; it was 'zoomed')
  landmarkPins: 'stamped',
  // The statistics' distances (utils/map/distanceUnits.js; 24 Nov 2026, the user's wish:
  // "Americans in miles always"): miles for a map whose home is in the United States, else
  // kilometres, unless one is chosen
  distanceUnit: 'auto',
  showGrid: true,
  showGridLabels: false,
  animatedSea: true,
  showCountryNames: false,
  // Each country's name in its own language and script (utils/map/countryLocalNames.js: the
  // first, main one; 13 Dec 2026, the user's wish) on the map, its hover card and its ticket's
  // title, instead of the English: 日本, Россия, مصر. Lists and pickers stay in English
  ownCountryNames: false,
  hoverPreview: true,
  showVisited: true,
  showUnvisited: true,
  showUserBanner: true,
  // Antarctica, the South Pole and the Magnetic South Pole, and the map's extent down to
  // them (projection.js mapExtent). Only the view changes: visits and stats don't.
  showAntarctica: true,
  // The pinned note beside places with moments (components/map/MomentMarks.jsx)
  showMoments: true,
  // The luggage tag under the map's title with the nearest goal's progress
  // (components/achievements/GoalTag.jsx)
  showGoalTag: true,
  // The countdown to the next planned trip, at the map's top left
  // (components/trips/TripCountdownTag.jsx; its switch 25 Nov 2026, the user's wish)
  showTripCountdown: true,
  // The map's key, at the bottom left on wide screens (components/map/MapLegend.jsx; its
  // switch 25 Nov 2026, the user's wish)
  showMapKey: true,
  // The strings tied between places, like thread on a corkboard (components/map/MapStrings.jsx;
  // 23 Nov 2026): the map's own, each viewer's choice to show; the places visited, and apart the
  // places planned (25 Nov 2026)
  showStrings: true,
  showPlannedStrings: true,
  // The tips the map opens with, once a visit (components/map/MapTipsDialog.jsx, whose box
  // turns this off)
  showTips: true,
  // The celebration when a landmark is first stamped or a country first marked visited
  // (components/map/celebration/CelebrationDialog.jsx, whose box turns this off; 24 Nov 2026)
  showCelebrations: true,
  // The map's keyboard shortcuts (utils/map/mapShortcuts.js; 13 Dec 2026, the user's idea): single
  // keys, so a switch turns them off for anyone who presses letters by accident (WCAG 2.1.4)
  keyboardShortcuts: true,
  // The looks back at a year of travel (components/recap/YearRecapDialog.jsx; 8 Dec 2026, the
  // user's wish): last year's in January, and the year since your birthday on it
  // (utils/recap/lookBacks.js), each once a year
  showNewYearReview: true,
  showBirthdayReview: true,
  // Whether the map has offered "Where have you been?" (components/map/QuickFillDialog.jsx;
  // 22 Nov 2026): once per account. Not a switch in Settings
  countriesAsked: false,
  // Whether the map has shown its welcome (components/map/WelcomeDialog.jsx; 19 Dec 2026): once
  // per account, to someone new (utils/map/welcome.js). Not a switch in Settings
  welcomeShown: false,
  // A paying member's own: their plan's badge on the banner of every map they own, for
  // everyone who opens them (utils/plans/supporterBadge.js; 24 Nov 2026). Its switch is
  // Settings' SupporterBadgeSection, shown to the owner of a paid account only
  showSupporterBadge: true,
  // The owner's own too: a free month from them, through their invite code, for anyone signed
  // out who opens one of their share links (utils/sharing/signUpInvite.js; 10 Dec 2026, job 3).
  // Its switch is Settings' FreeMonthSection, for a map's owner
  offerFreeMonth: true,
};

// Grouped as the settings panel shows them.
// `detailed`: the Detailed map type always shows it, so its switch is locked on there.
// `wideOnly`: only drawn on wide screens (lg and up), so its switch is hidden elsewhere.
// `notOnPhones`: never drawn on phones (the `phone:` variant), so its switch isn't there.
export const MAP_SETTING_TOGGLES = [
  { key: 'showVisited', label: 'Countries you have been to', group: 'countries' },
  { key: 'showUnvisited', label: 'Countries you have not been to', group: 'countries' },
  { key: 'showAntarctica', label: 'Antarctica', group: 'countries' },
  { key: 'showMoments', label: 'Moments', group: 'countries' },
  { key: 'showGoalTag', label: 'Goal progress tag', group: 'countries' },
  { key: 'showTripCountdown', label: 'Countdown to your next trip', group: 'countries' },
  { key: 'showStrings', label: 'Strings between places visited', group: 'countries' },
  { key: 'showPlannedStrings', label: 'Strings between places planned', group: 'countries' },
  { key: 'showGrid', label: 'Latitude and longitude lines', group: 'map', detailed: true },
  { key: 'showGridLabels', label: 'Label the lines', group: 'map', detailed: true },
  { key: 'showCountryNames', label: 'Country names', group: 'map', detailed: true },
  { key: 'ownCountryNames', label: 'Country names in their own language', group: 'map' },
  { key: 'showMapKey', label: 'Map key', group: 'map', notOnPhones: true },
  { key: 'showUserBanner', label: 'Banner with your names along the top', group: 'map', wideOnly: true },
  { key: 'animatedSea', label: 'Animated sea', group: 'sky' },
  { key: 'hoverPreview', label: 'Country posters on hover', group: 'sky' },
  { key: 'showNewYearReview', label: 'Your last year of travel, at New Year', group: 'lookBack' },
  { key: 'showBirthdayReview', label: 'Your year of travel, on your birthday', group: 'lookBack' },
  { key: 'showTips', label: 'Tips when the map opens', group: 'help' },
  { key: 'showCelebrations', label: 'Celebrations for new stamps and countries', group: 'help' },
  // Phones have no keyboard (a tablet with one still has the switch)
  { key: 'keyboardShortcuts', label: 'Keyboard shortcuts', group: 'help', notOnPhones: true },
];

export const MAP_SETTING_GROUPS = [
  { id: 'countries', legend: 'Show on the map' },
  { id: 'map', legend: 'Map details' },
  // The sun and moon went on 14 Dec 2026 (the user's wish), and with them the sky
  { id: 'sky', legend: 'Sea and hover' },
  { id: 'lookBack', legend: 'Looking back' },
  { id: 'help', legend: 'Help' },
];

// The year each look back last showed (YearRecapDialog's pop-ups; whole numbers from 2026, as
// christmasAsked): New Year's the January's year, the birthday's the birthday's year
export const SHOWN_YEAR_KEYS = ['newYearReviewShown', 'birthdayReviewShown'];

/** Keeps only known keys with the right types; anything else falls back to the default. */
export function cleanMapSettings(value) {
  const input = value && typeof value === 'object' ? value : {};
  const clean = { ...DEFAULT_MAP_SETTINGS };
  if (MAP_STYLE_IDS.includes(input.style)) clean.style = input.style;
  // Black and white was a switch until 19 Nov 2026: one left on over the world map opens as
  // the Black and white style (the next save drops the switch)
  if (input.blackAndWhite === true && clean.style === 'animated') clean.style = 'mono';
  if (MAP_TYPE_IDS.includes(input.mapType)) clean.mapType = input.mapType;
  if (LANDMARK_PIN_MODE_IDS.includes(input.landmarkPins)) clean.landmarkPins = input.landmarkPins;
  if (DISTANCE_UNIT_IDS.includes(input.distanceUnit)) clean.distanceUnit = input.distanceUnit;
  for (const { key } of MAP_SETTING_TOGGLES) {
    if (typeof input[key] === 'boolean') clean[key] = input[key];
  }
  if (typeof input.countriesAsked === 'boolean') clean.countriesAsked = input.countriesAsked;
  if (typeof input.welcomeShown === 'boolean') clean.welcomeShown = input.welcomeShown;
  // The December the map last offered its Christmas style (ChristmasInviteDialog): once a season
  if (isAskedYear(input.christmasAsked)) clean.christmasAsked = input.christmasAsked;
  for (const key of SHOWN_YEAR_KEYS) if (isAskedYear(input[key])) clean[key] = input[key];
  if (typeof input.showSupporterBadge === 'boolean') clean.showSupporterBadge = input.showSupporterBadge;
  if (typeof input.offerFreeMonth === 'boolean') clean.offerFreeMonth = input.offerFreeMonth;
  return clean;
}

/** The settings this browser kept (cleaned), or the defaults: useMapSettings' first paint, and the
 * map's loading screen before the map page's code has arrived (MapLoadingScreen). */
export function keptMapSettings() {
  try {
    return cleanMapSettings(JSON.parse(getStoredItem(MAP_SETTINGS_STORAGE_KEY) || 'null'));
  } catch {
    return cleanMapSettings(null);
  }
}
