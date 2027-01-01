// Friends challenges' words (docs/API.md, "Friends challenges"; docs/history/HISTORY.md job 23): the kinds,
// what each measure counts, a count in its words (distance in the viewer's unit), where a
// challenge stands, its dates or all time, what changed since you last looked, and the page's
// questions. Pure.
import { formatDay } from '@/utils/functions/dates';
import { MILES_PER_KM } from '@/utils/map/distanceUnits';
import { ONE_SHOT_LIST_LABELS } from '@/utils/oneShots/oneShotWords';
import { CHALLENGE_LIMITS, MAP_MEASURES, PROOF_MEASURES } from './challengeRules';
import { plural, pluralWord } from '@/utils/functions/plural';

// The three kinds of challenge, chosen first on the start form
export const CHALLENGE_KINDS = Object.freeze([
  { id: 'MAP', label: 'From your maps', text: 'Countries, landmarks, distance and more, counted from each person’s own map.' },
  { id: 'OWN_RESULTS', label: 'Your own results', text: 'Anything the map can’t count: each person adds their results, a photo with each.' },
  { id: 'CHECKLIST', label: 'A list to do', text: 'Things to do, from a zipline to the Mongol Rally, each ticked off with a photo.' },
]);

/** A measure's kind: 'MAP', 'OWN_RESULTS' or 'CHECKLIST'. */
export const kindOf = (measure) => (PROOF_MEASURES.includes(measure) ? measure : 'MAP');

// What a challenge may count, in the form's order (the server's CHALLENGE_MEASURES)
export const CHALLENGE_MEASURE_ORDER = [...MAP_MEASURES, ...PROOF_MEASURES];

export const CHALLENGE_MEASURES = Object.freeze({
  COUNTRIES: {
    label: 'Countries been to',
    description: 'Countries been to between the dates: a photo taken there, a trip, or the day you first went.',
    allTime: 'Every country on your map, as its statistics count them.',
    one: 'country',
    many: 'countries',
  },
  NEW_COUNTRIES: {
    label: 'New countries',
    description: 'Countries been to for the first time between the dates.',
    allTime: 'Countries been to for the first time between the dates.',
    one: 'new country',
    many: 'new countries',
  },
  LANDMARKS: {
    label: 'Landmarks',
    description: 'Landmarks stamped in your passport between the dates: by a photo or a “been here” tick.',
    allTime: 'Every landmark stamped in your passport: by a photo or a “been here” tick.',
    one: 'landmark',
    many: 'landmarks',
  },
  WORLD_HERITAGE: {
    label: 'World Heritage Sites',
    description: 'World Heritage Sites stamped in your passport between the dates.',
    allTime: 'Every World Heritage Site stamped in your passport.',
    one: 'World Heritage Site',
    many: 'World Heritage Sites',
  },
  CAPITALS: {
    label: 'Capital cities',
    description: 'Capital cities ticked “been here” between the dates.',
    allTime: 'Every capital city ticked “been here”.',
    one: 'capital',
    many: 'capitals',
  },
  ONE_SHOTS: {
    label: 'Life’s One Shots',
    description: 'Life’s One Shots seen or done between the dates.',
    allTime: 'Every one of Life’s One Shots ticked.',
    one: 'One Shot',
    many: 'One Shots',
  },
  BUCKET_LIST: {
    label: 'Bucket list',
    description: 'Things ticked off your own map’s bucket list between the dates.',
    allTime: 'Everything ticked off your own map’s bucket list.',
    one: 'thing ticked off',
    many: 'things ticked off',
  },
  FLIGHTS: {
    label: 'Flights',
    description: 'Flights in your flight log between the dates.',
    allTime: 'Every flight in your flight log.',
    one: 'flight',
    many: 'flights',
  },
  DISTANCE: {
    label: 'Distance travelled',
    description: 'How far your completed trips took you between the dates, from home and back.',
    allTime: 'How far you’ve travelled, as your map’s statistics count it.',
    one: 'km',
    many: 'km',
  },
  DAYS_AWAY: {
    label: 'Days away',
    description: 'Days away on your completed trips between the dates.',
    allTime: 'Every day away on your completed trips.',
    one: 'day away',
    many: 'days away',
  },
  OWN_RESULTS: {
    label: 'Your own results',
    description: 'Each person adds their own results between the dates, each with a photo from their map.',
    allTime: 'Each person adds their own results, each with a photo from their map.',
    one: 'result',
    many: 'results',
  },
  CHECKLIST: {
    label: 'A list to do',
    description: 'Things on the list done between the dates, each ticked off with a photo from your map.',
    allTime: 'Things on the list, each ticked off with a photo from your map.',
    one: 'thing done',
    many: 'things done',
  },
});

