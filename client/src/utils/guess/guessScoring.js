// "Guess where I was": the server's scoring (server/src/utils/guessGames.js), copied, and its
// limits for the forms. Change both together. Pure.
import { REGION_PARENT } from '@/utils/map/regionPlaces';
import { UK, isUkNation } from '@/utils/map/ukNations';

export const GUESS_ROUNDS_MIN = 3;
export const GUESS_ROUNDS_MAX = 10;
export const GUESS_TITLE_MAX = 80;
export const GUESS_NAME_MAX = 30;
export const GUESS_LEADERBOARD_SIZE = 20;
export const GUESS_DEFAULT_TITLE = 'Guess where I was';
export const ROUND_MAX_POINTS = 1000;

/** 1,000 for the right place, else up to 800, fewer the further the guess was. */
export function roundPoints({ correct, distanceKm: km }) {
  if (correct) return ROUND_MAX_POINTS;
  if (!Number.isFinite(km) || km < 0) return 0;
  return Math.round(800 * Math.exp(-km / 2000));
}

const parentOf = (code) => REGION_PARENT[code] ?? null;

/** The same place; a region for its country; a UK nation for a UK photo with no nation. */
export function guessMatches(guess, answer) {
  if (!guess || !answer) return false;
  if (guess === answer || parentOf(guess) === answer) return true;
  return answer === UK && isUkNation(guess);
}

