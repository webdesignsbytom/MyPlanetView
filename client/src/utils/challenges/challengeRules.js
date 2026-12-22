// Friends challenges' rules (docs/API.md "Friends challenges"; docs/JOBS.md job 23): the
// server's utils/challenges.js copied (a test compares them), for the start form and mock mode.
// Days are "YYYY-MM-DD" strings here (the server's are Dates); UTC, both ends included. Pure.
import { ONE_SHOT_BY_KEY, ONE_SHOT_LISTS } from '@/utils/oneShots/oneShotItems';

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
export const PROOF_MEASURES = Object.freeze(['OWN_RESULTS', 'CHECKLIST']);
export const CHALLENGE_MEASURES = Object.freeze([...MAP_MEASURES, ...PROOF_MEASURES]);
export const DATED_ONLY_MEASURES = Object.freeze(['NEW_COUNTRIES']);
export const isProofMeasure = (measure) => PROOF_MEASURES.includes(measure);

export const CHALLENGE_LIMITS = Object.freeze({
  title: 80,
  target: 500,
  days: 730,
  members: 50,
  perUser: 30,
  items: 30,
  itemTitle: 80,
  resultName: 30,
  note: 200,
  amount: 10_000,
  proofsPerPerson: 500,
  proofsShown: 60,
  unprovedShown: 20,
});

const TARGET_MAX = Object.freeze({
  DISTANCE: 1_000_000,
  DAYS_AWAY: 10_000,
  OWN_RESULTS: 100_000,
  FLIGHTS: 10_000,
  LANDMARKS: 2_000,
  WORLD_HERITAGE: 2_000,
});
export const targetMax = (measure) => TARGET_MAX[measure] ?? CHALLENGE_LIMITS.target;

export const FINAL_COUNT_DAYS = 7;

const DAY_MS = 24 * 60 * 60 * 1000;
const DAY = /^\d{4}-\d{2}-\d{2}$/;
const dayStart = (day) => new Date(`${String(day).slice(0, 10)}T00:00:00.000Z`);
/** A real calendar day "YYYY-MM-DD". */
export const isValidDay = (text) => typeof text === 'string' && DAY.test(text) && dayStart(text).toISOString().startsWith(text);
/** "2027-01-31" for a day or a moment; null for none. */
export const dayKey = (value) => (value ? new Date(value).toISOString().slice(0, 10) : null);

export const isAllTime = (challenge) => !challenge.startsOn;

export const challengeWindow = ({ startsOn, endsOn }) =>
  startsOn ? { from: dayStart(startsOn), before: new Date(dayStart(endsOn).getTime() + DAY_MS) } : null;

export const finalCountEnds = (challenge) => (challenge.endsOn ? new Date(dayStart(challenge.endsOn).getTime() + (1 + FINAL_COUNT_DAYS) * DAY_MS) : null);

export const finalResultsOn = (challenge) => (challenge.endsOn ? dayKey(new Date(finalCountEnds(challenge).getTime() - DAY_MS)) : null);

export function challengeStatus(challenge, now = new Date()) {
  if (challenge.settledAt) return 'ENDED';
  const window = challengeWindow(challenge);
  if (!window) return 'RUNNING';
  if (now < window.from) return 'UPCOMING';
  if (now < window.before) return 'RUNNING';
  return now < finalCountEnds(challenge) ? 'FINAL_COUNT' : 'ENDED';
}

export const dueToSettle = (challenge, now = new Date()) => !challenge.settledAt && !isAllTime(challenge) && now >= finalCountEnds(challenge);
export const isOpen = (challenge, now = new Date()) => ['UPCOMING', 'RUNNING'].includes(challengeStatus(challenge, now));
export const takesProofs = (challenge, now = new Date()) => ['RUNNING', 'FINAL_COUNT'].includes(challengeStatus(challenge, now));

export const effectiveTarget = (challenge, itemCount = 0) =>
  challenge.target ?? (challenge.measure === 'CHECKLIST' && itemCount > 0 ? itemCount : null);

export const inWindow = (at, window) => !window || (at != null && new Date(at) >= window.from && new Date(at) < window.before);

/** The server's settlesByTarget: all time, a target someone reached, and two people counting. */
export const settlesByTarget = (challenge, target, rows) =>
  isAllTime(challenge) && Boolean(target) && rows.filter((row) => row.counting).length >= 2 && rows.some((row) => row.reachedAt);

/** The server's proofPhotoCounts: a photo, shown, on the map that counts, in the dates. */
export const proofPhotoCounts = (photo, mapId, window = null) =>
  Boolean(photo) && Boolean(mapId) && photo.mapId === mapId && photo.kind === 'PHOTO' && !photo.hidden && inWindow(photo.shotAt, window);

/**
 * The photo list's dates for a challenge's proof picker (`shotFrom` its first day, `shotTo` the
 * day after its last), so only photos that can count are offered; {} all time.
 */
export const proofPhotoDates = (challenge) => {
  const window = challenge?.startsOn && challenge?.endsOn ? challengeWindow(challenge) : null;
  return window ? { shotFrom: dayKey(window.from), shotTo: dayKey(window.before) } : {};
};

