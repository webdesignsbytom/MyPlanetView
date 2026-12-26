// The continents of the travel guides (26 Dec 2026, the user's wish: /travel shows a card per
// continent, each continent has its page, /travel/<continent>, and each guide lives under its
// continent's): each continent's address word, from the map's own continents
// (utils/map/countries.js, where Russia is Europe's and Turkey Asia's). Free of the @ alias: the
// build's scripts import it.
import { COUNTRY_BY_CODE, CONTINENT_LABELS } from '../map/countries.js';

/** The map's continent → its address word. */
export const CONTINENT_SLUGS = Object.freeze({
  AFRICA: 'africa',
  ANTARCTICA: 'antarctica',
  ASIA: 'asia',
  EUROPE: 'europe',
  NORTH_AMERICA: 'north-america',
  OCEANIA: 'oceania',
  SOUTH_AMERICA: 'south-america',
});

/** An address word → the continent's name ("north-america" → "North America"). */
export const CONTINENT_NAME_BY_SLUG = Object.freeze(
  Object.fromEntries(Object.entries(CONTINENT_SLUGS).map(([continent, slug]) => [slug, CONTINENT_LABELS[continent]])),
);

/** A country's continent's address word ("FR" → "europe"); throws for a code with no continent, as every guide must have one. */
export function continentSlugOf(code) {
  const slug = CONTINENT_SLUGS[COUNTRY_BY_CODE[code]?.continent];
  if (!slug) throw new Error(`${code} has no continent on the map (utils/map/countries.js)`);
  return slug;
}