// The measure of a challenge or a bare measure
const measureOf = (challengeOrMeasure) => (typeof challengeOrMeasure === 'string' ? challengeOrMeasure : challengeOrMeasure?.measure);

/** "Landmarks", "Life’s One Shots: Wildlife", "Your own results: dives". */
export function measureLabel(challengeOrMeasure) {
  const measure = measureOf(challengeOrMeasure);
  const label = CHALLENGE_MEASURES[measure]?.label ?? measure;
  if (typeof challengeOrMeasure !== 'object' || !challengeOrMeasure) return label;
  if (measure === 'ONE_SHOTS' && challengeOrMeasure.oneShotList) return `${label}: ${ONE_SHOT_LIST_LABELS[challengeOrMeasure.oneShotList]}`;
  if (measure === 'OWN_RESULTS' && challengeOrMeasure.resultName) return `${label}: ${challengeOrMeasure.resultName}`;
  return label;
}

/** What it counts, in a sentence: its dates' or all time's, and whether only what has a photo counts. */
export function measureDescription(challenge) {
  const words = CHALLENGE_MEASURES[challenge.measure];
  if (!words) return '';
  const base = challenge.allTime ? words.allTime : words.description;
  return challenge.photosOnly ? `${base} Only what has a photo counts.` : base;
}

/**
 * A count's number and its words apart, for the leaderboard: { number: '1,200', words: 'countries' }.
 * Distance is kept in km and shown in `unit` ('km' or 'miles'); own results in their own name.
 */
export function countParts(challengeOrMeasure, rawCount, { unit = 'km' } = {}) {
  const measure = measureOf(challengeOrMeasure);
  const count = Number(rawCount) || 0;
  if (measure === 'DISTANCE') {
    const shown = unit === 'miles' ? Math.round(count * MILES_PER_KM) : count;
    return { number: shown.toLocaleString('en-GB'), words: unit === 'miles' ? pluralWord(shown, 'mile') : 'km' };
  }
  if (measure === 'OWN_RESULTS' && typeof challengeOrMeasure === 'object' && challengeOrMeasure?.resultName) {
    return { number: count.toLocaleString('en-GB'), words: challengeOrMeasure.resultName };
  }
  const words = CHALLENGE_MEASURES[measure];
  return { number: count.toLocaleString('en-GB'), words: words ? (count === 1 ? words.one : words.many) : '' };
}

/** "3 new countries", "1 landmark", "1,240 miles" */
export function countWords(challengeOrMeasure, count, options) {
  const { number, words } = countParts(challengeOrMeasure, count, options);
  return words ? `${number} ${words}` : String(count);
}

/** A distance typed in the viewer's unit, as the server keeps it (km). */
export const targetInKm = (value, unit) => (unit === 'miles' ? Math.round(value / MILES_PER_KM) : value);
/** A distance target kept in km, as the viewer types it. */
export const targetInUnit = (km, unit) => (unit === 'miles' ? Math.round(km * MILES_PER_KM) : km);

/** "First to 5", "First to 1,000 miles", "All 3 things"; null with none. */
export function targetWords(challenge, { unit = 'km' } = {}) {
  if (challenge.measure === 'CHECKLIST' && !challenge.target && challenge.aim) return `All ${plural(challenge.aim, 'thing')}`;
  const target = challenge.target ?? null;
  if (!target) return null;
  if (challenge.measure === 'DISTANCE') return `First to ${countWords(challenge, target, { unit })}`;
  return `First to ${target.toLocaleString('en-GB')}`;
}

/**
 * The leaderboard's medal for a place on the podium (19 Dec 2026, the user's wish: "a slightly
 * different one for 1st, 2nd and 3rd"): gold, silver or bronze for the 1st, 2nd and 3rd ranks
 * (equal places share one), never for a count of nought, as Vs mode's; else null. Once a
 * challenge is settled, its own medal (the server's, never for one person alone).
 */
export function podiumMedal({ rank, count, medal }, { settled = false } = {}) {
  if (settled) return medal ? medal.toLowerCase() : null;
  if (!(count > 0)) return null;
  return { 1: 'gold', 2: 'silver', 3: 'bronze' }[rank] ?? null;
}

