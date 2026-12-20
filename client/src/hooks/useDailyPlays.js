import { useSyncExternalStore } from 'react';
// Utils
import { getStoredItem, setStoredItem } from '@/utils/functions/safeStorage';
import { readPlays, withGuess, writePlays } from '@/utils/daily/dailyRules';

// The daily landmark's plays, kept in this browser only (localStorage), never on the server:
// each day's guesses, for the day's game and the record (days played, won, the streak). Where
// storage is blocked they last for the page view. Another tab's play shows here too.
export const DAILY_STORAGE_KEY = 'mpv:dailyLandmark';

const NONE = Object.freeze({});
const listeners = new Set();
let current = null;

const read = () => {
  if (current === null) current = readPlays(getStoredItem(DAILY_STORAGE_KEY));
  return current;
};

const subscribe = (onChange) => {
  listeners.add(onChange);
  const fromOtherTab = (event) => {
    if (event.key !== DAILY_STORAGE_KEY) return;
    current = readPlays(event.newValue);
    onChange();
  };
  window.addEventListener('storage', fromOtherTab);
  return () => {
    listeners.delete(onChange);
    window.removeEventListener('storage', fromOtherTab);
  };
};

/** Adds a judged guess to landmark `number`'s play, with when it was made, and keeps it. */
export function recordDailyGuess(number, guess) {
  const plays = read();
  current = { ...plays, [number]: withGuess(plays[number], guess, Date.now()) };
  setStoredItem(DAILY_STORAGE_KEY, writePlays(current));
  listeners.forEach((listener) => listener());
}

/** Forgets what was read, for the tests. */
export function forgetDailyPlays() {
  current = null;
}

/** Every play kept here, `{ [number]: { guesses, result } }`; empty in the first render. */
export default function useDailyPlays() {
  return useSyncExternalStore(subscribe, read, () => NONE);
}
