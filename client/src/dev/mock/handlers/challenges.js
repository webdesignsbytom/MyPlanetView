// Mock mode only: friends challenges (docs/API.md, "Friends challenges"; docs/history/HISTORY.md job 23), as
// the server's controllers/challenges.js: the challenges you're in (from the kept standings,
// with "since you last looked"), one's board (names, counts and the proofs people link), starting
// one of any kind, joining by its link, the map that counts, proofs, "seen", finishing an all-time
// one, leaving, and the starter's changes. Boards are ../challenges.js.
import { fail, nothingToChange, ok, raw, route } from '../mockAdapter';
import { formatShareCode, getDb, me, newId, newShareCode, normaliseShareCode, session } from '../store';
import {
  CHALLENGE_LIMITS,
  boardNews,
  challengeStatus,
  challengeWindow,
  countsByUser,
  effectiveTarget,
  finalResultsOn,
  inWindow,
  isAllTime,
  isOpen,
  isProofMeasure,
  listNews,
  parseChallengeInput,
  parseProofInput,
  proofPhotoCounts,
  takesProofs,
} from '@/utils/challenges/challengeRules';
import { canCountMap, challengeBoard, challengeResults, challengeThings, proofPhoto, unprovedFor } from '../challenges';
import { photoUrls } from '../views';
import { HOUR_MS } from '@/utils/functions/time';

// The server's words (utils/responses/responses.js)
const MESSAGES = {
  notFound: "That challenge doesn't exist, or you're not in it.",
  challengeInvalid: 'Check the challenge: a title of 1 to 80 characters, what it counts, and a first and last day (YYYY-MM-DD) or all time.',
  challengeDates: 'The last day must be on or after the first, and a challenge can last up to two years.',
  challengeMeasureFixed: "What a challenge counts can't change once it's made.",
  challengeKindFixed: 'A challenge with dates keeps its dates, and an all-time one stays all time.',
  challengeNeedsDates: 'New countries need a first and last day to count between.',
  challengeTarget: 'Check the target: a whole number, at most what the challenge can count (for a list, its number of things).',
  challengeResultName: 'Say what’s counted, in 1 to 30 characters ("dives", "km cycled").',
  challengeItemsInvalid: 'A list needs 1 to 30 things to do, each up to 80 characters.',
  challengeItemsFixed: 'Someone has ticked off a thing already, so the list can’t change now.',
  challengeSettled: 'This challenge has finished, so it can’t change.',
  challengeNotAllTime: 'Only an all-time challenge is finished by hand; one with dates finishes after its last day.',
  challengeNotTakingProofs: 'This challenge isn’t counting right now.',
  challengeProofInvalid: 'Choose a photo, and for a list the thing it shows, or for a result its number (1 to 10,000).',
  challengeProofPhoto: 'Choose a photo on the map that counts for you, one that isn’t hidden.',
  challengeProofDates: 'That photo was taken outside the challenge’s dates.',
  challengeProofTaken: 'You’ve ticked that one off already.',
  challengeProofsFull: 'You’ve added 500 results to this challenge, the most it takes.',
  challengeProofNotFound: 'That result isn’t in this challenge.',
  mapInvalid: 'Choose one of your maps to count: one you own or edit.',
  linkNotFound: "That challenge link doesn't work. Ask for a new one.",
  full: 'This challenge has 50 people, the most it can have.',
  tooMany: "You're in 30 challenges, the most at once. Leave one to join another.",
  ended: 'This challenge has ended.',
  starterLeaves: 'You started this challenge, so delete it instead of leaving.',
  forbidden: 'You do not have permission to do that.',
  signIn: 'No valid session. Please sign in.',
};

const listOf = (name) => {
  const db = getDb();
  if (!Array.isArray(db[name])) db[name] = [];
  return db[name];
};
const challenges = () => listOf('challenges');
const entries = () => listOf('challengeEntries');
const entryOf = (challengeId, userId) => entries().find((e) => e.challengeId === challengeId && e.userId === userId) || null;
const signedOut = () => (session.signedIn ? null : fail(401, MESSAGES.signIn));