export const STATUS_WORDS = Object.freeze({ UPCOMING: 'Starts soon', RUNNING: 'On now', FINAL_COUNT: 'Final count', ENDED: 'Finished' });

/**
 * A challenge's title as the site shows it, its first letter a capital (19 Dec 2026, the user's
 * wish: "always capitalise the first letter of the name"): "sdacs" is shown "Sdacs". Only how it
 * shows: the title is kept as it was typed, so the settings form still has it as written.
 */
export function challengeName(title) {
  const [first = '', ...rest] = [...String(title ?? '')];
  return first.toLocaleUpperCase('en-GB') + rest.join('');
}

// The challenges page's words (19 Dec 2026, the user's wish: its header like About's, the form
// like the bucket list's and Vs mode with its own stamp and button; 20 Dec 2026, the user: "It
// seems to imply that the challenges are just a race. But its not. It can be anything")
export const CHALLENGES_PAGE = Object.freeze({
  kicker: 'Friends',
  title: 'Challenges',
  tagline: 'Challenge your friends to anything.',
  intro:
    'Most countries this year, the most landmarks ever, 1,000 miles on the road, or a list of things to do, from a zipline to the Mongol Rally. Everyone in it sees names, scores and the photos added as proof, never your map.',
});

export const START_CHALLENGE = Object.freeze({
  kicker: 'Challenge',
  title: 'Start a challenge',
  subtitle: 'Choose what counts and when, then send your friends the link. The most by the end wins, or the first to your target.',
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
  subtitle: 'The title, the dates, the target and the rest. What it counts stays as it was made.',
  stub: ['Friends challenge', 'Class: Starter', 'Gate: The world'],
  stamp: ['Race', 'on'],
});

export const VS_CARD = Object.freeze({
  kicker: 'Everything at once',
  title: 'Vs mode',
  text: 'Rather compare everything at once? Countries, landmarks, badges, flights and more, with up to seven friends and gold, silver and bronze in each.',
  link: 'Open Vs mode',
});

/** "1 Jan 2027 to 31 Dec 2027", or "All time" */
export const dateRange = ({ startsOn, endsOn, allTime }) => (allTime || !startsOn ? 'All time' : `${formatDay(startsOn)} to ${formatDay(endsOn)}`);

/** "1st", "2nd", "3rd", "11th" */
export function ordinal(n) {
  const tens = n % 100;
  if (tens >= 11 && tens <= 13) return `${n}th`;
  return `${n}${{ 1: 'st', 2: 'nd', 3: 'rd' }[n % 10] || 'th'}`;
}

// ── Since you last looked ─────────────────────────────────────────────────────

/**
 * What changed since you last looked, as short lines: your place, each person's gain, who
 * joined, the photos added. `news` is the server's.
 */
export function newsLines(news, challenge, { unit = 'km' } = {}) {
  if (!news) return [];
  const lines = [];
  if (news.rankBefore && news.rankNow && news.rankBefore !== news.rankNow) {
    lines.push(news.rankNow < news.rankBefore ? `You moved up to ${ordinal(news.rankNow)}` : `You dropped to ${ordinal(news.rankNow)}`);
  }
  for (const gain of news.gains ?? []) lines.push(`${gain.isYou ? 'You' : gain.name}: +${countWords(challenge, gain.gain, { unit })}`);
  for (const name of news.joined ?? []) lines.push(`${name} joined`);
  if (news.newProofs) lines.push(plural(news.newProofs, 'new photo'));
  return lines;
}

/** The list's mark: "You're up to 2nd", "You're down to 3rd", or "New results". */
export function listNewsWords(news) {
  if (!news) return null;
  if (news.rankBefore && news.rankNow && news.rankNow < news.rankBefore) return `You’re up to ${ordinal(news.rankNow)}`;
  if (news.rankBefore && news.rankNow && news.rankNow > news.rankBefore) return `You’re down to ${ordinal(news.rankNow)}`;
  return 'New results';
}

/** The map's note: "You're 2nd in Most countries 2027". */
export const mapNoteWords = (challenge) =>
  challenge.myRank ? `You’re ${ordinal(challenge.myRank)} in ${challengeName(challenge.title)}` : `New results in ${challengeName(challenge.title)}`;

// ── Things without a photo, and results ───────────────────────────────────────

/** "3 of your landmarks have no photo yet". */
export function unprovedWords(challenge, total) {
  const words = CHALLENGE_MEASURES[challenge.measure];
  const noun = total === 1 ? words?.one : words?.many;
  return total === 1 ? `1 of your ${words?.many ?? 'things'} has no photo yet` : `${total} of your ${noun ?? 'things'} have no photo yet`;
}

