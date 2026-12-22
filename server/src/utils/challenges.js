// Friends challenges (docs/API.md, "Friends challenges"; docs/JOBS.md job 23): the measures,
// the dates a challenge counts (or all time), where it stands, checking an input, the
// leaderboard's order and medals, and "since you last looked". Pure. Days are UTC, both ends
// included. What each measure counts from a map is utils/challengeCounts.js.
import { sanitizeText } from './sanitize.js';
import { isUuid, parseDateOnly } from './travelValidation.js';
import { ONE_SHOT_BY_KEY, ONE_SHOT_LISTS } from './constants/oneShots.js';

// Counted from the map each person picked (utils/challengeCounts.js)
export const MAP_MEASURES = Object.freeze([
  'COUNTRIES',
  'NEW_COUNTRIES',
  'LANDMARKS',
  'WORLD_HERITAGE',
  'CAPITALS',
  'ONE_SHOTS',
  'BUCKET_LIST',
  'FLIGHTS',
  'DISTANCE',
  'DAYS_AWAY',
]);
// Added by each person, a photo as proof each (FriendChallengeProof)
export const PROOF_MEASURES = Object.freeze(['OWN_RESULTS', 'CHECKLIST']);
export const CHALLENGE_MEASURES = Object.freeze([...MAP_MEASURES, ...PROOF_MEASURES]);
// A first visit needs dates to fall in
export const DATED_ONLY_MEASURES = Object.freeze(['NEW_COUNTRIES']);

export const isProofMeasure = (measure) => PROOF_MEASURES.includes(measure);

export const CHALLENGE_LIMITS = Object.freeze({
  title: 80,
  // The usual largest target (each measure's: targetMax)
  target: 500,
  // A challenge lasts at most this many days after its first (two years)
  days: 730,
  // People in one challenge, and challenges one person is in
  members: 50,
  perUser: 30,
  // A list's things, and their titles
  items: 30,
  itemTitle: 80,
  // What an OWN_RESULTS challenge counts ("dives")
  resultName: 30,
  // A proof's few words, a result's number, and how many one person adds to one challenge
  note: 200,
  amount: 10_000,
  proofsPerPerson: 500,
  // The latest proofs a challenge's page shows, and the things without a photo listed
  proofsShown: 60,
  unprovedShown: 20,
});

// The largest target each measure takes (DISTANCE in km; a CHECKLIST's is its things)
const TARGET_MAX = Object.freeze({
  DISTANCE: 1_000_000,
  DAYS_AWAY: 10_000,
  OWN_RESULTS: 100_000,
  FLIGHTS: 10_000,
  LANDMARKS: 2_000,
  WORLD_HERITAGE: 2_000,
});
export const targetMax = (measure) => TARGET_MAX[measure] ?? CHALLENGE_LIMITS.target;

// A challenge with dates keeps counting this many days after its last (photos of the last
// days are uploaded late), then its results are fixed
export const FINAL_COUNT_DAYS = 7;
// A kept standing older than this is refreshed after someone's list of challenges loads
export const STALE_STANDING_MS = 60 * 60 * 1000;

const DAY_MS = 24 * 60 * 60 * 1000;

/** "2027-01-31" for a Date at midnight UTC; null for none. */
export const dayKey = (date) => (date ? new Date(date).toISOString().slice(0, 10) : null);

/** All time: no dates. */
export const isAllTime = (challenge) => !challenge.startsOn;

/** What counts: `{ from, before }`, from the first day's midnight to the day after the last (UTC); null all time. */
export const challengeWindow = ({ startsOn, endsOn }) =>
  startsOn ? { from: new Date(startsOn), before: new Date(new Date(endsOn).getTime() + DAY_MS) } : null;

/** The moment a challenge with dates stops counting (its last day and the 7 days after); null all time. */
export const finalCountEnds = (challenge) =>
  challenge.endsOn ? new Date(new Date(challenge.endsOn).getTime() + (1 + FINAL_COUNT_DAYS) * DAY_MS) : null;

/** The day its results are final on ("Final results on 7 Jan"): the last of the 7 days' count. */
export const finalResultsOn = (challenge) => (challenge.endsOn ? dayKey(new Date(finalCountEnds(challenge).getTime() - DAY_MS)) : null);

