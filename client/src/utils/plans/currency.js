// Which currency the site shows prices in (docs/API.md "Prices in your currency"; HISTORY.md job 5,
// 19 Dec 2026): the one picked in this browser (the Pricing page's picker), else a guess from
// the browser's time zone, else from its language's region, else US dollars. Signed in, GET
// /billing's `currency` decides (the one the account is billed in, else this browser's pick,
// else its profile's, else this guess): the server's chooseCurrency, given `currencyParams()`.
// Read only in the browser, after hydration: the pre-rendered pages show DEFAULT_CURRENCY.
import { CURRENCIES, CURRENCY_SYMBOLS, DEFAULT_CURRENCY, currencyOf } from '@/utils/constants/plans';
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';

export const CURRENCY_KEY = 'mpv:currency';
// Said on the window when the pick changes, so every price on the page follows
export const CURRENCY_EVENT = 'mpv:currency-changed';

// Time zones whose places pay in pounds, euros, Canadian or Australian dollars (IANA's names,
// with their older aliases); every other zone is US dollars
const POUND_ZONES = new Set([
  'Europe/London', 'Europe/Belfast', 'Europe/Jersey', 'Europe/Guernsey', 'Europe/Isle_of_Man', 'Europe/Gibraltar',
  'Atlantic/Stanley', 'Atlantic/St_Helena', 'GB', 'GB-Eire',
]);
const EURO_ZONES = new Set([
  'Europe/Amsterdam', 'Europe/Andorra', 'Europe/Athens', 'Europe/Berlin', 'Europe/Bratislava', 'Europe/Brussels',
  'Europe/Busingen', 'Europe/Dublin', 'Europe/Helsinki', 'Europe/Lisbon', 'Europe/Ljubljana', 'Europe/Luxembourg',
  'Europe/Madrid', 'Europe/Malta', 'Europe/Mariehamn', 'Europe/Monaco', 'Europe/Paris', 'Europe/Podgorica',
  'Europe/Riga', 'Europe/Rome', 'Europe/San_Marino', 'Europe/Tallinn', 'Europe/Vatican', 'Europe/Vienna',
  'Europe/Vilnius', 'Europe/Zagreb', 'Europe/Nicosia', 'Asia/Nicosia', 'Asia/Famagusta', 'Atlantic/Azores',
  'Atlantic/Madeira', 'Atlantic/Canary', 'Africa/Ceuta', 'Indian/Reunion', 'Indian/Mayotte', 'America/Cayenne',
  'America/Guadeloupe', 'America/Martinique', 'America/St_Barthelemy', 'America/Marigot', 'America/Miquelon',
  'Eire', 'Portugal',
]);
const CANADA_ZONES = new Set([
  'America/Toronto', 'America/Montreal', 'America/Vancouver', 'America/Edmonton', 'America/Winnipeg', 'America/Halifax',
  'America/St_Johns', 'America/Regina', 'America/Moncton', 'America/Glace_Bay', 'America/Goose_Bay', 'America/Whitehorse',
  'America/Dawson', 'America/Dawson_Creek', 'America/Fort_Nelson', 'America/Creston', 'America/Yellowknife',
  'America/Inuvik', 'America/Cambridge_Bay', 'America/Rankin_Inlet', 'America/Resolute', 'America/Iqaluit',
  'America/Swift_Current', 'America/Atikokan', 'America/Blanc-Sablon', 'America/Nipigon', 'America/Thunder_Bay',
  'America/Rainy_River', 'America/Pangnirtung', 'America/Coral_Harbour',
]);
const AUSTRALIA_ZONES = new Set([
  'Antarctica/Macquarie', 'Indian/Christmas', 'Indian/Cocos', 'Pacific/Norfolk', 'Pacific/Nauru', 'Pacific/Tarawa',
  'Pacific/Kanton', 'Pacific/Enderbury', 'Pacific/Kiritimati', 'Pacific/Funafuti',
]);

// The regions (a language's, "en-GB") whose people pay in each of ours but dollars
const POUND_REGIONS = new Set(['GB', 'IM', 'JE', 'GG', 'GI', 'FK', 'SH']);
const EURO_REGIONS = new Set([
  'AT', 'BE', 'HR', 'CY', 'EE', 'FI', 'FR', 'DE', 'GR', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PT', 'SK', 'SI', 'ES',
  'AD', 'MC', 'SM', 'VA', 'ME', 'XK', 'AX', 'GF', 'GP', 'MQ', 'RE', 'YT', 'PM', 'BL', 'MF', 'EA', 'IC',
]);

const isPlaceless = (zone) => !zone || /^(Etc\/|UTC$|UCT$|GMT|Universal$|Zulu$|Greenwich$)/.test(zone);

/** The currency a time zone's places pay in: one of ours, else null for a zone that's no place (UTC). */
export function currencyOfZone(zone) {
  if (isPlaceless(zone)) return null;
  if (POUND_ZONES.has(zone)) return 'GBP';
  if (EURO_ZONES.has(zone)) return 'EUR';
  if (CANADA_ZONES.has(zone) || zone.startsWith('Canada/')) return 'CAD';
  if (AUSTRALIA_ZONES.has(zone) || zone.startsWith('Australia/')) return 'AUD';
  return 'USD';
}

