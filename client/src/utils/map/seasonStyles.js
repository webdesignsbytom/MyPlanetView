// Seasonal map styles (docs/API.md "Seasonal map styles"; 3 Dec 2026, the user's wish: a
// Christmas map, every country fluffy snow and the places visited or lived in wrapped in
// Christmas paper, with a switch that wraps the places not been to instead). The server's rules
// (server/src/utils/seasonStyles.js), by the viewer's own day: the owner or a co-owner chooses one
// in its season (the whole of December and January), the map shows it to everyone until the
// season's last day (`seasonStyleUntil`), then its own style again; the next year only if chosen
// again. In December the map offers it once a season (ChristmasInviteDialog).

/** The seasonal styles, as the server's SEASON_STYLES. */
export const SEASON_STYLE_IDS = Object.freeze(['christmas']);
export const CHRISTMAS_STYLE = 'christmas';

// The whole of December and January (the user's decision, 3 Dec 2026)
const SEASON_MONTHS = Object.freeze([12, 1]);

/** The viewer's own day as "YYYY-MM-DD" (the map page is drawn in the browser alone, never at build). */
export const localDay = (date = new Date()) =>
  `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;

const monthOf = (day) => Number(String(day).slice(5, 7));
const yearOf = (day) => Number(String(day).slice(0, 4));

/** Is a day ("YYYY-MM-DD", the viewer's own) in the Christmas season? */
export const isChristmasSeason = (day) => SEASON_MONTHS.includes(monthOf(day));

/** The season's last day ("YYYY-01-31") for a day in it, else null: a style chosen then lasts till it. */
export function seasonEndFor(day) {
  if (!isChristmasSeason(day)) return null;
  return `${yearOf(day) + (monthOf(day) === 12 ? 1 : 0)}-01-31`;
}

/**
 * The seasonal style a map shows on the viewer's day: its `seasonStyle` while that day is in the
 * season and no later than `seasonStyleUntil`, else null (its own style shows).
 */
export function seasonStyleOf(map, day) {
  const id = map?.seasonStyle;
  if (!SEASON_STYLE_IDS.includes(id) || typeof map?.seasonStyleUntil !== 'string') return null;
  if (!isChristmasSeason(day) || day > map.seasonStyleUntil) return null;
  return id;
}

/** The map setting's year, as the server takes it: a whole year from 2026. */
export const isAskedYear = (value) => Number.isInteger(value) && value >= 2026 && value <= 9999;

/**
 * The December the "Try the Christmas map" pop-up belongs to: the year, on a day in December,
 * else null (never in January: the season is nearly over). The map setting `christmasAsked`
 * keeps the last one shown, so it shows once a season; never before 2026, a year the setting
 * can't keep (it would ask on every visit).
 */
export function christmasInviteYear(day) {
  const year = yearOf(day);
  return monthOf(day) === 12 && isAskedYear(year) ? year : null;
}

/**
 * Which places the Christmas map wraps in paper (the map page's data-christmas, index.css): the
 * ones been to, or with the map switched round (`christmasSwapped`), the ones not been to.
 */
export const christmasWrap = (map) => (map?.christmasSwapped ? 'unvisited' : 'visited');
