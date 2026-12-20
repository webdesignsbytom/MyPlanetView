// Friends challenges' words (docs/API.md, "Friends challenges"): what each measure counts,
// a count in its words, where a challenge stands, and its dates. Pure.
import { formatDay } from '@/utils/functions/dates';

// What a challenge may count, in the form's order (the server's CHALLENGE_MEASURES)
export const CHALLENGE_MEASURE_ORDER = ['NEW_COUNTRIES', 'COUNTRIES', 'LANDMARKS'];

export const CHALLENGE_MEASURES = Object.freeze({
  NEW_COUNTRIES: {
    label: 'New countries',
    description: 'Countries whose first photo on your map was taken between the dates.',
    one: 'new country',
    many: 'new countries',
  },
  COUNTRIES: {
    label: 'Countries visited',
    description: 'Countries with a photo taken between the dates, new or not.',
    one: 'country',
    many: 'countries',
  },
  LANDMARKS: {
    label: 'Landmarks stamped',
    description: 'Landmarks stamped in your passport from photos taken between the dates.',
    one: 'landmark',
    many: 'landmarks',
  },
});

export const measureLabel = (measure) => CHALLENGE_MEASURES[measure]?.label ?? measure;

/**
 * A challenge's title as the site shows it, its first letter a capital (19 Dec 2026, the user's
 * wish: "always capitalise the first letter of the name"): "sdacs" is shown "Sdacs". Only how it
 * shows: the title is kept as it was typed, so the settings form still has it as written.
 */
export function challengeName(title) {
  const [first = '', ...rest] = [...String(title ?? '')];
  return first.toLocaleUpperCase('en-GB') + rest.join('');
}

/** A count's number and its words apart, for the leaderboard: { number: '1,200', words: 'countries' } */
export function countParts(measure, count) {
  const words = CHALLENGE_MEASURES[measure];
  return { number: count.toLocaleString('en-GB'), words: words ? (count === 1 ? words.one : words.many) : '' };
}

/** "3 new countries", "1 landmark" */
export function countWords(measure, count) {
  const { number, words } = countParts(measure, count);
  return words ? `${number} ${words}` : String(count);
}

/**
 * The leaderboard's medal for a place on the podium (19 Dec 2026, the user's wish: "a slightly
 * different one for 1st, 2nd and 3rd"): gold, silver or bronze for the 1st, 2nd and 3rd ranks
 * (equal places share one), never for a count of nought, as Vs mode's; else null.
 */
export function podiumMedal({ rank, count }) {
  if (!(count > 0)) return null;
  return { 1: 'gold', 2: 'silver', 3: 'bronze' }[rank] ?? null;
}

export const STATUS_WORDS = Object.freeze({ UPCOMING: 'Starts soon', RUNNING: 'On now', ENDED: 'Finished' });

// The challenges page's words (19 Dec 2026, the user's wish: its header like About's, the form
// like the bucket list's and Vs mode with its own stamp and button)
export const CHALLENGES_PAGE = Object.freeze({
  kicker: 'Friends',
  title: 'Challenges',
  tagline: 'Race your friends around the world.',
  intro: 'Pick what counts and two dates: new countries, countries or landmarks. Everyone in it sees names and counts, never your map.',
});

export const START_CHALLENGE = Object.freeze({
  kicker: 'Challenge',
  title: 'Start a challenge',
  subtitle: 'Choose what counts and when, then send your friends the link. The most by the last day wins, or the first to your target.',
  route: { from: 'First day', to: 'Finish line' },
  stub: ['Friends challenge', 'Class: Competitor', 'Gate: The world'],
  stamp: ['Ready', 'Set', 'Go'],
});

// The list's ticket while you're in none (components/challenges/ChallengeEmptyTicket.jsx)
export const NO_CHALLENGES = Object.freeze({
  kicker: 'Next race',
  title: 'Your first challenge goes here',
  text: 'None yet. Start one below and send your friends the link, or open a link a friend sent you.',
  stamp: 'On your marks',
  blanks: ['Counts', 'Dates', 'Target'],
  start: 'Start a challenge',
});

export const CHANGE_CHALLENGE = Object.freeze({
  kicker: 'Challenge',
  // 19 Dec 2026, the user's wish: "call it edit the challenge"
  title: 'Edit the challenge',
  subtitle: 'The title, the dates and the target. What it counts stays as it was made.',
  stub: ['Friends challenge', 'Class: Starter', 'Gate: The world'],
  stamp: ['Race', 'on'],
});

export const VS_CARD = Object.freeze({
  kicker: 'Everything at once',
  title: 'Vs mode',
  text: 'Rather compare everything at once? Countries, landmarks, badges, flights and more, with up to seven friends and gold, silver and bronze in each.',
  link: 'Open Vs mode',
});

/** "1 Jan 2027 to 31 Dec 2027" */
export const dateRange = ({ startsOn, endsOn }) => `${formatDay(startsOn)} to ${formatDay(endsOn)}`;

/** "1st", "2nd", "3rd", "11th" */
export function ordinal(n) {
  const tens = n % 100;
  if (tens >= 11 && tens <= 13) return `${n}th`;
  return `${n}${{ 1: 'st', 2: 'nd', 3: 'rd' }[n % 10] || 'th'}`;
}