const fields = (challenge, itemCount = 0, now = new Date()) => ({
  id: challenge.id,
  title: challenge.title,
  measure: challenge.measure,
  startsOn: challenge.startsOn ?? null,
  endsOn: challenge.endsOn ?? null,
  allTime: isAllTime(challenge),
  target: challenge.target ?? null,
  aim: effectiveTarget(challenge, itemCount),
  photosOnly: Boolean(challenge.photosOnly),
  oneShotList: challenge.oneShotList ?? null,
  resultName: challenge.resultName ?? null,
  status: challengeStatus(challenge, now),
  finalResultsOn: finalResultsOn(challenge),
  settled: Boolean(challenge.settledAt),
});

const memberView = (row, { userId, challenge, gain = null, aim = null }) => ({
  name: row.name,
  count: row.count,
  provedCount: row.provedCount ?? null,
  rank: row.rank,
  medal: row.medal ?? null,
  reachedTarget: row.reachedAt !== undefined ? Boolean(row.reachedAt) : Boolean(aim) && row.count >= aim,
  counting: Boolean(row.counting ?? row.mapId),
  isYou: row.userId === userId,
  startedIt: row.userId === challenge.createdById,
  gain,
});

// The latest proofs as the people in it see them, never where a photo was taken
function proofViews(db, challenge, userId, countingMapOf) {
  return listOf('challengeProofs')
    .filter((p) => p.challengeId === challenge.id)
    .sort((a, b) => (a.createdAt < b.createdAt ? 1 : a.createdAt > b.createdAt ? -1 : 0))
    .flatMap((p) => {
      const photo = db.photos.find((ph) => ph.id === p.photoId);
      if (!photo || photo.hidden || (photo.kind && photo.kind !== 'PHOTO') || countingMapOf.get(p.userId) !== photo.mapId) return [];
      const urls = photoUrls(photo);
      return [
        {
          id: p.id,
          name: db.users.find((u) => u.id === p.userId)?.name || 'Someone',
          isYou: p.userId === userId,
          itemId: p.itemId ?? null,
          amount: p.amount ?? null,
          note: p.note ?? null,
          addedAt: p.createdAt,
          photo: {
            id: photo.id,
            caption: photo.caption ?? null,
            width: photo.width ?? null,
            height: photo.height ?? null,
            thumbUrl: urls.thumb,
            displayUrl: urls.display ?? urls.thumb,
            takenOn: photo.takenAt ? String(photo.takenAt).slice(0, 10) : null,
          },
        },
      ];
    })
    .slice(0, CHALLENGE_LIMITS.proofsShown);
}

