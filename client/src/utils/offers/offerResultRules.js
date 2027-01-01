// How often travel offer cards are seen, and what they did: the server's rules
// (server/src/utils/offerResults.js), copied for the admin's results page, and
// compared with the server's by tests/unit/utils/offers/offerResultRules.test.js: change both
// together. Pure.
import { OFFER_PLACEMENTS } from './offerRules';
import { DAY_MS } from '../functions/time.js';
import { parseDay, toDateOnly } from '../functions/dates.js';

/** A report of views: at most this many cards, each seen at most this many times. */
export const OFFER_SEEN_MAX_ITEMS = 50;
export const OFFER_SEEN_MAX_COUNT = 20;

/** The admin's results: 30 days unless asked, and never more than this many days at once. */
export const RESULTS_DEFAULT_DAYS = 30;
export const RESULTS_MAX_DAYS = 400;

// Search engines, link previews, page checkers and headless browsers render pages too: their
// "views" are no one's
const ROBOT_AGENT = /bot|crawl|spider|slurp|headless|lighthouse|facebookexternalhit|embedly|pingdom|uptime/i;

/** Whether a User-Agent is a robot's (or missing, as no browser sends none): its views aren't counted. */
export const isRobotAgent = (userAgent) => !userAgent || ROBOT_AGENT.test(userAgent);

/** Every day from `from` to `to`, both counted ("YYYY-MM-DD"). */
export function daysFrom(from, to) {
  const days = [];
  for (let t = parseDay(from), end = parseDay(to); t <= end; t += DAY_MS) days.push(toDateOnly(t));
  return days;
}

