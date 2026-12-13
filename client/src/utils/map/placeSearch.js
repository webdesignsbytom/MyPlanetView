// What a typed country search compares, shared by the daily landmark's guesses
// (utils/daily/dailyRules.js) and the map's "Go to a country" (utils/map/goToCountry.js). Pure.

/** Words as the search compares them: no accents or capitals, other marks as spaces. */
export const plainWords = (text) =>
  String(text ?? '')
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ')
    .trim();

/** Other names people type for a country (the UK's nations are the UK). */
export const COUNTRY_ALIASES = Object.freeze({
  uk: 'GB',
  britain: 'GB',
  'great britain': 'GB',
  england: 'GB',
  scotland: 'GB',
  wales: 'GB',
  'northern ireland': 'GB',
  us: 'US',
  usa: 'US',
  america: 'US',
  'united states of america': 'US',
  uae: 'AE',
  'czech republic': 'CZ',
  holland: 'NL',
  burma: 'MM',
  'ivory coast': 'CI',
  'east timor': 'TL',
  swaziland: 'SZ',
  macedonia: 'MK',
  turkiye: 'TR',
  vatican: 'VA',
  'cabo verde': 'CV',
  drc: 'CD',
});