/**
 * 'UPCOMING' before the first day, 'RUNNING' through the last, 'FINAL_COUNT' for the 7 days
 * after, then 'ENDED'; settled is always 'ENDED', and all time 'RUNNING' until it's settled.
 */
export function challengeStatus(challenge, now = new Date()) {
  if (challenge.settledAt) return 'ENDED';
  const window = challengeWindow(challenge);
  if (!window) return 'RUNNING';
  if (now < window.from) return 'UPCOMING';
  if (now < window.before) return 'RUNNING';
  return now < finalCountEnds(challenge) ? 'FINAL_COUNT' : 'ENDED';
}

/** Past its 7 days' count and not settled yet. */
export const dueToSettle = (challenge, now = new Date()) =>
  !challenge.settledAt && !isAllTime(challenge) && now >= finalCountEnds(challenge);

/** People can join, and add results, until its last day (never once settled). */
export const isOpen = (challenge, now = new Date()) => ['UPCOMING', 'RUNNING'].includes(challengeStatus(challenge, now));

/** Results can be added while it counts: running, or in its 7 days' count. */
export const takesProofs = (challenge, now = new Date()) => ['RUNNING', 'FINAL_COUNT'].includes(challengeStatus(challenge, now));

/**
 * An all-time challenge with a target ends once someone reaches it, but only once two people
 * count (a map of theirs counting): otherwise one started by someone already past its target
 * ended the moment it was made, before anyone could join. `rows`: `[{ counting, reachedAt }]`.
 */
export const settlesByTarget = (challenge, target, rows) =>
  isAllTime(challenge) && Boolean(target) && rows.filter((row) => row.counting).length >= 2 && rows.some((row) => row.reachedAt);

/**
 * Does a proof's photo still count for its person: a photo (never a video), shown, on the map
 * that counts for them and, with dates, taken in them? One that doesn't (hidden since, deleted,
 * on a map that no longer counts) can be replaced by another for the same thing.
 */
export const proofPhotoCounts = (photo, mapId, window = null) =>
  Boolean(photo) && Boolean(mapId) && photo.mapId === mapId && photo.kind === 'PHOTO' && !photo.hidden && inWindow(photo.shotAt, window);

/** The target that counts: its own, else a list's every thing (`itemCount`). */
export const effectiveTarget = (challenge, itemCount = 0) =>
  challenge.target ?? (challenge.measure === 'CHECKLIST' && itemCount > 0 ? itemCount : null);

/** Is `at` inside `window` (null: all time, everything counts)? */
export const inWindow = (at, window) => !window || (at != null && new Date(at) >= window.from && new Date(at) < window.before);

/**
 * Someone's standing from their counted items (`[{ at, amount, proved }]`): `{ count,
 * provedCount, reached, reachedAt }`. `count` is rounded (distance's km). `reachedAt` is the day
 * of the item that took them to `target`, in the order of their days (undated last); null when
 * not reached, or reached by an undated item (the caller keeps the moment it was first seen).
 */
export function standing(items, target = null) {
  let count = 0;
  let proved = 0;
  for (const item of items) {
    const amount = item.amount ?? 1;
    count += amount;
    if (item.proved) proved += amount;
  }
  let reachedAt = null;
  const reached = Boolean(target) && Math.round(count) >= target;
  if (reached) {
    const ordered = [...items].sort((a, b) => (a.at == null) - (b.at == null) || new Date(a.at ?? 0) - new Date(b.at ?? 0));
    let sum = 0;
    for (const item of ordered) {
      sum += item.amount ?? 1;
      if (Math.round(sum) >= target) {
        reachedAt = item.at ? new Date(item.at) : null;
        break;
      }
    }
  }
  return { count: Math.round(count), provedCount: Math.round(proved), reached, reachedAt };
}

/**
 * The leaderboard: with a target, those who reached it first (earliest first), then the
 * rest by count; without one, by count. Equal places share a rank. `rows` are
 * `{ ...anything, count, reachedAt }`; each comes back with `rank` (1 is first).
 */
