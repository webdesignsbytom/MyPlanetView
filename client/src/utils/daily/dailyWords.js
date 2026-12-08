// The daily landmark's words: distances, directions, the result to paste into chats, and the
// countdown to the next one (utils/daily/dailyRules.js has the rules).
import { DAILY_GUESSES, squareFor } from './dailyRules';
import { FULL_BUSINESS_URL } from '@/utils/constants/constants';
import { DAILY_LANDMARK_PAGE_URL } from '@/utils/constants/routes';
import { countryName } from '@/utils/map/countries';

const MILES_PER_KM = 0.621371;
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

/** "640 km (398 miles)"; "1 km (1 mile)". */
export function distanceWords(km) {
  const miles = Math.max(1, Math.round(km * MILES_PER_KM));
  return `${number(km)} km (${number(miles)} ${miles === 1 ? 'mile' : 'miles'})`;
}

/** A guess as a sentence: "France: right!", "Spain: 640 km (398 miles) away, to the north-east." */
export function guessSentence(guess) {
  const name = countryName(guess.code);
  if (guess.correct) return `${name}: right!`;
  if (guess.km === null || guess.km === undefined) return `${name}: not it.`;
  const way = guess.direction ? `, to the ${DIRECTION_WORDS[guess.direction]}` : '';
  return `${name}: ${distanceWords(guess.km)} away${way}.`;
}

/** "3/6", or "X/6" when it wasn't found. */
export const scoreWords = (guesses, won) => `${won ? guesses.length : 'X'}/${DAILY_GUESSES}`;

/** The daily landmark's address in full. */
export const DAILY_URL = `${FULL_BUSINESS_URL}${DAILY_LANDMARK_PAGE_URL}`;

/**
 * The result to paste into chats, never the answer: the number and score, a square (and on a
 * miss its arrow) per guess, the closest miss on a lost day, and the address (`url` null leaves it
 * out, for the share dialog, which adds the link itself).
 *   Daily landmark #12: 3/6
 *   🟥⬅️ 🟧↗️ 🟩
 *   https://myplanetview.com/daily
 */
export function resultText({ number, guesses, won }, { url = DAILY_URL } = {}) {
  const marks = guesses.map((guess) => `${squareFor(guess)}${guess.correct || !guess.direction ? '' : DIRECTION_ARROWS[guess.direction]}`);
  const misses = guesses.filter((guess) => !guess.correct && Number.isFinite(guess.km)).map((guess) => guess.km);
  const lines = [`Daily landmark #${number}: ${scoreWords(guesses, won)}`, marks.join(' ')];
  if (!won && misses.length) lines.push(`Closest: ${distanceWords(Math.min(...misses))} away`);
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
