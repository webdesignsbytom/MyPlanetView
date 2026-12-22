// The daily landmark's words: distances, directions, the result to paste into chats, and the
// countdown to the next one (utils/daily/dailyRules.js has the rules).
import { DAILY_GUESSES, SQUARE_CLOSE_KM, SQUARE_NEAR_KM, dailyDay, squareFor } from './dailyRules';
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';
import { DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
import { countryName } from '@/utils/map/countries';
import { MILES_PER_KM } from '@/utils/map/distanceUnits';

const number = (n) => Math.round(n).toLocaleString('en-GB');

export const DIRECTION_WORDS = Object.freeze({
  N: 'north',
  NE: 'north-east',
  E: 'east',
  SE: 'south-east',
  S: 'south',
  SW: 'south-west',
  W: 'west',
  NW: 'north-west',
});

export const DIRECTION_ARROWS = Object.freeze({
  N: '⬆️',
  NE: '↗️',
  E: '➡️',
  SE: '↘️',
  S: '⬇️',
  SW: '↙️',
  W: '⬅️',
  NW: '↖️',
});

/**
 * A distance in the viewer's unit alone (17 Dec 2026, the user's wish: never both, as the map's
 * Settings chooses it): "640 km", or "398 miles", "1 mile".
 */
export function distanceWords(km, unit = 'km') {
  if (unit !== 'miles') return `${number(km)} km`;
  const miles = Math.max(1, Math.round(km * MILES_PER_KM));
  return `${number(miles)} ${miles === 1 ? 'mile' : 'miles'}`;
}

/** A guess as a sentence: "France: right!", "Spain: 640 km away, to the north-east." */
export function guessSentence(guess, unit = 'km') {
  const name = countryName(guess.code);
  if (guess.correct) return `${name}: right!`;
  if (guess.km === null || guess.km === undefined) return `${name}: not it.`;
  const way = guess.direction ? `, to the ${DIRECTION_WORDS[guess.direction]}` : '';
  return `${name}: ${distanceWords(guess.km, unit)} away${way}.`;
}

/** The squares' meanings, for the page's key, in the viewer's unit. */
export const squareKey = (unit = 'km') => [
  ['🟩', 'Right'],
  ['🟨', `Under ${distanceWords(SQUARE_CLOSE_KM, unit)} away`],
  ['🟧', `Under ${distanceWords(SQUARE_NEAR_KM, unit)} away`],
  ['🟥', 'Further'],
];

/**
 * The squares' meanings by kind, for the game history's key (20 Dec 2026, the user's wish: "what
 * these squares mean"), in the viewer's unit: `[{ kind, words }]`, as squareKind() names them.
 */
export const squareKindKey = (unit = 'km') => [
  { kind: 'right', words: 'Right country' },
  { kind: 'close', words: `Under ${distanceWords(SQUARE_CLOSE_KM, unit)} away` },
  { kind: 'near', words: `Under ${distanceWords(SQUARE_NEAR_KM, unit)} away` },
  { kind: 'far', words: `${distanceWords(SQUARE_NEAR_KM, unit)} or more away` },
];

/** One guess in the game history, for screen readers: "Guess 1, Spain: 640 km away, to the north-east." */
export const historyGuessWords = (guess, index, unit = 'km') => `Guess ${index + 1}, ${guessSentence(guess, unit)}`;

/** "3/6", or "X/6" when it wasn't found. */
export const scoreWords = (guesses, won) => `${won ? guesses.length : 'X'}/${DAILY_GUESSES}`;

/** The score stamp's line under the score: how the day went, in capitals. */
export const scoreStampFoot = (guesses, won) => {
  if (!won) return 'TRY AGAIN TOMORROW';
  return guesses.length === 1 ? 'FOUND FIRST TIME' : `FOUND IN ${guesses.length} GUESSES`;
};

/** The daily landmark's address in full. */
export const DAILY_URL = `${FULL_BUSINESS_URL}${DAILY_LANDMARK_PAGE_URL}`;

/** A square per guess, and on a miss its arrow: "🟥⬅️ 🟧↗️ 🟩". */
export const resultMarks = (guesses) =>
  guesses.map((guess) => `${squareFor(guess)}${guess.correct || !guess.direction ? '' : DIRECTION_ARROWS[guess.direction]}`).join(' ');

/** A past landmark's day in the game history: "Thu 18 Dec 2026". */
export const historyDayWords = (day) =>
  new Date(`${day}T00:00:00Z`).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).replace(',', '');

