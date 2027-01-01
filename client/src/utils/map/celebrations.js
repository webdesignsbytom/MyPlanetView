// The celebration screen (components/map/celebration/CelebrationDialog.jsx; 24 Nov 2026, the
// user's wish): stars, the place's little 3D model and its passport stamp, when a landmark is
// newly stamped in the map's passport (ticked "been here", or a photo's match confirmed) or a
// country is newly marked visited or lived in from its ticket, and when a stamp completes a
// country, every one of its landmarks stamped (15 Dec 2026). The viewer's setting
// `showCelebrations` (on unless turned off, in Settings, Help) says whether it shows.
import { countsAsVisited } from './visitStatus';
import { withThe } from './travelStatWords';

/** A country's status change worth celebrating: into visited or lived in, from neither. */
export const celebratesVisit = (before, after) => countsAsVisited(after) && !countsAsVisited(before);

/** A landmark worth celebrating: one the passport hadn't stamped yet (by a photo or a tick). */
export const celebratesStamp = (landmarkId, stamped) => Boolean(landmarkId) && !stamped?.has(landmarkId);

/**
 * Whether stamping `landmarkId` completes its place (15 Dec 2026, the user's wish: "after
 * completing all the items from a country ... another animation"): every one of the place's
 * landmarks (`placeLandmarks`, the place's list) stamped, this one with those stamped before
 * (`stamped`, a Set of ids: a photo or a tick). The country collection's gold, as the server
 * counts it.
 */
export const completesPlace = (landmarkId, placeLandmarks, stamped) =>
  Boolean(landmarkId) &&
  (placeLandmarks || []).some((l) => l.id === landmarkId) &&
  placeLandmarks.every((l) => l.id === landmarkId || Boolean(stamped?.has(l.id)));

/**
 * The place whose outline a celebration draws (CelebrationOutline), or null: a country's and a
 * place completed, and a bucket list tick with a place, its photo or none (21 Dec 2026, the
 * user's choice: the outline always, the photo beside it).
 */
export function celebrationOutlineCode(celebration) {
  if (celebration?.kind === 'country' || celebration?.kind === 'complete') return celebration.code || null;
  if (celebration?.kind === 'bucket') return celebration.countryCode || null;
  return null;
}