export function rankMembers(rows) {
  const placed = [...rows].sort((a, b) => {
    if (a.reachedAt && b.reachedAt) return a.reachedAt - b.reachedAt || b.count - a.count;
    if (a.reachedAt || b.reachedAt) return a.reachedAt ? -1 : 1;
    return b.count - a.count;
  });
  const sameAs = (a, b) => (a.reachedAt?.getTime() ?? null) === (b.reachedAt?.getTime() ?? null) && a.count === b.count;
  let previous = null;
  return placed.map((row, i) => {
    const rank = previous && sameAs(row, previous.row) ? previous.rank : i + 1;
    previous = { row, rank };
    return { ...row, rank };
  });
}

const MEDALS = Object.freeze({ 1: 'GOLD', 2: 'SILVER', 3: 'BRONZE' });

/**
 * Medals for a ranked board (as Vs mode's): the first three places, ties sharing, never for 0,
 * and only when at least two people count (a map of theirs counting). -> the rows with `medal`
 */
export function withMedals(rows) {
  const enough = rows.filter((row) => row.counting).length >= 2;
  return rows.map((row) => ({ ...row, medal: enough && row.count > 0 ? (MEDALS[row.rank] ?? null) : null }));
}

/** Everyone's count as kept for "since you last looked": `{ userId: count }`. */
export const countsByUser = (rows) => Object.fromEntries(rows.map((row) => [row.userId, row.count]));

/**
 * What changed since someone last looked at a challenge, from its board (`rows`: `{ userId,
 * name, count, rank, joinedAt }`) and their entry (`seenAt`, `seenRank`, `seenCounts`), with
 * `newProofs` (others' proofs added since). Null on a first look, or when nothing changed.
 * -> `{ since, rankBefore, rankNow, gains: [{ name, isYou, gain }], joined: [name], newProofs }`
 */
export function boardNews(rows, { userId, seenAt, seenRank, seenCounts }, { newProofs = 0 } = {}) {
  if (!seenAt) return null;
  const seen = seenCounts && typeof seenCounts === 'object' ? seenCounts : {};
  const mine = rows.find((row) => row.userId === userId);
  const gains = [];
  const joined = [];
  for (const row of rows) {
    const before = seen[row.userId];
    if (before === undefined) {
      if (row.joinedAt && new Date(row.joinedAt) > new Date(seenAt) && row.userId !== userId) joined.push(row.name);
      continue;
    }
    if (row.count > before) gains.push({ name: row.name, isYou: row.userId === userId, gain: row.count - before });
  }
  const rankNow = mine?.rank ?? null;
  const rankBefore = seenRank ?? null;
  const changed = (rankBefore !== null && rankNow !== null && rankBefore !== rankNow) || gains.length > 0 || joined.length > 0 || newProofs > 0;
  return changed ? { since: new Date(seenAt).toISOString(), rankBefore, rankNow, gains, joined, newProofs } : null;
}

/**
 * The list's mark for one challenge, from the kept standings: `{ rankBefore, rankNow }` when
 * someone else did something since they last looked (another's count, someone joining, a proof
 * added, their rank moving while their own count stayed), else null. What they did themselves
 * is no news: their own count, and the rank it moved them to. `entry`: theirs, with `userId`
 * and `count`; `others`: everyone's kept `{ userId, count, joinedAt }`.
 */
export function listNews(entry, others, newProofs = 0) {
  if (!entry.seenAt) return null;
  const seen = entry.seenCounts && typeof entry.seenCounts === 'object' ? entry.seenCounts : {};
  const counts = others.some((o) => o.userId !== entry.userId && (seen[o.userId] === undefined ? new Date(o.joinedAt) > new Date(entry.seenAt) : o.count !== seen[o.userId]));
  const mineBefore = seen[entry.userId];
  const mineMoved = mineBefore !== undefined && entry.count !== mineBefore;
  const rankMoved = !mineMoved && entry.rank != null && entry.seenRank != null && entry.rank !== entry.seenRank;
  return counts || rankMoved || newProofs > 0 ? { rankBefore: entry.seenRank ?? null, rankNow: entry.rank ?? null } : null;
}