/**
 * When a past game was played (20 Dec 2026, the user's wish: "when i did this challenge"): the
 * day of its last guess where it was played, "Sun 20 Dec 2026", else (a game kept before that was
 * noted) the landmark's own day. Only ever drawn in the browser (the history is empty in the
 * first render), so the viewer's own day is safe here.
 */
export function playedDayWords({ day, playedAt }) {
  if (!Number.isFinite(playedAt)) return historyDayWords(day);
  return new Date(playedAt).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }).replace(',', '');
}

/** How a past game ended, its stamp's word: "Won", "Lost", "Unfinished". */
export const historyStampWords = ({ done, won }) => (!done ? 'Unfinished' : won ? 'Won' : 'Lost');

/** The guesses a past game took: "3 of 6". */
export const historyGuessesWords = ({ guesses }) => `${guesses.length} of ${DAILY_GUESSES}`;

/**
 * How a past game ended, for screen readers: "Won in 3 of 6 guesses", "Lost: not found in 6
 * guesses", "Not finished: 2 of 6 guesses".
 */
export function historyResultWords({ guesses, done, won }) {
  if (!done) return `Not finished: ${guesses.length} of ${DAILY_GUESSES} guesses`;
  if (!won) return `Lost: not found in ${guesses.length} ${guesses.length === 1 ? 'guess' : 'guesses'}`;
  return `Won in ${guesses.length} of ${DAILY_GUESSES} guesses`;
}

/** The game history's count: "1 game", "12 games". */
export const gamesWords = (count) => `${count} ${count === 1 ? 'game' : 'games'}`;

/**
 * A result's title, by its day, never a number (19 Dec 2026, the user's wish: "we dont need a
 * number for the landmark game"): "Daily landmark, 20 Dec 2026". `number` is the landmark's
 * place in the order (dailyRules.js), which is never shown.
 */
export const resultTitle = (number) =>
  `Daily landmark, ${new Date(`${dailyDay(number)}T00:00:00Z`).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })}`;

/**
 * The result to paste into chats, never the answer: its title and score, a square (and on a
 * miss its arrow) per guess, the closest miss on a lost day (in `unit`), and the address (`url`
 * null leaves it out, for the share dialog, which adds the link itself).
 *   Daily landmark, 20 Dec 2026: 3/6
 *   🟥⬅️ 🟧↗️ 🟩
 *   https://myplanetview.me/daily-landmark-game
 */
export function resultText({ number, guesses, won }, { url = DAILY_URL, unit = 'km' } = {}) {
  const misses = guesses.filter((guess) => !guess.correct && Number.isFinite(guess.km)).map((guess) => guess.km);
  const lines = [`${resultTitle(number)}: ${scoreWords(guesses, won)}`, resultMarks(guesses)];
  if (!won && misses.length) lines.push(`Closest: ${distanceWords(Math.min(...misses), unit)} away`);
  if (url) lines.push(url);
  return lines.join('\n');
}

const pad = (n) => String(n).padStart(2, '0');

/** The time to the next landmark as a clock, "04:12:09". */
export function countdownClock(ms) {
  const seconds = Math.max(0, Math.ceil(ms / 1000));
  return `${pad(Math.floor(seconds / 3600))}:${pad(Math.floor((seconds % 3600) / 60))}:${pad(seconds % 60)}`;
}

/** The same in words, for screen readers: "4 hours and 12 minutes", "under a minute". */
export function countdownWords(ms) {
  const minutes = Math.max(0, Math.floor(ms / 60000));
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (!hours && !rest) return 'under a minute';
  const h = hours ? `${hours} ${hours === 1 ? 'hour' : 'hours'}` : '';
  const m = rest ? `${rest} ${rest === 1 ? 'minute' : 'minutes'}` : '';
  return [h, m].filter(Boolean).join(' and ');
}

/** The guesses left, for the field: "6 guesses left", "1 guess left". */
export const guessesLeftWords = (left) => `${left} ${left === 1 ? 'guess' : 'guesses'} left`;
