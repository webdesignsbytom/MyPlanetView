// The daily landmark (docs/JOBS.md job 16; 9 Dec 2026, the user's wish: "one 3D model a day, guess
// the country in six tries, and a result in squares to paste into chats"). Everyone gets the same
// model on the same UTC day, from a fixed order (dailyOrder.js), so no server picks it. Pure.
import { DAILY_ORDER } from './dailyOrder';
import { COUNTRY_BY_CODE, PLAIN_COUNTRIES } from '@/utils/map/countries';
import { positionFromMap } from '@/utils/map/projection';
import { distanceKm } from '@/utils/guess/guessScoring';
import { UK, isUkNation } from '@/utils/map/ukNations';

/** Landmark #1's day (UTC). Move it to launch day to start the numbers there. */
export const DAILY_FIRST_DAY = '2026-12-09';
export const DAILY_GUESSES = 6;
/** The model's name shows as a hint once this many guesses have missed. */
export const DAILY_HINT_AFTER = 3;

const DAY_MS = 24 * 60 * 60 * 1000;
const FIRST_DAY_MS = Date.parse(`${DAILY_FIRST_DAY}T00:00:00Z`);
const time = (now) => (now instanceof Date ? now.getTime() : Number(now));

/** Today's landmark number, by the UTC date: 1 on the first day (and before it). */
export const dailyNumber = (now = Date.now()) => Math.max(1, Math.floor((time(now) - FIRST_DAY_MS) / DAY_MS) + 1);

/** The model id of landmark `number`, round the order again after its last. */
export const dailyModelId = (number) => DAILY_ORDER[(Math.max(1, Math.floor(number)) - 1) % DAILY_ORDER.length];

/** Milliseconds until the next landmark (UTC midnight). */
export const msUntilNextDay = (now = Date.now()) => DAY_MS - (((time(now) % DAY_MS) + DAY_MS) % DAY_MS);

/** The countries a guess can be: every country and territory on the map, A to Z. */
export const DAILY_COUNTRIES = Object.freeze([...PLAIN_COUNTRIES].sort((a, b) => a.name.localeCompare(b.name, 'en')));
const GUESSABLE = new Set(DAILY_COUNTRIES.map((country) => country.code));
export const isGuessable = (code) => GUESSABLE.has(code);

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

const SEARCH = DAILY_COUNTRIES.map((country) => ({ country, words: plainWords(country.name) }));

/** The country a guess's words name exactly (its name or another), or null. */
export function findCountry(text) {
  const words = plainWords(text);
  if (!words) return null;
  const alias = COUNTRY_ALIASES[words];
  if (alias) return alias;
  return SEARCH.find((entry) => entry.words === words)?.country.code ?? null;
}

/**
 * The countries to offer for what's typed, best first: another name typed in full, then names
 * starting with it, then a word in them starting with it, then the rest containing it; never one
 * already guessed (`exclude`), `max` at most.
 */
export function matchCountries(text, exclude = [], max = 8) {
  const words = plainWords(text);
  if (!words) return [];
  const skip = new Set(exclude);
  const ranked = [];
  const alias = COUNTRY_ALIASES[words];
  if (alias) ranked.push([0, alias]);
  for (const { country, words: name } of SEARCH) {
    if (name.startsWith(words)) ranked.push([1, country.code]);
    else if (name.includes(` ${words}`)) ranked.push([2, country.code]);
    else if (name.includes(words)) ranked.push([3, country.code]);
  }
  const seen = new Set();
  return ranked
    .sort((a, b) => a[0] - b[0])
    .map(([, code]) => code)
    .filter((code) => !skip.has(code) && !seen.has(code) && seen.add(code))
    .slice(0, max);
}

/** The right answers for a model: the countries whose maps draw it (a UK nation's is the UK). */
export const answerCodes = (model) => [...new Set((model?.maps || []).map((code) => (isUkNation(code) ? UK : code)))];

const PINS = new Map();
/** A country's pin as `{ latitude, longitude }`, or null. */
export function pinPosition(code) {
  if (!PINS.has(code)) {
    const country = COUNTRY_BY_CODE[code];
    PINS.set(code, country ? positionFromMap(country.pinX, country.pinY) : null);
  }
  return PINS.get(code);
}

const rad = (degrees) => (degrees * Math.PI) / 180;

/** The direction from one place to another at the start, in degrees from north (0 to 360). */
export function bearingDegrees(from, to) {
  const lat1 = rad(from.latitude);
  const lat2 = rad(to.latitude);
  const dLng = rad(to.longitude - from.longitude);
  const y = Math.sin(dLng) * Math.cos(lat2);
  const x = Math.cos(lat1) * Math.sin(lat2) - Math.sin(lat1) * Math.cos(lat2) * Math.cos(dLng);
  return ((Math.atan2(y, x) * 180) / Math.PI + 360) % 360;
}