const cleanLine = (value, max) => {
  if (typeof value !== 'string') return null;
  const text = sanitizeText(value.replace(/\s+/g, ' '), { maxLength: 1000 });
  return text && text.length <= max ? text : null;
};

/**
 * A list's things: `[title | { title?, oneShotKey? }]`, 1 to 30, a One Shot's title its name
 * when none is given. -> `[{ title, oneShotKey }]`, or null when any is wrong
 */
export function parseChallengeItems(value) {
  if (!Array.isArray(value) || value.length < 1 || value.length > CHALLENGE_LIMITS.items) return null;
  const items = [];
  for (const raw of value) {
    const given = typeof raw === 'string' ? { title: raw } : raw && typeof raw === 'object' ? raw : null;
    if (!given) return null;
    let oneShotKey = null;
    if (given.oneShotKey !== undefined && given.oneShotKey !== null) {
      if (!ONE_SHOT_BY_KEY.has(given.oneShotKey)) return null;
      oneShotKey = given.oneShotKey;
    }
    const title = given.title === undefined || given.title === null || given.title === '' ? (oneShotKey ? ONE_SHOT_BY_KEY.get(oneShotKey).name : null) : cleanLine(given.title, CHALLENGE_LIMITS.itemTitle);
    if (!title) return null;
    items.push({ title, oneShotKey });
  }
  return items;
}

/**
 * A challenge's details: `{ title, measure, startsOn?, endsOn?, target?, photosOnly?,
 * oneShotList?, resultName?, items? }` (dates "YYYY-MM-DD"; both null, or `allTime: true`, for
 * all time). With `existing`, only the fields sent are checked: the measure, its One Shots
 * list and dates or all time never change, and a list's things only while no one has ticked
 * one (`hasProofs`). -> `{ ok: true, data, items? }` or `{ ok: false, message }` (an
 * EVENT_MESSAGES key)
 */
