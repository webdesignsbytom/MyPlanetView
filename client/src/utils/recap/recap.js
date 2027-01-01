// "Your year in travel" (docs/API.md "Year in travel"; 21 Nov 2026, the user's wish, from the
// business review: a December recap made to share, as Polarsteps' Unpacked is): which year
// to show, which slides a recap gets, its share card, and the session's recaps. A recap is a
// calendar year's, or the year since a birthday's (8 Dec 2026: `year` null, its days `from` and
// `to`; utils/recap/lookBacks.js).
import { getRangeRecap, getYearRecap } from '@/api/travelApi';
import { recapStats } from './recapStats';
import { tripDates } from '@/utils/shareCard/cardOptions';
import { countryName } from '@/utils/map/countries';
import { isSpecialPlace } from '@/utils/map/specialPlaces';
import { yoursOr } from '@/utils/map/mapOwnerWords';

/** The year to show: last year in January, this year otherwise. */
export const recapYearFor = (now = new Date()) => (now.getMonth() === 0 ? now.getFullYear() - 1 : now.getFullYear());

/** December and January: the map offers the year's recap with a tag (RecapTag). */
export const isRecapSeason = (now = new Date()) => now.getMonth() === 11 || now.getMonth() === 0;

/** Whether a year has anything to show (as the server's recapHasAnything). */
export const recapHasAnything = (recap) =>
  Boolean(recap && (recap.places.length || recap.photos || recap.videos || recap.trips.length || recap.moments));

const word = (n, one, many) => (n === 1 ? one : many);

/**
 * The map's tag's stamp and line (RecapTag; 22 Dec 2026, the user's pick of the design lab's
 * passport-page tag): an entry stamp for the year's first new country, else the country of its
 * first stamped landmark or its most photographed one, with the year where the date goes (null with
 * none of them); and the year's new stamps (its new countries' and its landmarks') and photos, in
 * words ('' with neither).
 */
export function recapTagParts(recap, year) {
  const code = recap?.newCountries?.[0] ?? recap?.stamps?.landmarks?.[0]?.countryCode ?? recap?.topCountries?.[0]?.countryCode ?? null;
  const stamps = (recap?.newCountries?.length ?? 0) + (recap?.stamps?.count ?? 0);
  const photos = recap?.photos ?? 0;
  const words = [
    stamps ? `${stamps.toLocaleString('en-GB')} new ${word(stamps, 'stamp', 'stamps')}` : null,
    photos ? `${photos.toLocaleString('en-GB')} ${word(photos, 'photo', 'photos')}` : null,
  ]
    .filter(Boolean)
    .join(', ');
  return { stamp: code ? { code, foot: String(year) } : null, words };
}

/** The slides, in order: only those with something to show, the share card last. */
export function recapSlides(recap, { advert = false } = {}) {
  if (!recapHasAnything(recap)) return [];
  const slides = ['cover'];
  if (recap.places.length) slides.push('places');
  if (recap.photos || recap.videos) slides.push('photos');
  if (recap.stamps?.count) slides.push('stamps');
  if (recap.trips.length || recap.moments) slides.push('trips');
  // The year in numbers (22 Dec 2026, the user's wish), when there are two or more to show
  if (recapStats(recap).length > 1) slides.push('stats');
  // Our advert, a slide of its own just before the share card, where the map shows them
  // (`advert`; docs/adverts/PLACEMENTS.md, 29 Dec 2026, the user: "i agree with 3")
  if (advert) slides.push('advert');
  slides.push('share');
  return slides;
}

// Our advert is a slide to move through but not one of the year's own, so it has no number and
// isn't counted: the cover's "Coming up" and each slide's "n of N" run with no gap (2 Jan 2027, the
// browser test run's finding 28: 2026's list went 2, 3, 4, 6, the advert taking 5)
const ownSlides = (slides) => slides.filter((kind) => kind !== 'advert');

/** The slide at `index`'s number among the year's own (the cover 1), or null for our advert. */
export const recapSlideNumber = (slides, index) => (slides[index] === undefined || slides[index] === 'advert' ? null : ownSlides(slides.slice(0, index + 1)).length);

/** How many of the year's own slides there are, our advert left out. */
export const recapSlideCount = (slides) => ownSlides(slides).length;