/** The currency a region (ISO 3166 alpha-2, a language's region) pays in, of ours: else null. */
export function currencyOfRegion(region) {
  const code = typeof region === 'string' ? region.toUpperCase() : '';
  if (!code) return null;
  if (POUND_REGIONS.has(code)) return 'GBP';
  if (EURO_REGIONS.has(code)) return 'EUR';
  if (code === 'CA') return 'CAD';
  if (['AU', 'NF', 'CX', 'CC', 'KI', 'NR', 'TV'].includes(code)) return 'AUD';
  return 'USD';
}

// The sign-up form's countries (utils/data/countryData.js, by name) that pay in each of ours but
// dollars
const POUND_COUNTRIES = new Set(['United Kingdom', 'Isle of Man', 'Jersey', 'Guernsey', 'Gibraltar', 'Falkland Islands (Malvinas)', 'Saint Helena']);
const EURO_COUNTRIES = new Set([
  'Åland Islands', 'Andorra', 'Austria', 'Belgium', 'Croatia', 'Cyprus', 'Estonia', 'Finland', 'France', 'French Guiana',
  'Germany', 'Greece', 'Guadeloupe', 'Holy See (Vatican City State)', 'Ireland', 'Italy', 'Latvia', 'Lithuania',
  'Luxembourg', 'Malta', 'Martinique', 'Mayotte', 'Monaco', 'Montenegro', 'Netherlands', 'Portugal', 'Reunion',
  'Saint Pierre and Miquelon', 'San Marino', 'Slovakia', 'Slovenia', 'Spain',
]);
const AUSTRALIA_COUNTRIES = new Set(['Australia', 'Christmas Island', 'Cocos (Keeling) Islands', 'Kiribati', 'Nauru', 'Norfolk Island', 'Tuvalu']);

/**
 * The currency a sign-up's country (its name on the form) pays in, of ours; null for none chosen.
 * 27 Dec 2026, the user: "we selected the sign up country as UK but we still offered them prices
 * in $. the sign up country should help us figure out the currency"
 */
export function currencyOfCountry(name) {
  const country = typeof name === 'string' ? name.trim() : '';
  if (!country) return null;
  if (POUND_COUNTRIES.has(country)) return 'GBP';
  if (EURO_COUNTRIES.has(country)) return 'EUR';
  if (country === 'Canada') return 'CAD';
  if (AUSTRALIA_COUNTRIES.has(country)) return 'AUD';
  return 'USD';
}

// The first language's region: "en-GB" -> "GB"
function languageRegion(languages) {
  const first = Array.isArray(languages) ? languages[0] : languages;
  if (typeof first !== 'string' || !first) return null;
  try {
    return new Intl.Locale(first).region || null;
  } catch {
    return null;
  }
}

/**
 * The browser's guess: its time zone's currency, else its first language's region's, else null.
 * `timeZone` and `languages` are the browser's unless given (the tests give them).
 */
export function guessCurrency({ timeZone, languages } = {}) {
  let zone = timeZone;
  if (zone === undefined) {
    try {
      zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    } catch {
      zone = null;
    }
  }
  const langs = languages === undefined ? (typeof navigator === 'undefined' ? [] : navigator.languages ?? [navigator.language]) : languages;
  return currencyOfZone(zone) ?? currencyOfRegion(languageRegion(langs));
}

/** The currency picked in this browser (the picker's), or null. */
export const pickedCurrency = () => currencyOf(getStoredItem(CURRENCY_KEY));

/** What this browser shows when nothing else decides: its pick, else its guess, else US dollars. */
export const visitorCurrency = () => pickedCurrency() ?? guessCurrency() ?? DEFAULT_CURRENCY;

/** Keep a pick in this browser and tell the page. */
export function pickCurrency(currency) {
  const code = currencyOf(currency);
  if (!code) return;
  setStoredItem(CURRENCY_KEY, code);
  try {
    window.dispatchEvent(new Event(CURRENCY_EVENT));
  } catch {
    // No window (the pre-render): nothing listens
  }
}

/** Follow this browser's pick (another tab's too). -> stop */
export function subscribeToCurrency(listener) {
  const onStorage = (event) => {
    if (event.key === null || event.key === CURRENCY_KEY) listener();
  };
  window.addEventListener(CURRENCY_EVENT, listener);
  window.addEventListener('storage', onStorage);
  return () => {
    window.removeEventListener(CURRENCY_EVENT, listener);
    window.removeEventListener('storage', onStorage);
  };
}

/**
 * What a billing request says about the currency (the server's currencyAsked): this browser's
 * pick as `currency` and its guess as `guess` (a GET's query; a POST sends `currencyGuess`),
 * each only when there is one.
 */
export function currencyParams({ post = false } = {}) {
  const picked = pickedCurrency();
  const guess = guessCurrency();
  return {
    ...(picked ? { currency: picked } : {}),
    ...(guess ? { [post ? 'currencyGuess' : 'guess']: guess } : {}),
  };
}

/**
 * The currencies for the picker, each its symbol alone, as the prices write it (20 Dec 2026, the
 * user's wish: "Make the drop down just show the price currency symbol"): `[{ value, label }]`.
 */
export const CURRENCY_CHOICES = Object.freeze(CURRENCIES.map((code) => ({ value: code, label: CURRENCY_SYMBOLS[code] })));