export const COMPASS_POINTS = Object.freeze(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']);
export const compassPoint = (degrees) => COMPASS_POINTS[Math.round((((degrees % 360) + 360) % 360) / 45) % 8];

/**
 * A guess at a model: `{ code, correct, km, direction }`. A miss says how far the model is from
 * the guessed country's pin and which way (a compass point); a right one is 0 km, no direction.
 */
export function judgeGuess(code, model) {
  if (answerCodes(model).includes(code)) return { code, correct: true, km: 0, direction: null };
  const from = pinPosition(code);
  if (!from) return { code, correct: false, km: null, direction: null };
  const to = { latitude: model.latitude, longitude: model.longitude };
  return { code, correct: false, km: Math.round(distanceKm(from, to)), direction: compassPoint(bearingDegrees(from, to)) };
}

/** The square a guess gets in the result: right, under 1,000 km, under 3,000 km, or further. */
export function squareFor(guess) {
  if (guess.correct) return '🟩';
  if (guess.km === null || guess.km === undefined) return '🟥';
  if (guess.km < 1000) return '🟨';
  if (guess.km < 3000) return '🟧';
  return '🟥';
}

/** The squares' meanings, for the page's key. */
export const SQUARE_KEY = Object.freeze([
  ['🟩', 'Right'],
  ['🟨', 'Under 1,000 km away'],
  ['🟧', 'Under 3,000 km away'],
  ['🟥', 'Further'],
]);

/**
 * One day's play as kept: `{ guesses, result }`, `result` 'won', 'lost' or null while it goes
 * on. -> where it's got to: `done`, `won`, `hint` (the name shows), `left` (guesses left).
 */
export function playState(play) {
  const guesses = play?.guesses || [];
  const result = play?.result ?? null;
  const misses = guesses.filter((guess) => !guess.correct).length;
  return {
    guesses,
    done: result !== null,
    won: result === 'won',
    hint: result !== null || misses >= DAILY_HINT_AFTER,
    left: Math.max(0, DAILY_GUESSES - guesses.length),
  };
}

/** A play with one more guess (judged), finished when it's right or the sixth. */
export function withGuess(play, guess) {
  const guesses = [...(play?.guesses || []), guess];
  const result = guess.correct ? 'won' : guesses.length >= DAILY_GUESSES ? 'lost' : null;
  return { guesses, result };
}

const CODE = /^[A-Z]{2}$/;
const DIRECTIONS = new Set(COMPASS_POINTS);

/** A kept guess, or null when it isn't one (an old or hand-edited copy). */
function cleanGuess(guess) {
  if (!guess || !CODE.test(guess.code) || typeof guess.correct !== 'boolean') return null;
  const km = Number.isFinite(guess.km) && guess.km >= 0 ? Math.round(guess.km) : null;
  const direction = DIRECTIONS.has(guess.direction) ? guess.direction : null;
  return { code: guess.code, correct: guess.correct, km: guess.correct ? 0 : km, direction: guess.correct ? null : direction };
}

/**
 * The plays kept in this browser (localStorage, never the server): `{ [number]: play }`, from
 * their saved text. Anything that isn't a play is dropped.
 */
export function readPlays(text) {
  let saved;
  try {
    saved = JSON.parse(text || '{}');
  } catch {
    return {};
  }
  const plays = {};
  for (const [key, play] of Object.entries(saved?.days || {})) {
    const number = Number(key);
    if (!Number.isInteger(number) || number < 1 || !Array.isArray(play?.guesses)) continue;
    const guesses = play.guesses.map(cleanGuess).filter(Boolean).slice(0, DAILY_GUESSES);
    const won = guesses.some((guess) => guess.correct);
    const result = won ? 'won' : guesses.length >= DAILY_GUESSES ? 'lost' : null;
    plays[number] = { guesses: won ? guesses.slice(0, guesses.findIndex((guess) => guess.correct) + 1) : guesses, result };
  }
  return plays;
}

/** The plays as saved. */
export const writePlays = (plays) => JSON.stringify({ days: plays });

/**
 * The browser's record up to landmark `today`: days played (finished), won, the current run of
 * days won (today's counts once won; until today's is finished the run up to yesterday stands),
 * and the best run.
 */
export function dailyStats(plays, today) {
  const finished = Object.entries(plays)
    .map(([key, play]) => [Number(key), play.result])
    .filter(([number, result]) => result && number <= today);
  const won = new Set(finished.filter(([, result]) => result === 'won').map(([number]) => number));
  let best = 0;
  let run = 0;
  for (const number of [...won].sort((a, b) => a - b)) {
    run = won.has(number - 1) ? run + 1 : 1;
    best = Math.max(best, run);
  }
  let streak = 0;
  for (let number = plays[today]?.result ? today : today - 1; won.has(number); number -= 1) streak += 1;
  return { played: finished.length, won: won.size, streak, best };
}