function detail(challenge, userId, { finish = false } = {}) {
  const db = getDb();
  const now = new Date();
  const entry = entryOf(challenge.id, userId) || {};
  const outcome = challengeBoard(db, challenge, { now, finish });
  const things = outcome.board?.things ?? (challenge.measure === 'CHECKLIST' ? challengeThings(db, challenge.id) : []);
  const aim = effectiveTarget(challenge, things.length);
  const rows = outcome.board?.rows ?? [];
  let members;
  let news = null;
  let unproved = { total: 0, items: [] };
  let result = null;
  if (outcome.settled) {
    members = outcome.results.map((r) => memberView(r, { userId, challenge, aim }));
    const mine = outcome.results.find((r) => r.userId === userId);
    result = mine ? { rank: mine.rank, count: mine.count, medal: mine.medal, memberCount: outcome.results.length, seen: Boolean(entry.resultSeenAt) } : null;
  } else {
    const seen = entry.seenCounts && typeof entry.seenCounts === 'object' ? entry.seenCounts : null;
    members = rows.map((r) => {
      const before = seen?.[r.userId];
      // Medals are fixed once it's settled; a live board's places show their own (podiumMedal)
      return memberView({ ...r, medal: null }, { userId, challenge, gain: before !== undefined && r.count > before ? r.count - before : null });
    });
    const newProofs = entry.seenAt
      ? listOf('challengeProofs').filter((p) => p.challengeId === challenge.id && p.userId !== userId && p.createdAt > entry.seenAt).length
      : 0;
    news = boardNews(rows, { userId, seenAt: entry.seenAt, seenRank: entry.seenRank, seenCounts: entry.seenCounts }, { newProofs });
    unproved = unprovedFor(challenge, rows.find((r) => r.userId === userId));
  }
  let items = null;
  if (challenge.measure === 'CHECKLIST') {
    const mine = rows.find((r) => r.userId === userId);
    items = things.map((thing) => ({
      id: thing.id,
      title: thing.title,
      oneShotKey: thing.oneShotKey ?? null,
      doneByYou: Boolean(mine?.items.some((i) => i.key === thing.id)),
      doneCount: rows.filter((r) => r.items.some((i) => i.key === thing.id)).length,
    }));
  }
  const countingMapOf = new Map(rows.filter((r) => r.counting).map((r) => [r.userId, r.mapId]));
  if (outcome.settled) for (const r of outcome.results) if (r.mapId) countingMapOf.set(r.userId, r.mapId);
  const myMap = entry.mapId ? db.maps.find((m) => m.id === entry.mapId) : null;
  return {
    ...fields(challenge, things.length, now),
    joinCode: formatShareCode(challenge.joinCode),
    youStartedIt: challenge.createdById === userId,
    // A map in the bin (db.binnedMaps) is none, as the server's
    myMap: myMap ? { id: myMap.id, name: myMap.name } : null,
    members,
    memberLimit: CHALLENGE_LIMITS.members,
    news,
    items,
    proofs: isProofMeasure(challenge.measure) ? proofViews(db, challenge, userId, countingMapOf) : [],
    unproved,
    result,
  };
}

// The challenge and the caller's place in it, or the reply (404 for anyone not in it)
function ownChallenge(params) {
  const out = signedOut();
  if (out) return { reply: out };
  const challenge = challenges().find((c) => c.id === params.challengeId);
  if (!challenge || !entryOf(challenge.id, me().id)) return { reply: fail(404, MESSAGES.notFound) };
  return { challenge };
}

const byCode = (code) => {
  const normal = normaliseShareCode(code);
  return normal ? challenges().find((c) => c.joinCode === normal) || null : null;
};

const thingCount = (challengeId) => listOf('challengeItems').filter((t) => t.challengeId === challengeId).length;

function putThings(challengeId, items) {
  const db = getDb();
  db.challengeItems = listOf('challengeItems').filter((t) => t.challengeId !== challengeId);
  items.forEach((item, position) => db.challengeItems.push({ id: newId(), challengeId, title: item.title, oneShotKey: item.oneShotKey ?? null, position }));
}