/** Your final place: "You won!", "2nd of 6". */
export function resultWords(result) {
  if (!result) return '';
  if (result.medal === 'GOLD') return 'You won!';
  return `${ordinal(result.rank)} of ${result.memberCount}`;
}

/** The win's heading in the celebration. */
export const wonTitle = (challenge) => `You won ${challengeName(challenge.title)}!`;

export const PROOF_WORDS = Object.freeze({
  add: 'Add a result',
  tick: 'Tick it off',
  note: 'A few words (optional)',
  amount: 'How many',
  shown: 'The photo shows to everyone in this challenge, never where it was taken.',
  noteMax: CHALLENGE_LIMITS.note,
});

// ── How challenges work (the page's questions; 20 Dec 2026, the user: "the challenges page will
// need a faq on how they works and how to use them"). Every answer true of what's built ──────

export const CHALLENGE_QUESTIONS = Object.freeze([
  {
    id: 'faq-challenges-what',
    question: 'What can a challenge count?',
    answer:
      'Almost anything. From your maps: countries, new countries, landmarks, World Heritage Sites, capital cities, Life’s One Shots, your bucket list, flights, distance travelled and days away. Or your own results, such as dives or festivals, each with a photo. Or a list of things to do, such as a zipline or the Mongol Rally, each ticked off with a photo.',
  },
  {
    id: 'faq-challenges-start',
    question: 'How do I start one, and how do my friends join?',
    answer:
      'Start a challenge on this page: give it a title, choose what counts and when, and the map that counts for you. Then send your friends its link. They choose a map of their own to count, and they’re in. Up to 50 people can be in one challenge.',
  },
  {
    id: 'faq-challenges-when',
    question: 'Dates or all time: what’s the difference?',
    answer:
      'A challenge with dates counts what happened between its first and last day, up to two years apart, and then finishes. An all-time one counts everything on your map, so it starts with all your travels so far. It runs until someone reaches its target, or its starter finishes it.',
  },
  {
    id: 'faq-challenges-score',
    question: 'Where does my score come from?',
    answer:
      'From the map that counts for you, wherever it can: your photos, trips, ticks, One Shots, bucket list and flight log. Add a photo, finish a trip or tick a landmark, and your score moves by itself. For your own results and lists, you add each one with a photo.',
  },
  {
    id: 'faq-challenges-proof',
    question: 'What counts as proof, and who sees my photos?',
    answer:
      'A photo on the map that counts for you. For your own results and lists, each one needs a photo, and everyone in the challenge sees it, never where it was taken. For everything else, the board says how much of each person’s score has a photo, and your own photos stay on your map.',
  },
  {
    id: 'faq-challenges-ticks',
    question: 'Do the places I ticked by hand count?',
    answer:
      'Yes, unless the challenge’s starter chose to count only what has a photo. The challenge lists what of yours has no photo yet, and each one opens its place on your map, so you can add one.',
  },
  {
    id: 'faq-challenges-updates',
    question: 'How often does the leaderboard change?',
    answer:
      'Whenever anyone looks at it, it’s worked out again from everyone’s maps, and once a day besides. When you come back, it says what changed since you last looked: your place, who scored, who joined and the new photos. Your challenges list and your map show it too.',
  },
  {
    id: 'faq-challenges-final',
    question: 'When are the results final?',
    answer:
      'A challenge with dates keeps counting for 7 days after its last day, as the photos of the last few days often go on later. Then its results are fixed. An all-time challenge finishes when someone reaches its target once at least two of you are in it, or when its starter finishes it.',
  },
  {
    id: 'faq-challenges-winner',
    question: 'What does the winner get?',
    answer:
      'Gold, silver and bronze for the first three places, when at least two people are counting and the score isn’t nought. The winner’s map earns a badge for challenges won, at 1, 3, 10 and 25 wins, and anyone can share a picture of their medal.',
  },
  {
    id: 'faq-challenges-change',
    question: 'Can I change the map that counts, or leave?',
    answer:
      'Yes, any time before it finishes: choose another map you own or edit, or leave it. The person who started it can change its title, dates, target and rules, and delete it, but not what it counts.',
  },
  {
    id: 'faq-challenges-privacy',
    question: 'What do my friends see of my map?',
    answer:
      'Your name, your score and the photos you add as proof. Never your map, your places or where a photo was taken.',
  },
]);
