// Vs mode's words (26 Nov 2026; docs/API.md "Vs mode"): what each category is called, how its
// numbers read, the medals and places, and the join link.
import { MAP_PAGE_URL, mapPath, vsJoinPath } from '@/utils/constants/routes';

export const VS_CATEGORY_LABELS = Object.freeze({
  countries: 'Countries',
  unCountries: 'UN countries',
  continents: 'Continents',
  landmarks: 'Landmarks stamped',
  worldHeritage: 'World Heritage Sites',
  oneShots: 'Life’s One Shots',
  badges: 'Badges',
  flights: 'Flights',
  daysAway: 'Days away',
  distanceKm: 'Distance travelled',
});

export const MEDAL_LABELS = Object.freeze({ gold: 'Gold', silver: 'Silver', bronze: 'Bronze' });

/** A category's label ("Landmarks stamped"); a category the client doesn't know reads as its key. */
export const categoryLabel = (category) => VS_CATEGORY_LABELS[category] || category;

/** A number as it reads: "1,234", "12,345 km"; a dash for someone not counted. */
export function valueWords(category, value) {
  if (value === null || value === undefined) return '–';
  const n = Number(value).toLocaleString('en-GB');
  return category === 'distanceKm' ? `${n} km` : n;
}

/** "1st", "2nd", "3rd", "4th", "11th", "21st". */
export function placeWords(place) {
  if (!place) return '';
  const tens = place % 100;
  const suffix = tens >= 11 && tens <= 13 ? 'th' : { 1: 'st', 2: 'nd', 3: 'rd' }[place % 10] || 'th';
  return `${place}${suffix}`;
}

/** "2 gold, 1 silver", or "No medals yet". */
export function medalsWords({ gold = 0, silver = 0, bronze = 0 }) {
  const parts = [gold ? `${gold} gold` : '', silver ? `${silver} silver` : '', bronze ? `${bronze} bronze` : ''].filter(Boolean);
  return parts.length ? parts.join(', ') : 'No medals yet';
}

/** The comparison's join link on this site (wherever it's running). */
export const vsJoinLink = (origin, code) => `${origin}${vsJoinPath(code)}`;

/** The page's top (components/vs/VsHero.jsx): its kicker as before, and the title card's subtitle as two lines. */
// The Vs page's start form, on the site's boarding pass (components/vs/VsCreateCard.jsx; 21 Dec 2026,
// the user's wish: "this page needs its containers updated as well to match the style"), as the
// challenges page's
export const VS_START = Object.freeze({
  kicker: 'Vs mode',
  title: 'Start a comparison',
  subtitle: 'Compare everything with up to 7 friends: countries, landmarks, badges, flights and more, with gold, silver and bronze in each. Everyone sees names and numbers, never a map or photos.',
  route: { from: 'You', to: 'Your friends' },
  stub: ['Vs mode', 'Class: Contender', 'Gate: The world'],
  stamp: ['Gold', 'Silver', 'Bronze'],
});

// The starter's changes on a comparison's page (components/vs/VsSettingsCard.jsx; 21 Dec 2026, the
// user's wish: "now this page need style updates"): the boarding pass, as a challenge's "Edit the
// challenge" (the user's word for it there)
export const EDIT_VS = Object.freeze({
  kicker: 'Vs mode',
  title: 'Edit the comparison',
  subtitle: 'Its title, which everyone in it sees. Deleting it takes everyone out with it; nobody’s map changes.',
  stub: ['Vs mode', 'Class: Starter', 'Gate: The world'],
  stamp: ['Head to', 'head'],
});

// A comparison's page (components/vs/VsDetail.jsx; 21 Dec 2026): its top's kicker and each part's
export const VS_GROUP_WORDS = Object.freeze({
  kicker: 'My Planet View · Vs mode',
  opening: 'Opening the comparison…',
  medals: { kicker: 'Who’s ahead', title: 'Medal table' },
  compare: { kicker: 'Category by category' },
  badges: { kicker: 'Who has what', title: 'Badges' },
});

// "Your comparisons" while you're in none (components/vs/VsEmptyTicket.jsx): a ticket left blank
export const NO_VS = Object.freeze({
  kicker: 'Next match',
  title: 'Your first comparison goes here',
  text: 'None yet. Start one below and send your friends the link, or open a link a friend sent you.',
  stamp: 'Head to head',
  blanks: ['People', 'Started by', 'Your map'],
  start: 'Start a comparison',
});

export const VS_HERO_WORDS = Object.freeze({
  kicker: 'My Planet View · Friends',
  title: 'Vs mode',
  lines: ['Everything compared with up to seven friends, with gold, silver and bronze for the top three.', 'They see names and numbers, never your map.'],
});

/**
 * Vs mode's closing banner back to the map (components/vs/VsBackToMap.jsx; 21 Dec 2026, the user's
 * wish: "need the back to map page cta at the bottom of this page"), as every page's: on a
 * comparison's page to the map that counts for you there (`myMap`, `{ id, name }`), else, and on
 * Vs mode's own page, to your map (/map). A link's description is where it goes: AppLink names it
 * "Go to <description>".
 */
export function vsBackToMapWords(myMap = null) {
  if (myMap?.id) {
    const mapName = myMap.name || 'the map';
    return {
      title: 'Back to the map',
      text: `Your numbers here come from ${mapName}. Add a trip or a country and watch them climb.`,
      link: { to: mapPath(myMap.id), label: 'Back to the map', description: mapName },
    };
  }
  return {
    title: 'Back to your map',
    text: 'Every number here comes from the travels on your map. Add a trip or a country and watch them climb.',
    link: { to: MAP_PAGE_URL, label: 'Open your map', description: 'your My Planet View map' },
  };
}