/**
 * The year's share card (drawShareCard's options): its places coloured in (in `design`'s
 * colours: the design the map is shown in, or null), three numbers. `closeUp` (24 Nov 2026,
 * the user's wish: "offer both on the year card"): the places close up instead of the whole
 * world (a one-country year on that country's own map, neighbours cropped round them). The year
 * since a birthday is the year at `age` (8 Dec 2026: "My year at 34"). `whose` (utils/map/mapOwnerWords.js):
 * a viewer's card is the owner's year, "Riley’s year in travel" (2 Jan 2027, the browser test run's
 * finding 38); null, the map's own people's "My".
 */
// What the year cover's designs draw (ticketCards.js; 22 Dec 2026): the year big with "My year in
// travel" under it, its trips (each with its month, days and countries) and its countries (each
// with the month first reached that year, the server's `firstReached`, and whether it was new)
const firstMonthOf = (on) => (on ? Number(String(on).slice(5, 7)) - 1 : null);
function recapTicket(recap, { ofYear, age, mine }) {
  const reached = new Map((recap.firstReached || []).map((row) => [row.countryCode, row.on]));
  const fresh = new Set(recap.newCountries || []);
  const counted = (recap.places || []).filter((code) => !isSpecialPlace(code) && countryName(code));
  return {
    title: ofYear ? String(recap.year) : `My year at ${age}`,
    tagline: ofYear ? `${mine} year in travel` : '',
    trips: (recap.trips || []).map((trip) => ({
      title: trip.title,
      month: firstMonthOf(trip.startDate) ?? firstMonthOf(reached.get(trip.countryCodes?.[0])),
      dates: tripDates(trip.startDate, trip.endDate),
      places: (trip.countryCodes || []).map((code) => countryName(code)).filter(Boolean),
    })),
    countries: counted.map((code) => ({ code, name: countryName(code), month: firstMonthOf(reached.get(code)), isNew: fresh.has(code) })),
  };
}

export function recapCardOptions(recap, map, design = null, { closeUp = false, age = null, whose = null } = {}) {
  const mine = whose === null || whose === undefined ? 'My' : yoursOr(whose);
  const stats = [{ value: recap.countries, label: word(recap.countries, 'country', 'countries') }];
  if (recap.newCountries.length) stats.push({ value: recap.newCountries.length, label: word(recap.newCountries.length, 'new country', 'new countries') });
  if (recap.photos) stats.push({ value: recap.photos, label: word(recap.photos, 'photo', 'photos') });
  if (stats.length < 3 && recap.stamps?.count) stats.push({ value: recap.stamps.count, label: word(recap.stamps.count, 'landmark', 'landmarks') });
  if (stats.length < 3 && recap.trips.length) stats.push({ value: recap.trips.length, label: word(recap.trips.length, 'trip', 'trips') });
  const countries = `${recap.countries} ${word(recap.countries, 'country', 'countries')}`;
  const ofYear = recap.year !== null && recap.year !== undefined;
  return {
    kind: 'year',
    ticket: recapTicket(recap, { ofYear, age, mine }),
    kicker: map.name,
    title: ofYear ? `${recap.year} in travel` : `My year at ${age}`,
    highlight: recap.places,
    stats: stats.slice(0, 3),
    splitUk: Boolean(map.splitUk),
    colours: design?.countries ?? null,
    mapView: closeUp ? 'fit' : 'world',
    fileName: `my-planet-view-${ofYear ? recap.year : `at-${age}`}.png`,
    shareText: ofYear ? `${mine} ${recap.year} in travel: ${countries}.` : `My year of travel at ${age}: ${countries}.`,
  };
}

// The session's recaps, one request each (the tag, the dialog and the pop-ups share them)
const recaps = new Map();
function remembered(key, load) {
  if (!recaps.has(key)) {
    recaps.set(
      key,
      load().then(
        ({ recap }) => recap,
        (err) => {
          recaps.delete(key);
          throw err;
        },
      ),
    );
  }
  return recaps.get(key);
}
export const loadYearRecap = (mapId, year) => remembered(`${mapId}:${year}`, () => getYearRecap(mapId, year));

/** The recap between two days (`to` not included: the year since a birthday). */
export const loadRangeRecap = (mapId, from, to) => remembered(`${mapId}:${from}:${to}`, () => getRangeRecap(mapId, { from, to }));
