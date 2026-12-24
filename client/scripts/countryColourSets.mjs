// The World map's country colours as whole sets that can be swapped (23 Dec 2026, the user's
// wish: the promo photos wear "promo", and "classic" comes back after them). A set is its seven
// colours (--map-visit-1 … 7 in src/styles/index.css, copied by the share card's
// SHARE_CARD_COLOURS), the countries' borders (--map-land-edge) and the colour number of each
// country the sets give a different one (COUNTRY_COLOUR in src/utils/map/countryStyle.js).
// Wear one with: node scripts/swap-country-colours.mjs classic|promo
//
// classic: the old map's seven pastels and red borders, the site's look until 23 Dec 2026.
// promo: "05f", the user's pick from the country colour tests (Design Files/MyPlanetView/Page
//   Images/Country colour finalists/): bolder colours, navy borders, and 11 countries moved at the
//   user's word: Mexico takes Australia's orange (not Canada's green), so Guatemala takes Mexico's
//   old green; Bolivia and Brunei go yellow; Paraguay, Kuwait, Panama and Burma red; the UAE, El
//   Salvador and Uruguay pink. Touching countries still never share a colour.
export const COUNTRY_COLOUR_SETS = Object.freeze({
  classic: Object.freeze({
    visits: Object.freeze(['#f0f038', '#0eb4a6', '#d8845a', '#ff6d6a', '#73b76a', '#b1a2ca', '#da92be']),
    edge: '#b91c1c',
    groups: Object.freeze({ AE: 5, BN: 4, BO: 4, GT: 3, KW: 5, MM: 5, MX: 5, PA: 5, PY: 5, SV: 2, UY: 1 }),
  }),
  promo: Object.freeze({
    visits: Object.freeze(['#f5d90a', '#12a594', '#e07b39', '#f2545b', '#5fae4e', '#9d8ac7', '#e26fae']),
    edge: '#0b2240',
    groups: Object.freeze({ AE: 7, BN: 1, BO: 1, GT: 5, KW: 4, MM: 4, MX: 3, PA: 4, PY: 4, SV: 7, UY: 7 }),
  }),
});

/** The name of the set whose country numbers `countryColour` (COUNTRY_COLOUR) has, or undefined. */
export const countryColourSetIn = (countryColour) =>
  Object.keys(COUNTRY_COLOUR_SETS).find((name) =>
    Object.entries(COUNTRY_COLOUR_SETS[name].groups).every(([code, n]) => countryColour[code] === n),
  );
