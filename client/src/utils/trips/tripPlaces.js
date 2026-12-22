// Where a trip went, for its page's top under the title (21 Dec 2026, the user's wish: "add the
// country/s and contenent/s to the hero below the title"): its stops' places, each once in the
// order of the stops (a UK nation, a region or a special place by its own name, as the map draws
// it), and their continents, each once in the same order (a pole with none adds none).
import { CONTINENT_LABELS, COUNTRY_BY_CODE, countryName } from '@/utils/map/countries';
import { listNames } from '@/utils/moments/peopleMet';

/** The trip's places: `{ codes, places: [names], continents: [names] }`, from its `stops`. */
export function tripPlaces(stops = []) {
  const codes = [...new Set(stops.map((stop) => stop.countryCode).filter(Boolean))];
  const continents = [...new Set(codes.map((code) => COUNTRY_BY_CODE[code]?.continent).filter(Boolean))];
  return {
    codes,
    places: codes.map(countryName),
    continents: continents.map((continent) => CONTINENT_LABELS[continent] || continent),
  };
}

/** Its words: "Peru", "France, Italy and Spain"; the continents' the same. Null with no stops. */
export function tripPlacesWords(stops = []) {
  const { places, continents } = tripPlaces(stops);
  if (!places.length) return null;
  return { places: listNames(places), continents: continents.length ? listNames(continents) : null };
}