/** The server's standing: `{ count, provedCount, reached, reachedAt }` from `[{ at, amount, proved }]`. */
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

/** The server's rankMembers: the first to the target first, then by count; ties share a rank. */
export function rankMembers(rows) {
  const placed = [...rows].sort((a, b) => {
    if (a.reachedAt && b.reachedAt) return a.reachedAt - b.reachedAt || b.count - a.count;
    if (a.reachedAt || b.reachedAt) return a.reachedAt ? -1 : 1;
    return b.count - a.count;
  });
  const same = (a, b) => (a.reachedAt?.getTime() ?? null) === (b.reachedAt?.getTime() ?? null) && a.count === b.count;
  let previous = null;
  return placed.map((row, i) => {
    const rank = previous && same(row, previous.row) ? previous.rank : i + 1;
    previous = { row, rank };
    return { ...row, rank };
  });
}

const MEDALS = Object.freeze({ 1: 'GOLD', 2: 'SILVER', 3: 'BRONZE' });

export function withMedals(rows) {
  const enough = rows.filter((row) => row.counting).length >= 2;
  return rows.map((row) => ({ ...row, medal: enough && row.count > 0 ? (MEDALS[row.rank] ?? null) : null }));
}

export const countsByUser = (rows) => Object.fromEntries(rows.map((row) => [row.userId, row.count]));

/** The server's boardNews. */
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

/** The server's listNews. */
export function listNews(entry, others, newProofs = 0) {
  if (!entry.seenAt) return null;
  const seen = entry.seenCounts && typeof entry.seenCounts === 'object' ? entry.seenCounts : {};
  const counts = others.some((o) => o.userId !== entry.userId && (seen[o.userId] === undefined ? new Date(o.joinedAt) > new Date(entry.seenAt) : o.count !== seen[o.userId]));
  const mineBefore = seen[entry.userId];
  const mineMoved = mineBefore !== undefined && entry.count !== mineBefore;
  const rankMoved = !mineMoved && entry.rank != null && entry.seenRank != null && entry.rank !== entry.seenRank;
  return counts || rankMoved || newProofs > 0 ? { rankBefore: entry.seenRank ?? null, rankNow: entry.rank ?? null } : null;
}

// The server's sanitizeText, as far as a form needs: no tags, one line
const cleanLine = (value, max) => {
  if (typeof value !== 'string') return null;
  const text = value.replace(/<[^>]*>/g, '').replace(/\s+/g, ' ').trim();
  return text && text.length <= max ? text : null;
};

/** The server's parseChallengeItems. -> `[{ title, oneShotKey }]`, or null */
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
    const title =
      given.title === undefined || given.title === null || given.title === ''
        ? oneShotKey
          ? ONE_SHOT_BY_KEY.get(oneShotKey).name
          : null
        : cleanLine(given.title, CHALLENGE_LIMITS.itemTitle);
    if (!title) return null;
    items.push({ title, oneShotKey });
  }
  return items;
}

/** The server's parseChallengeInput, its days as "YYYY-MM-DD". -> `{ ok, data, items? }` or `{ ok: false, message }` */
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
      if (!isValidDay(body[field])) return { ok: false, message: 'challengeInvalid' };
      data[field] = body[field];
    }
    const startsOn = data.startsOn ?? existing?.startsOn;
    const endsOn = data.endsOn ?? existing?.endsOn;
    const days = Math.round((dayStart(endsOn) - dayStart(startsOn)) / DAY_MS);
    if (days < 0 || days > CHALLENGE_LIMITS.days) return { ok: false, message: 'challengeDates' };
  }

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

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const isId = (value) => typeof value === 'string' && (UUID.test(value) || /^[a-z0-9][a-z0-9-]{2,80}$/i.test(value));

/** The server's parseProofInput (mock mode's ids aren't all UUIDs, so any id-like text passes). */
export function parseProofInput(body, measure) {
  if (!body || typeof body !== 'object' || Array.isArray(body) || !isId(body.photoId)) return { ok: false, message: 'challengeProofInvalid' };
  let note = null;
  if (body.note !== undefined && body.note !== null && body.note !== '') {
    note = cleanLine(body.note, CHALLENGE_LIMITS.note);
    if (!note) return { ok: false, message: 'challengeProofInvalid' };
  }
  if (measure === 'CHECKLIST') {
    if (!isId(body.itemId) || (body.amount !== undefined && body.amount !== null)) return { ok: false, message: 'challengeProofInvalid' };
    return { ok: true, data: { photoId: body.photoId, itemId: body.itemId, amount: null, note } };
  }
  if (measure !== 'OWN_RESULTS' || (body.itemId !== undefined && body.itemId !== null)) return { ok: false, message: 'challengeProofInvalid' };
  const amount = body.amount === undefined || body.amount === null || body.amount === '' ? 1 : body.amount;
  if (!Number.isInteger(amount) || amount < 1 || amount > CHALLENGE_LIMITS.amount) return { ok: false, message: 'challengeProofInvalid' };
  return { ok: true, data: { photoId: body.photoId, itemId: null, amount, note } };
}