export function parseChallengeInput(body, { existing = null, hasProofs = false } = {}) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) return { ok: false, message: 'challengeInvalid' };
  const data = {};
  if (!existing || body.title !== undefined) {
    const title = cleanLine(body.title, CHALLENGE_LIMITS.title);
    if (!title) return { ok: false, message: 'challengeInvalid' };
    data.title = title;
  }

  let measure;
  if (existing) {
    if (body.measure !== undefined && body.measure !== existing.measure) return { ok: false, message: 'challengeMeasureFixed' };
    if (body.oneShotList !== undefined && (body.oneShotList ?? null) !== (existing.oneShotList ?? null)) return { ok: false, message: 'challengeMeasureFixed' };
    measure = existing.measure;
  } else {
    if (!CHALLENGE_MEASURES.includes(body.measure)) return { ok: false, message: 'challengeInvalid' };
    measure = body.measure;
    data.measure = measure;
    if (measure === 'ONE_SHOTS' && body.oneShotList !== undefined && body.oneShotList !== null) {
      if (!ONE_SHOT_LISTS.includes(body.oneShotList)) return { ok: false, message: 'challengeInvalid' };
      data.oneShotList = body.oneShotList;
    } else if (body.oneShotList !== undefined && body.oneShotList !== null) return { ok: false, message: 'challengeInvalid' };
  }

  // The dates, or all time (no dates, or `allTime: true`); which of the two never changes
  const allTime = existing ? isAllTime(existing) : body.allTime === true || (body.startsOn == null && body.endsOn == null);
  if (existing) {
    const datesSent = body.startsOn != null || body.endsOn != null || body.allTime === false;
    const datesDropped = body.allTime === true || body.startsOn === null || body.endsOn === null;
    if (allTime ? datesSent : datesDropped) return { ok: false, message: 'challengeKindFixed' };
  } else if (allTime) {
    if (DATED_ONLY_MEASURES.includes(measure)) return { ok: false, message: 'challengeNeedsDates' };
    data.startsOn = null;
    data.endsOn = null;
  }
  if (!allTime) {
    for (const field of ['startsOn', 'endsOn']) {
      if (existing && body[field] === undefined) continue;
      const day = typeof body[field] === 'string' ? parseDateOnly(body[field]) : { ok: false };
      if (!day.ok || !day.value) return { ok: false, message: 'challengeInvalid' };
      data[field] = day.value;
    }
    const startsOn = data.startsOn ?? (existing ? new Date(existing.startsOn) : null);
    const endsOn = data.endsOn ?? (existing ? new Date(existing.endsOn) : null);
    const days = Math.round((endsOn - startsOn) / DAY_MS);
    if (days < 0 || days > CHALLENGE_LIMITS.days) return { ok: false, message: 'challengeDates' };
  }

  // A list's things
  let items;
  if (body.items !== undefined) {
    if (measure !== 'CHECKLIST') return { ok: false, message: 'challengeInvalid' };
    if (existing && hasProofs) return { ok: false, message: 'challengeItemsFixed' };
    items = parseChallengeItems(body.items);
    if (!items) return { ok: false, message: 'challengeItemsInvalid' };
  } else if (!existing && measure === 'CHECKLIST') return { ok: false, message: 'challengeItemsInvalid' };

  if (!existing || body.target !== undefined) {
    if (body.target === null || body.target === undefined || body.target === '') data.target = null;
    else if (!Number.isInteger(body.target) || body.target < 1 || body.target > targetMax(measure)) return { ok: false, message: 'challengeTarget' };
    else data.target = body.target;
  }
  if (measure === 'CHECKLIST') {
    const itemCount = items?.length ?? existing?.itemCount ?? 0;
    const target = data.target !== undefined ? data.target : existing?.target;
    if (target && target > itemCount) return { ok: false, message: 'challengeTarget' };
  }

  if (body.photosOnly !== undefined) {
    if (typeof body.photosOnly !== 'boolean') return { ok: false, message: 'challengeInvalid' };
    // What people add always has a photo
    data.photosOnly = isProofMeasure(measure) ? false : body.photosOnly;
  } else if (!existing) data.photosOnly = false;

  if (measure === 'OWN_RESULTS') {
    if (!existing || body.resultName !== undefined) {
      const name = cleanLine(body.resultName, CHALLENGE_LIMITS.resultName);
      if (!name) return { ok: false, message: 'challengeResultName' };
      data.resultName = name;
    }
  } else if (body.resultName !== undefined && body.resultName !== null) return { ok: false, message: 'challengeInvalid' };

  return items ? { ok: true, data, items } : { ok: true, data };
}

/** The map that counts for someone: a map id, or a 400 (an EVENT_MESSAGES key). */
export const parseChallengeMapId = (value) => (isUuid(value) ? { ok: true, mapId: value } : { ok: false, message: 'challengeMapInvalid' });

/**
 * A proof: `{ photoId, itemId? (a list's thing), amount? (a result, 1 when left out), note? }`.
 * -> `{ ok: true, data: { photoId, itemId, amount, note } }` or `{ ok: false, message }`
 */
export function parseProofInput(body, measure) {
  if (!body || typeof body !== 'object' || Array.isArray(body) || !isUuid(body.photoId)) return { ok: false, message: 'challengeProofInvalid' };
  let note = null;
  if (body.note !== undefined && body.note !== null && body.note !== '') {
    note = cleanLine(body.note, CHALLENGE_LIMITS.note);
    if (!note) return { ok: false, message: 'challengeProofInvalid' };
  }
  if (measure === 'CHECKLIST') {
    if (!isUuid(body.itemId) || (body.amount !== undefined && body.amount !== null)) return { ok: false, message: 'challengeProofInvalid' };
    return { ok: true, data: { photoId: body.photoId, itemId: body.itemId, amount: null, note } };
  }
  if (measure !== 'OWN_RESULTS' || (body.itemId !== undefined && body.itemId !== null)) return { ok: false, message: 'challengeProofInvalid' };
  const amount = body.amount === undefined || body.amount === null || body.amount === '' ? 1 : body.amount;
  if (!Number.isInteger(amount) || amount < 1 || amount > CHALLENGE_LIMITS.amount) return { ok: false, message: 'challengeProofInvalid' };
  return { ok: true, data: { photoId: body.photoId, itemId: null, amount, note } };
}
