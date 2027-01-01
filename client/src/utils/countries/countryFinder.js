// Finding a guide on /travel and its continents' pages (3 Dec 2026, the user's wish: a search, a pick by the first
// letter, and the countries good to visit now). Pure: the page and its tests share it.
import { MONTH_NAMES } from './countryContent.js';

export const ALPHABET = Object.freeze('ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split(''));

// When to go: any month, best or good this month, or best this month. Nearly every guide rates
// most months good (212 of 226 in January), so "at their best" is the one that narrows it.
export const WHEN_CHOICES = Object.freeze(['any', 'good', 'best']);

/** Text to match on: no accents or apostrophes, lower case, any other mark a space ("Côte d’Ivoire" → "cote divoire"). */
export const foldText = (text = '') =>
  String(text)
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/['’]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();

/** A name's first letter, A–Z ("Åland" is A), or '' when it has none. */
export const firstLetter = (name) => {
  const first = foldText(name).charAt(0).toUpperCase();
  return ALPHABET.includes(first) ? first : '';
};

/**
 * Whether a guide's twelve ratings suit `when` in `month` (0–11): 'good' takes best or good,
 * 'best' only best. Anything goes while the month isn't known (the page's first render).
 */
export function suitsMonth(months, month, when) {
  if (when === 'any' || month === null || month === undefined) return true;
  const rating = months?.[month];
  return when === 'best' ? rating === 'best' : rating === 'best' || rating === 'good';
}

/**
 * The guides (`{ name, months }`, in the order given) whose name has `query` in it, starts
 * with `letter` ('' for any) and suits `when` in `month`.
 */
export function findCountries(pages, { query = '', letter = '', when = 'any', month = null } = {}) {
  const wanted = foldText(query);
  return pages.filter(
    (page) =>
      (!wanted || foldText(page.name).includes(wanted)) && (!letter || firstLetter(page.name) === letter) && suitsMonth(page.months, month, when),
  );
}

/** The letters at least one of `pages` starts with. */
export const lettersIn = (pages) => new Set(pages.map((page) => firstLetter(page.name)).filter(Boolean));

/** A choice's words: "Any month", "Good to visit in December", "At their best in December" ("this month" until it's known). */
export function whenLabel(when, month) {
  const inMonth = month === null || month === undefined ? 'this month' : `in ${MONTH_NAMES[month]}`;
  if (when === 'good') return `Good to visit ${inMonth}`;
  if (when === 'best') return `At their best ${inMonth}`;
  return 'Any month';
}

/** How many show: "Showing all 226 countries", "Showing 14 of 226 countries", "No country matches". */
export function shownWords(shown, total) {
  if (!shown) return 'No country matches';
  if (shown === total) return total === 1 ? 'Showing 1 country' : `Showing all ${total} countries`;
  return `Showing ${shown} of ${total} countries`;
}

/** Before a filter on /travel, where none is listed yet: "226 countries to find". */
export function toFindWords(total) {
  return total === 1 ? '1 country to find' : `${total} countries to find`;
}