export function registerChallengeRoutes() {
  route('GET', '/api/challenges', () => {
    const out = signedOut();
    if (out) return out;
    const db = getDb();
    const now = new Date();
    const mine = entries()
      .filter((e) => e.userId === me().id)
      .sort((a, b) => (a.joinedAt < b.joinedAt ? 1 : -1));
    // Boards never counted, or kept over an hour ago, counted now (the server refreshes these
    // after its answer; the mock has no "after")
    for (const entry of mine) {
      const challenge = challenges().find((c) => c.id === entry.challengeId);
      const stale = challenge && !challenge.settledAt && (!challenge.countedAt || now - new Date(challenge.countedAt) > HOUR_MS);
      if (stale && challengeStatus(challenge, now) !== 'UPCOMING') challengeBoard(db, challenge, { now });
    }
    const list = mine
      .map((entry) => {
        const challenge = challenges().find((c) => c.id === entry.challengeId);
        if (!challenge) return null;
        const others = entries().filter((e) => e.challengeId === challenge.id);
        const newProofs = entry.seenAt
          ? listOf('challengeProofs').filter((p) => p.challengeId === challenge.id && p.userId !== me().id && p.createdAt > entry.seenAt).length
          : 0;
        const result = listOf('challengeResults').find((r) => r.challengeId === challenge.id && r.userId === me().id);
        return {
          ...fields(challenge, thingCount(challenge.id), now),
          memberCount: others.length,
          myCount: entry.count ?? 0,
          myRank: entry.rank ?? null,
          reachedTarget: Boolean(entry.reachedAt),
          counting: Boolean(entry.mapId) && canCountMap(db, me().id, entry.mapId),
          youStartedIt: challenge.createdById === me().id,
          news: challenge.settledAt ? null : listNews(entry, others.map((o) => ({ userId: o.userId, count: o.count ?? 0, joinedAt: o.joinedAt })), newProofs),
          medal: result?.medal ?? null,
          resultSeen: Boolean(entry.resultSeenAt),
        };
      })
      .filter(Boolean);
    return ok({ challenges: list, perUserLimit: CHALLENGE_LIMITS.perUser });
  });

  route('POST', '/api/challenges', ({ body }) => {
    const out = signedOut();
    if (out) return out;
    const parsed = parseChallengeInput(body);
    if (!parsed.ok) return fail(400, MESSAGES[parsed.message]);
    const db = getDb();
    if (!canCountMap(db, me().id, body?.mapId)) return fail(400, MESSAGES.mapInvalid);
    // Starting one counts towards the person's challenges too (the server's rule)
    if (entries().filter((e) => e.userId === me().id).length >= CHALLENGE_LIMITS.perUser) return fail(409, MESSAGES.tooMany);
    const now = new Date().toISOString();
    const challenge = { id: newId(), ...parsed.data, countedAt: null, settledAt: null, joinCode: newShareCode(), createdById: me().id, createdAt: now };
    challenges().push(challenge);
    entries().push({ challengeId: challenge.id, userId: me().id, mapId: body.mapId, joinedAt: now, count: 0, provedCount: 0, rank: null });
    if (parsed.items) putThings(challenge.id, parsed.items);
    return ok({ challenge: detail(challenge, me().id) }, 201);
  });

  // By the join link (before /:challengeId, as the server mounts them)
  route('GET', '/api/challenges/join/:code', ({ params }) => {
    const challenge = byCode(params.code);
    if (!challenge) return fail(404, MESSAGES.linkNotFound);
    const people = entries().filter((e) => e.challengeId === challenge.id);
    return ok({
      challenge: {
        ...fields(challenge, thingCount(challenge.id)),
        startedBy: people.some((e) => e.userId === challenge.createdById) ? getDb().users.find((u) => u.id === challenge.createdById)?.name || null : null,
        memberCount: people.length,
        full: people.length >= CHALLENGE_LIMITS.members,
        youAreIn: session.signedIn ? people.some((e) => e.userId === me().id) : false,
      },
    });
  });

  route('POST', '/api/challenges/join/:code', ({ params, body }) => {
    const out = signedOut();
    if (out) return out;
    const challenge = byCode(params.code);
    if (!challenge) return fail(404, MESSAGES.linkNotFound);
    if (!isOpen(challenge)) return fail(409, MESSAGES.ended);
    const db = getDb();
    if (!canCountMap(db, me().id, body?.mapId)) return fail(400, MESSAGES.mapInvalid);
    if (entryOf(challenge.id, me().id)) return ok({ challenge: detail(challenge, me().id) });
    if (entries().filter((e) => e.challengeId === challenge.id).length >= CHALLENGE_LIMITS.members) return fail(409, MESSAGES.full);
    if (entries().filter((e) => e.userId === me().id).length >= CHALLENGE_LIMITS.perUser) return fail(409, MESSAGES.tooMany);
    entries().push({ challengeId: challenge.id, userId: me().id, mapId: body.mapId, joinedAt: new Date().toISOString(), count: 0, provedCount: 0, rank: null });
    return ok({ challenge: detail(challenge, me().id) }, 201);
  });

  route('GET', '/api/challenges/:challengeId', ({ params }) => {
    const { challenge, reply } = ownChallenge(params);
    return reply || ok({ challenge: detail(challenge, me().id) });
  });

  route('PATCH', '/api/challenges/:challengeId', ({ params, body }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    if (challenge.createdById !== me().id) return fail(403, MESSAGES.forbidden);
    if (challenge.settledAt) return fail(409, MESSAGES.challengeSettled);
    // As the server's CHALLENGE_CHANGE_FIELDS
    const nothing = nothingToChange(body, ['title', 'startsOn', 'endsOn', 'target', 'photosOnly', 'resultName', 'items', 'measure', 'allTime', 'oneShotList']);
    if (nothing) return nothing;
    const hasProofs = listOf('challengeProofs').some((p) => p.challengeId === challenge.id);
    const parsed = parseChallengeInput(body, { existing: { ...challenge, itemCount: thingCount(challenge.id) }, hasProofs });
    if (!parsed.ok) return fail(parsed.message === 'challengeItemsFixed' ? 409 : 400, MESSAGES[parsed.message]);
    Object.assign(challenge, parsed.data);
    if (parsed.items) putThings(challenge.id, parsed.items);
    return ok({ challenge: detail(challenge, me().id) });
  });

  route('DELETE', '/api/challenges/:challengeId', ({ params }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    if (challenge.createdById !== me().id) return fail(403, MESSAGES.forbidden);
    const db = getDb();
    db.challenges = db.challenges.filter((c) => c.id !== challenge.id);
    db.challengeEntries = db.challengeEntries.filter((e) => e.challengeId !== challenge.id);
    db.challengeItems = listOf('challengeItems').filter((t) => t.challengeId !== challenge.id);
    db.challengeProofs = listOf('challengeProofs').filter((p) => p.challengeId !== challenge.id);
    // Results already settled stay, without their challenge (the win badges count them)
    for (const r of listOf('challengeResults')) if (r.challengeId === challenge.id) r.challengeId = null;
    return raw({ status: 'success', message: 'Challenge deleted.' });
  });

  route('POST', '/api/challenges/:challengeId/reset-link', ({ params }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    if (challenge.createdById !== me().id) return fail(403, MESSAGES.forbidden);
    challenge.joinCode = newShareCode();
    return ok({ challenge: detail(challenge, me().id) });
  });

  route('PATCH', '/api/challenges/:challengeId/me', ({ params, body }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    if (challenge.settledAt) return fail(409, MESSAGES.challengeSettled);
    if (!canCountMap(getDb(), me().id, body?.mapId)) return fail(400, MESSAGES.mapInvalid);
    entryOf(challenge.id, me().id).mapId = body.mapId;
    return ok({ challenge: detail(challenge, me().id) });
  });

  route('DELETE', '/api/challenges/:challengeId/me', ({ params }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    if (challenge.createdById === me().id) return fail(409, MESSAGES.starterLeaves);
    const db = getDb();
    const theirs = (row) => row.challengeId === challenge.id && row.userId === me().id;
    db.challengeEntries = db.challengeEntries.filter((e) => !theirs(e));
    // Their proofs go with them, as the server's deleteChallengeEntry
    db.challengeProofs = listOf('challengeProofs').filter((p) => !theirs(p));
    return raw({ status: 'success', message: 'You’ve left the challenge.' });
  });

  route('POST', '/api/challenges/:challengeId/seen', ({ params }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    const entry = entryOf(challenge.id, me().id);
    const kept = entries().filter((e) => e.challengeId === challenge.id).map((e) => ({ userId: e.userId, count: e.count ?? 0 }));
    Object.assign(entry, {
      seenAt: new Date().toISOString(),
      seenRank: entry.rank ?? null,
      seenCounts: countsByUser(kept),
      ...(challenge.settledAt ? { resultSeenAt: new Date().toISOString() } : {}),
    });
    return raw('', 204);
  });

  route('POST', '/api/challenges/:challengeId/finish', ({ params }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    if (challenge.createdById !== me().id) return fail(403, MESSAGES.forbidden);
    if (challenge.settledAt) return fail(409, MESSAGES.challengeSettled);
    if (!isAllTime(challenge)) return fail(409, MESSAGES.challengeNotAllTime);
    return ok({ challenge: detail(challenge, me().id, { finish: true }) });
  });

  route('POST', '/api/challenges/:challengeId/proofs', ({ params, body }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    if (!isProofMeasure(challenge.measure)) return fail(400, MESSAGES.challengeProofInvalid);
    if (!takesProofs(challenge)) return fail(409, MESSAGES.challengeNotTakingProofs);
    const parsed = parseProofInput(body, challenge.measure);
    if (!parsed.ok) return fail(400, MESSAGES[parsed.message]);
    const db = getDb();
    const entry = entryOf(challenge.id, me().id);
    if (!entry.mapId || !canCountMap(db, me().id, entry.mapId)) return fail(400, MESSAGES.mapInvalid);
    const photo = proofPhoto(db, parsed.data.photoId);
    const window = challengeWindow(challenge);
    if (!proofPhotoCounts(photo, entry.mapId)) return fail(400, MESSAGES.challengeProofPhoto);
    if (!inWindow(photo.shotAt, window)) return fail(400, MESSAGES.challengeProofDates);
    if (parsed.data.itemId && !challengeThings(db, challenge.id).some((t) => t.id === parsed.data.itemId)) return fail(400, MESSAGES.challengeProofInvalid);
    // As the server's createProofInDB: a thing proved by a photo that no longer counts is proved again
    const earlier = parsed.data.itemId
      ? listOf('challengeProofs').find((p) => p.challengeId === challenge.id && p.userId === me().id && p.itemId === parsed.data.itemId)
      : null;
    if (earlier && proofPhotoCounts(proofPhoto(db, earlier.photoId), entry.mapId, window)) return fail(409, MESSAGES.challengeProofTaken);
    if (earlier) db.challengeProofs = listOf('challengeProofs').filter((p) => p.id !== earlier.id);
    const theirs = listOf('challengeProofs').filter((p) => p.challengeId === challenge.id && p.userId === me().id);
    if (theirs.length >= CHALLENGE_LIMITS.proofsPerPerson) return fail(409, MESSAGES.challengeProofsFull);
    listOf('challengeProofs').push({ id: newId(), challengeId: challenge.id, userId: me().id, ...parsed.data, createdAt: new Date().toISOString() });
    return ok({ challenge: detail(challenge, me().id) }, 201);
  });

  route('DELETE', '/api/challenges/:challengeId/proofs/:proofId', ({ params }) => {
    const { challenge, reply } = ownChallenge(params);
    if (reply) return reply;
    const proof = listOf('challengeProofs').find((p) => p.id === params.proofId && p.challengeId === challenge.id);
    if (!proof) return fail(404, MESSAGES.challengeProofNotFound);
    if (proof.userId !== me().id && challenge.createdById !== me().id) return fail(403, MESSAGES.forbidden);
    if (challenge.settledAt) return fail(409, MESSAGES.challengeSettled);
    getDb().challengeProofs = listOf('challengeProofs').filter((p) => p.id !== proof.id);
    return ok({ challenge: detail(challenge, me().id) });
  });
}

/** Results kept for the badges and "Your data" (../challenges.js challengeResults), by person. */
export const resultsOf = (userId) => listOf('challengeResults').filter((r) => r.userId === userId);
export { challengeResults };
