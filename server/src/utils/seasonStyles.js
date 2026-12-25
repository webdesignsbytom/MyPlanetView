// Seasonal map styles (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish: a
// Christmas map, every country snow and the places been to wrapped in Christmas paper). A map's
// owner or a co-owner chooses one while its season runs, and the map shows it to everyone who
// opens it until the season's last day; then it's in its own style again (`TravelMap.style`),
// and dresses up the next year only if chosen again. Pure, so tested on its own
// (tests/seasonStyles.test.js); the client copies the rules (utils/map/seasonStyles.js).
import { HOUR_MS } from './time.js';
import { parseDay, toDateOnly } from './dates.js';

/** The seasonal styles, checked in code as the map styles are. */
export const SEASON_STYLES = Object.freeze(['christmas']);

export const isSeasonStyle = (value) => SEASON_STYLES.includes(value);

// The Christmas season: the whole of December and January (the user's decision)
const SEASON_MONTHS = Object.freeze([12, 1]);

// Someone's own day can be up to 14 hours either side of the server's (UTC): the season starts
// and ends by whichever of those days is in it, so nobody is told it's over (or not begun) on
// their own 1 December or 31 January
const SLACK_MS = 14 * HOUR_MS;

/** The season's last day ("YYYY-01-31") for a moment in it, or null when it isn't one. */
function seasonEndOn(date) {
  const month = date.getUTCMonth() + 1;
  if (!SEASON_MONTHS.includes(month)) return null;
  const year = date.getUTCFullYear() + (month === 12 ? 1 : 0);
  return `${year}-01-31`;
}

/**
 * The last day ("YYYY-MM-DD") of the season running at `now` (somewhere in the world), or null
 * when it isn't the season: a style chosen now is shown until then.
 */
export function seasonEndFor(now = new Date()) {
  const at = now.getTime();
  return seasonEndOn(now) ?? seasonEndOn(new Date(at + SLACK_MS)) ?? seasonEndOn(new Date(at - SLACK_MS));
}

/**
 * A map's seasonal style as its reply carries it: `{ seasonStyle, seasonStyleUntil }` while the
 * season it was chosen for lasts somewhere in the world (the client hides it once the viewer's
 * own day is past `seasonStyleUntil`), else both null.
 */
export function seasonStyleView({ seasonStyle, seasonStyleUntil }, now = new Date()) {
  if (!isSeasonStyle(seasonStyle) || !(seasonStyleUntil instanceof Date)) return { seasonStyle: null, seasonStyleUntil: null };
  const until = toDateOnly(seasonStyleUntil);
  if (until < toDateOnly(new Date(now.getTime() - SLACK_MS))) return { seasonStyle: null, seasonStyleUntil: null };
  return { seasonStyle, seasonStyleUntil: until };
}

/**
 * The seasonal style fields of a map's PATCH body: `seasonStyle` (one of SEASON_STYLES, only
 * while its season runs, or null to end it), and `christmasSwapped` (a boolean). A `style`
 * chosen without a `seasonStyle` ends the seasonal one, as choosing a style means showing it.
 * -> { data } (the columns to write, maybe none) or { error } (an EVENT_MESSAGES key).
 */
export function parseSeasonStyle(body, now = new Date()) {
  const input = body && typeof body === 'object' ? body : {};
  const data = {};
  if (input.seasonStyle !== undefined) {
    if (input.seasonStyle === null) Object.assign(data, { seasonStyle: null, seasonStyleUntil: null });
    else if (!isSeasonStyle(input.seasonStyle)) return { error: 'invalidSeasonStyle' };
    else {
      const until = seasonEndFor(now);
      if (!until) return { error: 'notInSeason' };
      Object.assign(data, { seasonStyle: input.seasonStyle, seasonStyleUntil: new Date(parseDay(until)) });
    }
  } else if (input.style !== undefined) {
    Object.assign(data, { seasonStyle: null, seasonStyleUntil: null });
  }
  if (input.christmasSwapped !== undefined) {
    if (typeof input.christmasSwapped !== 'boolean') return { error: 'invalidChristmasSwapped' };
    data.christmasSwapped = input.christmasSwapped;
  }
  return { data };
}

/**
 * The year whose December the "Try the Christmas map" pop-up belongs to (the map setting
 * `christmasAsked`, so it shows once a season): any year from 2026 on, as a whole number.
 */
export const isAskedYear = (value) => Number.isInteger(value) && value >= 2026 && value <= 9999;
