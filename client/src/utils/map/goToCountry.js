// "Go to a country" (the map's / key; 13 Dec 2026, the user's idea of Ctrl + a country's code, made
// a box a code or a name is typed into, as browsers never let a page have Ctrl+T, Ctrl+N or
// Ctrl+W). Pure.
import { REGION_PLACES, SPECIAL_PLACES, countriesOnMap } from './countries.js';
import { UK, UK_NATION_CODES } from './ukNations.js';
import { COUNTRY_ALIASES, plainWords } from './placeSearch.js';

const placeLists = new Map();

/**
 * The places the box can open on a map, as its country list has them: the countries (on a map
 * that splits the UK, its four nations in the UK's place), then the special places, then the
 * regions.
 */
export function goToPlaces(splitUk) {
  const key = Boolean(splitUk);
  if (!placeLists.has(key)) {
    const places = [...countriesOnMap(key), ...SPECIAL_PLACES, ...REGION_PLACES];
    placeLists.set(key, { places, codes: new Set(places.map((place) => place.code)), words: places.map((place) => plainWords(place.name)) });
  }
  return placeLists.get(key).places;
}

// A code on this map: the UK on a map split into its nations is those four
function codesOnMap(code, codes) {
  if (codes.has(code)) return [code];
  if (code === UK) return UK_NATION_CODES.filter((nation) => codes.has(nation));
  return [];
}

/**
 * The places to offer for what's typed, best first: a two-letter code typed (FR), a name typed in
 * full, then another name for it (USA, Holland), then names starting with it, then a word in them
 * starting with it, then the rest containing it. `max` at most.
 */
export function matchPlaces(text, splitUk, max = 8) {
  const typed = plainWords(text);
  if (!typed) return [];
  goToPlaces(splitUk);
  const { places, codes, words } = placeLists.get(Boolean(splitUk));
  const ranked = [];
  const code = typed.replace(/ /g, '').toUpperCase();
  if (/^[A-Z]{2}$/.test(code)) for (const found of codesOnMap(code, codes)) ranked.push([0, found]);
  let named = false;
  places.forEach((place, i) => {
    const name = words[i];
    if (name === typed) {
      named = true;
      ranked.push([0, place.code]);
    } else if (name.startsWith(typed)) ranked.push([2, place.code]);
    else if (name.includes(` ${typed}`)) ranked.push([3, place.code]);
    else if (name.includes(typed)) ranked.push([4, place.code]);
  });
  // "Scotland" on a map with Scotland is Scotland; on a map with the UK as one place, the UK
  const alias = COUNTRY_ALIASES[typed];
  if (alias && !named) for (const found of codesOnMap(alias, codes)) ranked.push([1, found]);
  const seen = new Set();
  return ranked
    .sort((a, b) => a[0] - b[0])
    .map(([, found]) => found)
    .filter((found) => !seen.has(found) && seen.add(found))
    .slice(0, max);
}

/** The place Enter opens for what's typed: the best match, or null. */
export const findPlace = (text, splitUk) => matchPlaces(text, splitUk, 1)[0] ?? null;