/** Today as YYYY-MM-DD in the viewer's own time zone: the day a tick stamps. */
export const todayDay = (date = new Date()) =>
  `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;

// The words over the name (a country's are in its heading: countryCelebrationTitle)
export const CELEBRATION_KICKERS = { landmark: 'Been here!', seen: 'Seen it!', done: 'Done it!', bucket: 'Ticked off!', complete: 'Well done!' };

const STAMP_WORDS = { LIVED: 'residence stamp', VISITED: 'entry stamp' };
const capitalised = (text) => text.charAt(0).toUpperCase() + text.slice(1);
// "the United Kingdom" (the stats' and emails' rule), and the places only the map has: the
// poles and the Azores
const placeWithThe = (name) => (/(^Azores| Pole)$/.test(name) ? `the ${name}` : withThe(name));

/** A country's heading (24 Nov 2026, the user's wish): "You visited France!", "You lived in the United Kingdom!". */
export const countryCelebrationTitle = (name, status) => `${status === 'LIVED' ? 'You lived in' : 'You visited'} ${placeWithThe(name)}!`;

/**
 * A country's words, named (24 Nov 2026, the user's wish): "France now has its own page in your
 * passport, with its entry stamp." Undated, how to date the stamp too.
 */
export const countryCelebrationText = (name, status, dated) =>
  `${capitalised(placeWithThe(name))} now has its own page in your passport, with its ${STAMP_WORDS[status] || STAMP_WORDS.VISITED}.` +
  (dated ? '' : ' Add the day you first went on its ticket, and the stamp is dated.');

// The boarding pass (22 Dec 2026, the user's pick from the design lab: components/map/celebration/
// CelebrationPass.jsx). What it prints along its top, after "Boarding pass" (a One Shot's prints
// its list instead): what happened, or for a bucket list tick where it's from, as the words over
// its name say "Ticked off!"
const PASS_LABELS = { landmark: 'Arrived', country: 'Arrived', bucket: 'Bucket list', complete: 'Completed' };

/** "Boarding pass · Arrived". */
export const passLabel = (kind) => `Boarding pass · ${PASS_LABELS[kind] || PASS_LABELS.country}`;

/**
 * A place as a ticket prints its destination: "Greenland · GL". Never the codes only the map has,
 * from ISO's user-assigned range (the poles, the UK's nations, the regions, Kosovo): the name alone.
 */
export const destinationWords = (code, name) => (code && !/^[XQ]/.test(code) ? `${name} · ${code}` : name || '');

/** A place's page in the passport: "France’s page", "the Netherlands’ page" (`capital`: "The …"). */
export function passportPageOf(name, { capital = false } = {}) {
  const place = placeWithThe(name);
  const page = `${/s$/.test(place) ? `${place}’` : `${place}’s`} page`;
  return capital ? capitalised(page) : page;
}

/** A country's words on the pass's stub: "Its own page is in your passport now, with its entry stamp." */
export const countryPassWords = (status) => `Its own page is in your passport now, with its ${STAMP_WORDS[status] || STAMP_WORDS.VISITED}.`;

/**
 * A landmark's words on the pass's stub: "Stamped in your passport, on France’s page.", and when
 * the tick marked its country visited too (`newPlaceName`), that it's on the map now.
 */
export function landmarkPassWords(placeName, newPlaceName) {
  if (newPlaceName) return `Stamped in your passport. ${capitalised(placeWithThe(newPlaceName))} is on your map now, with its own page.`;
  return placeName ? `Stamped in your passport, on ${passportPageOf(placeName)}.` : 'Stamped in your passport.';
}

/**
 * Which of the pass's facts (two to a row) take the whole row: a `wide` one, and one that would
 * otherwise stand alone in its row. -> a boolean per fact
 */
export function factSpans(facts) {
  let column = 0;
  return facts.map((fact, i) => {
    const next = facts[i + 1];
    const span = Boolean(fact.wide) || (column === 0 && (!next || Boolean(next.wide)));
    column = span ? 0 : (column + 1) % 2;
    return span;
  });
}

/** A place completed (15 Dec 2026, the user's wish): "You completed Iceland!". */
export const completionTitle = (name) => `You completed ${placeWithThe(name)}!`;

/** Its words, under the heading: "All 3 of its landmarks are stamped in your passport: gold for Iceland." */
export const completionText = (name, total) =>
  `${total === 1 ? 'Its one landmark is' : total === 2 ? 'Both its landmarks are' : `All ${total} of its landmarks are`} stamped in your passport: gold for ${placeWithThe(name)}.`;

// A small string hash (FNV-1a): the stars are the same each time for the same place
function hashOf(text) {
  let hash = 2166136261;
  for (const char of String(text)) {
    hash ^= char.codePointAt(0);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0;
}

// The stars' inks, in turn (the poster's gold, cream, red and orange)
export const STAR_INKS = ['text-poster-gold-light', 'text-poster-cream', 'text-poster-red', 'text-poster-orange'];

/**
 * The stars that burst out from behind the picture: `count` of them evenly round the circle,
 * each nudged off its line, flying `distance` (rem) out with its own size (rem), spin, delay
 * (ms) and ink, worked out from `seed` (never Math.random, so the same place bursts the same
 * way). `x` and `y` are where each one ends up from the middle.
 */
// A little generator (xorshift) from `seed`, so each star's or paper's numbers differ
function seededRandom(seed) {
  let state = hashOf(seed) || 1;
  return () => {
    state ^= state << 13;
    state ^= state >>> 17;
    state ^= state << 5;
    return (state >>> 0) / 4294967296;
  };
}

export function burstStars(seed, count = 18) {
  const next = seededRandom(seed);
  return Array.from({ length: count }, (_, index) => {
    const angle = ((index + next() * 0.6 - 0.3) / count) * Math.PI * 2;
    const distance = 7 + next() * 7;
    return {
      id: index,
      x: Math.round(Math.cos(angle) * distance * 100) / 100,
      y: Math.round(Math.sin(angle) * distance * 100) / 100,
      size: Math.round((0.7 + next() * 1.1) * 100) / 100,
      spin: Math.round(next() * 360 - 180),
      delay: Math.round(next() * 260),
      ink: STAR_INKS[index % STAR_INKS.length],
    };
  });
}

// The confetti's papers, in turn: the site's gold and cream, and the map's own colours
export const CONFETTI_INKS = ['bg-poster-gold-light', 'bg-atlas-gold', 'bg-poster-cream', 'bg-map-visit-1', 'bg-map-visit-3', 'bg-map-visit-5', 'bg-map-visit-6'];

/**
 * The confetti falling over the screen as the plane lands (24 Dec 2026, the user's pick from the
 * celebration lab): `count` papers, each from its own place along the top (`left`, per cent),
 * after its own `delay` (ms), falling for `duration` (ms), drifting sideways `drift` (rem) and
 * turning `spin` (degrees) as it goes, fluttering every `flutter` (ms); `width` (rem), a round
 * one or a strip, and its ink. Worked out from `seed`, never Math.random.
 */
// How many papers, and over how long they start falling (ms): a second longer than the 1.4 s it
// was, with more papers so it is as thick all the way (25 Dec 2026, the user's wish: "i want the
// confetti to go on longer, adding more confetti so it adds another second")
export const CONFETTI_COUNT = 155;
export const CONFETTI_SPREAD_MS = 2400;
export function confettiPieces(seed, count = CONFETTI_COUNT) {
  const next = seededRandom(`confetti-${seed}`);
  return Array.from({ length: count }, (_, id) => ({
    id,
    left: Math.round(next() * 1000) / 10,
    delay: Math.round(next() * CONFETTI_SPREAD_MS),
    duration: Math.round(2600 + next() * 1800),
    drift: Math.round((next() * 2 - 1) * 60) / 10,
    spin: Math.round((next() * 2 - 1) * 720),
    flutter: Math.round(380 + next() * 420),
    width: Math.round((0.6 + next() * 0.5) * 100) / 100,
    round: next() < 0.25,
    ink: CONFETTI_INKS[id % CONFETTI_INKS.length],
  }));
}

/**
 * When each part of a celebration comes in, in seconds from when it opens (24 Dec 2026: the
 * landing, the user's pick from the celebration lab, for a country and a landmark; then "the
 * last 3. obviously they dont all need the plane landing, but we want the same basic style").
 * Each opens with its own move, the picture first: a country's plane landing (`picture`: when it
 * lands), a landmark's pin dropping and the landmark springing up out of the ground (25 Dec 2026,
 * the user's pick from the lab, in place of the plane),
 * a One Shot's print dropping in and developing, a bucket list tick drawn over its picture,
 * a place completed filling with gold to the top. Then the rings go out from it (`rings`), the
 * confetti falls (`confetti`) and the stars burst (`stars`). A One Shot has no rings: a shine
 * runs across its photo and sparkles catch its print's corners (`glint`; 25 Dec 2026, the user's
 * pick from the lab: "the circles that expand are terrible and dont really make sense"). The stamp, or the medal, comes down
 * on the pass a second after the pass starts sliding in, whatever else is still coming
 * (`stamp`; 25 Dec 2026, the user's wish: "on all celebrations the stamp needs to active its
 * animation earlier. Like 1 second into the panel opening"). styles/celebration.css draws each
 * move.
 */
// When the pass starts sliding in (styles/celebration.css, .celebration-pass-in), and its stamp
export const CELEBRATION_PASS_IN_S = 0.3;
export const CELEBRATION_STAMP_S = CELEBRATION_PASS_IN_S + 1;
export const CELEBRATION_TIMING = Object.freeze({
  country: Object.freeze({ picture: 1.6, rings: 1.55, confetti: 1.6, stars: 1.65, stamp: CELEBRATION_STAMP_S }),
  landmark: Object.freeze({ picture: 0.6, rings: 0.55, confetti: 0.7, stars: 0.75, stamp: CELEBRATION_STAMP_S }),
  oneShot: Object.freeze({ picture: 0.85, glint: 1, confetti: 0.95, stars: 1, stamp: CELEBRATION_STAMP_S }),
  bucket: Object.freeze({ picture: 1.35, rings: 1.35, confetti: 1.4, stars: 1.45, stamp: CELEBRATION_STAMP_S }),
  complete: Object.freeze({ picture: 1.35, rings: 1.35, confetti: 1.4, stars: 1.45, stamp: CELEBRATION_STAMP_S }),
});
