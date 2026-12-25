// The community counts the public pages show (docs/API.md "Community counts"): counted, then
// kept an hour by each server instance, so the home and Pricing pages never count on every
// visit. The rule for what's shown is utils/communityCounts.js; the query domain/community.js.
import { COMMUNITY_KEPT_MINUTES, shownCount } from '../utils/communityCounts.js';
import { countCountriesColouredIn } from '../domain/community.js';
import { MINUTE_MS } from '../utils/time.js';

const KEPT_MS = COMMUNITY_KEPT_MINUTES * MINUTE_MS;
let kept = null;

/** `{ countriesColouredIn }` as the pages show it (null below the minimum), counted at most once an hour. */
export async function communityCounts(now = new Date()) {
  if (kept && now.getTime() - kept.at < KEPT_MS) return kept.counts;
  const counts = { countriesColouredIn: shownCount(await countCountriesColouredIn()) };
  // Kept only once counted: a failure is never kept
  kept = { counts, at: now.getTime() };
  return counts;
}

/** Count afresh next time (the tests). */
export const forgetCommunityCounts = () => {
  kept = null;
};
