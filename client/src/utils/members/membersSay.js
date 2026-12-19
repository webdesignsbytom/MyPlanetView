// What members say and the community count (docs/JOBS.md job 15; docs/API.md "Community counts"):
// the checks on utils/data/membersSayData.js's entries, and the words the Pricing and home pages
// show. Dates are fixed days, written in UTC, so the build and the browser draw the same words.
import { CompanyName } from '../constants/constants.js';
import { PLANS, isPlanId } from '../constants/plans.js';

export const QUOTE_MAX_CHARS = 280;
export const REVIEW_MAX_CHARS = 600;
// A first name, a town: short lines under the words
export const NAME_MAX_CHARS = 40;

const DAY = /^\d{4}-\d{2}-\d{2}$/;
const isDay = (value) => typeof value === 'string' && DAY.test(value) && !Number.isNaN(Date.parse(`${value}T00:00:00Z`));
const isText = (value, max) => typeof value === 'string' && value.trim().length > 0 && value.length <= max && value === value.trim();
const isHttps = (value) => {
  try {
    return new URL(value).protocol === 'https:';
  } catch {
    return false;
  }
};

/** What's wrong with a quote, in words (none: an empty list). */
export function quoteProblems(quote) {
  const problems = [];
  if (!isText(quote?.words, QUOTE_MAX_CHARS)) problems.push(`its words (1 to ${QUOTE_MAX_CHARS} characters, no spaces round them)`);
  if (!isText(quote?.name, NAME_MAX_CHARS) || /\s/.test(quote.name)) problems.push('a first name');
  if (!isText(quote?.from, NAME_MAX_CHARS)) problems.push('where they’re from');
  if (!isPlanId(quote?.plan)) problems.push('their plan (FREE, REGULAR or PREMIUM)');
  if (typeof quote?.agreed !== 'string' || !DAY.test(quote.agreed.slice(0, 10)) || quote.agreed.trim().length < 12) {
    problems.push('the day and the way they said yes ("2027-01-12, by email")');
  }
  if (quote?.home !== undefined && quote.home !== true) problems.push('`home` only as true');
  return problems;
}

/** What's wrong with a review, in words. */
export function reviewProblems(review) {
  const problems = [];
  if (!Number.isInteger(review?.rating) || review.rating < 1 || review.rating > 5) problems.push('its stars (1 to 5)');
  if (!isText(review?.words, REVIEW_MAX_CHARS)) problems.push(`its words (1 to ${REVIEW_MAX_CHARS} characters)`);
  if (!isText(review?.name, NAME_MAX_CHARS)) problems.push('the name it’s posted under');
  if (!isDay(review?.date)) problems.push('the day it was posted (YYYY-MM-DD)');
  if (!isText(review?.site, NAME_MAX_CHARS)) problems.push('the site it’s on');
  if (!isHttps(review?.url)) problems.push('its https link');
  return problems;
}

/** What's wrong with the review site, in words. */
export function reviewSiteProblems(site) {
  const problems = [];
  if (!isText(site?.name, NAME_MAX_CHARS)) problems.push('its name');
  if (!isHttps(site?.url)) problems.push('its https link');
  if (typeof site?.rating !== 'number' || site.rating < 0 || site.rating > 5 || Math.round(site.rating * 10) !== site.rating * 10) {
    problems.push('its rating (0 to 5, one decimal)');
  }
  if (!Number.isInteger(site?.count) || site.count < 1) problems.push('how many reviews');
  if (!isDay(site?.checked)) problems.push('the day it was checked (YYYY-MM-DD)');
  return problems;
}

/** Every problem in the data file, each saying which entry: [] when all's well. */
export function memberWordsProblems({ quotes = [], reviews = [], site = null } = {}) {
  const problems = [];
  quotes.forEach((quote, i) => quoteProblems(quote).forEach((p) => problems.push(`Quote ${i + 1}: ${p}`)));
  reviews.forEach((review, i) => reviewProblems(review).forEach((p) => problems.push(`Review ${i + 1}: ${p}`)));
  if (site !== null) reviewSiteProblems(site).forEach((p) => problems.push(`The review site: ${p}`));
  if (quotes.filter((quote) => quote?.home).length > 1) problems.push('Only one quote is the home page’s');
  return problems;
}

/** The quote the home page shows: the one marked `home`, else the first, else null. */
export const homeQuote = (quotes = []) => quotes.find((quote) => quote.home) ?? quotes[0] ?? null;

/** Who said a quote: "Sam from Manchester". */
export const quoteWho = (quote) => `${quote.name} from ${quote.from}`;

/** Their plan: "First Class member". */
export const quotePlanWords = (quote) => `${PLANS[quote.plan].name} member`;

/** Under a quote: "Sam from Manchester, First Class member". */
export const quoteByline = (quote) => `${quoteWho(quote)}, ${quotePlanWords(quote)}`;

const dayWords = (day, options) => new Date(`${day}T00:00:00Z`).toLocaleDateString('en-GB', { timeZone: 'UTC', ...options });

/** "5 out of 5 stars" */
export const starWords = (rating) => `${rating} out of 5 stars`;

/** Under a review: "Jo on Trustpilot, 3 February 2027". */
export const reviewByline = (review) => `${review.name} on ${review.site}, ${dayWords(review.date, { day: 'numeric', month: 'long', year: 'numeric' })}`;

/** "Rated 4.8 out of 5 from 120 reviews on Trustpilot (March 2027)". */
export const reviewSiteLine = (site) =>
  `Rated ${site.rating.toFixed(1)} out of 5 from ${site.count.toLocaleString('en-GB')} ${site.count === 1 ? 'review' : 'reviews'} on ${site.name} (${dayWords(site.checked, { month: 'long', year: 'numeric' })})`;

/** "48,210 countries coloured in on My Planet View" */
export const colouredInText = (count) => `${count.toLocaleString('en-GB')} countries coloured in on ${CompanyName}`;
