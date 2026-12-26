// Friends challenges (docs/API.md, "Friends challenges"; docs/history/HISTORY.md job 23): starting one,
// the challenges someone's in, a challenge's board, joining by its link, picking the map that
// counts, the proofs people add, "since you last looked", finishing an all-time one, leaving,
// and the starter's changes. Rules in utils/challenges.js, boards in services/travel/challenges.js.
import { DOMAINS, EVENT_MESSAGES, sendDataResponse, sendMessageResponse } from '../utils/responses/responses.js';
import { logEvent } from '../utils/events/logEvent.js';
import { createChallengeEvent } from '../event/travelUtils.js';
import { isUuid } from '../utils/travelValidation.js';
import { runAfterResponse } from '../utils/background.js';
import { formatShareCode, normaliseShareCode } from '../utils/shareCodes.js';
import {
  CHALLENGE_LIMITS,
  boardNews,
  challengeStatus,
  challengeWindow,
  countsByUser,
  dayKey,
  effectiveTarget,
  finalResultsOn,
  inWindow,
  isAllTime,
  isOpen,
  isProofMeasure,
  listNews,
  parseChallengeInput,
  parseChallengeMapId,
  parseProofInput,
  proofPhotoCounts,
  takesProofs,
} from '../utils/challenges.js';
import {
  canCountMap,
  countChallengeItems,
  countMembers,
  countNewProofs,
  createChallengeWithItemsInDB,
  createProofInDB,
  deleteChallengeEntry,
  deleteChallengeInDB,
  deleteProofInDB,
  findChallengeById,
  findChallengeByJoinCode,
  findChallengeEntry,
  findChallengeItems,
  findChallengeMembers,
  findKeptStandings,
  findMapName,
  findMyMedals,
  findOthersProofTimes,
  findProof,
  findProofPhoto,
  findUserEntries,
  hasChallengeProofs,
  joinChallengeInDB,
  mapsStillTheirs,
  markSeenInDB,
  resetJoinCodeInDB,
  setEntryMap,
  updateChallengeWithItemsInDB,
} from '../domain/challenges.js';
import { challengeBoard, proofViews, refreshStale, unprovedFor } from '../services/travel/challenges.js';
import { badRequest, conflict, forbidden, handler, notFound } from './helpers/travel.js';
import { namesAnyField } from '../utils/changeBody.js';

// Every field this change reads: a change naming none of them is refused (utils/changeBody.js)
const CHALLENGE_CHANGE_FIELDS = ['title', 'startsOn', 'endsOn', 'target', 'photosOnly', 'resultName', 'items', 'measure', 'allTime', 'oneShotList'];

const D = DOMAINS.challenges;

/** A challenge's own fields as the API sends them (never who started it by id). */
const challengeFields = (challenge, { itemCount = 0, now = new Date() } = {}) => ({
  id: challenge.id,
  title: challenge.title,
  measure: challenge.measure,
  startsOn: dayKey(challenge.startsOn),
  endsOn: dayKey(challenge.endsOn),
  allTime: isAllTime(challenge),
  target: challenge.target ?? null,
  // The target that counts: its own, else a list's every thing
  aim: effectiveTarget(challenge, itemCount),
  photosOnly: Boolean(challenge.photosOnly),
  oneShotList: challenge.oneShotList ?? null,
  resultName: challenge.resultName ?? null,
  status: challengeStatus(challenge, now),
  finalResultsOn: finalResultsOn(challenge),
  settled: Boolean(challenge.settledAt),
});

// A row of the board as everyone in it sees it: names and counts, never a map or a place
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

/**
 * One challenge, for someone in it: its fields, the link, the board (live, or its results once
 * settled), what changed since they last looked, a list's things, the latest proofs, what of
 * theirs still has no photo, and their result.
 */
async function challengeDetail(challenge, userId, entry, { now = new Date(), finish = false } = {}) {
  const outcome = await challengeBoard(challenge, { now, finish });
  const current = outcome.settled && !challenge.settledAt ? { ...challenge, settledAt: now } : challenge;
  const things = outcome.board?.things ?? (challenge.measure === 'CHECKLIST' ? await findChallengeItems(challenge.id) : []);
  const aim = effectiveTarget(challenge, things.length);
  const [myMapName, newProofs] = await Promise.all([
    entry.mapId ? findMapName(entry.mapId) : null,
    entry.seenAt && !outcome.settled ? countNewProofs([challenge.id], userId, entry.seenAt).then((m) => m.get(challenge.id) ?? 0) : 0,
  ]);

  let members;
  let news = null;
  let unproved = { total: 0, items: [] };
  let items = null;
  let result = null;
  const rows = outcome.board?.rows ?? [];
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
    news = boardNews(rows, { userId, seenAt: entry.seenAt, seenRank: entry.seenRank, seenCounts: entry.seenCounts }, { newProofs });
    unproved = await unprovedFor(challenge, rows.find((r) => r.userId === userId));
  }
  if (challenge.measure === 'CHECKLIST') {
    const doneBy = (thing) => rows.filter((r) => r.items.some((i) => i.key === thing.id));
    const mine = rows.find((r) => r.userId === userId);
    items = things.map((thing) => ({
      id: thing.id,
      title: thing.title,
      oneShotKey: thing.oneShotKey ?? null,
      doneByYou: Boolean(mine?.items.some((i) => i.key === thing.id)),
      doneCount: doneBy(thing).length,
    }));
  }
  const countingMapOf = new Map(rows.filter((r) => r.counting).map((r) => [r.userId, r.mapId]));
  if (outcome.settled && isProofMeasure(challenge.measure)) {
    for (const r of outcome.results) if (r.mapId) countingMapOf.set(r.userId, r.mapId);
  }
  const proofs = isProofMeasure(challenge.measure) ? await proofViews(challenge.id, userId, countingMapOf) : [];
  return {
    ...challengeFields(current, { itemCount: things.length, now }),
    joinCode: formatShareCode(challenge.joinCode),
    youStartedIt: challenge.createdById === userId,
    // A map in the bin (14 Dec 2026) is none: it counts nothing until it's restored
    myMap: entry.mapId && myMapName !== null ? { id: entry.mapId, name: myMapName } : null,
    members,
    memberLimit: CHALLENGE_LIMITS.members,
    news,
    items,
    proofs,
    unproved,
    result,
  };
}

/** The challenge and the caller's place in it, or null (a 404 for anyone not in it). */
async function loadOwnChallenge(req) {
  if (!isUuid(req.params.challengeId)) return null;
  const [challenge, entry] = await Promise.all([findChallengeById(req.params.challengeId), findChallengeEntry(req.params.challengeId, req.user.id)]);
  return challenge && entry ? { challenge, entry } : null;
}

/** Check the map someone wants counted: theirs to count (owned or edited). -> mapId or an answer sent */
async function checkMapChoice(req, res) {
  const parsed = parseChallengeMapId(req.body?.mapId);
  if (!parsed.ok || !(await canCountMap(req.user.id, parsed.mapId))) {
    badRequest(req, res, D, EVENT_MESSAGES.challengeMapInvalid);
    return null;
  }
  return parsed.mapId;
}

// The caller's entry read again (its seen fields), for the answer after a change
const entryOf = (challengeId, userId) => findChallengeEntry(challengeId, userId);

// Mine

/**
 * GET /challenges: every challenge the caller is in, newest joined first, from the kept
 * standings (their count and rank, how many are in, whether anything changed since they last
 * looked, their medal once settled). Boards kept over an hour ago are refreshed after the
 * answer, so the next look is fresh; one never counted is counted first.
 */
export const getMyChallengesHandler = handler(D, 'Get challenges', async (req, res) => {
  const userId = req.user.id;
  const now = new Date();
  let entries = await findUserEntries(userId);
  const neverCounted = entries.filter((e) => !e.challenge.countedAt && !e.challenge.settledAt && challengeStatus(e.challenge, now) !== 'UPCOMING');
  if (neverCounted.length) {
    for (const { challenge } of neverCounted) await challengeBoard(challenge, { now });
    entries = await findUserEntries(userId);
  }
  const ids = entries.map((e) => e.challenge.id);
  const earliestSeen = entries.reduce((min, e) => (e.seenAt && (!min || e.seenAt < min) ? e.seenAt : min), null);
  const [counts, theirs, kept, itemCounts, medals, proofTimes] = await Promise.all([
    countMembers(ids),
    mapsStillTheirs(entries.map((e) => ({ userId, mapId: e.mapId }))),
    findKeptStandings(ids),
    countChallengeItems(ids),
    findMyMedals(ids, userId),
    findOthersProofTimes(ids, userId, earliestSeen),
  ]);
  const challenges = entries.map((entry) => {
    const { challenge } = entry;
    const others = kept.filter((k) => k.challengeId === challenge.id);
    const newProofs = entry.seenAt ? proofTimes.filter((p) => p.challengeId === challenge.id && p.createdAt > entry.seenAt).length : 0;
    return {
      ...challengeFields(challenge, { itemCount: itemCounts.get(challenge.id) ?? 0, now }),
      memberCount: counts.get(challenge.id) ?? 1,
      myCount: entry.count,
      myRank: entry.rank ?? null,
      reachedTarget: Boolean(entry.reachedAt),
      counting: Boolean(entry.mapId) && theirs.has(`${userId}:${entry.mapId}`),
      youStartedIt: challenge.createdById === userId,
      news: challenge.settledAt ? null : listNews(entry, others, newProofs),
      medal: medals.get(challenge.id) ?? null,
      resultSeen: Boolean(entry.resultSeenAt),
    };
  });
  runAfterResponse(refreshStale(entries.map((e) => e.challenge), { now }));
  return sendDataResponse(res, 200, { challenges, perUserLimit: CHALLENGE_LIMITS.perUser });
});

/** POST /challenges `{ title, measure, startsOn?, endsOn?, target?, photosOnly?, oneShotList?, resultName?, items?, mapId }`: the starter is in it, counting mapId. */
export const createChallengeHandler = handler(D, 'Create challenge', async (req, res) => {
  const parsed = parseChallengeInput(req.body);
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES[parsed.message]);
  const mapId = await checkMapChoice(req, res);
  if (!mapId) return undefined;
  const { challenge, tooMany } = await createChallengeWithItemsInDB({
    data: parsed.data,
    items: parsed.items ?? [],
    userId: req.user.id,
    mapId,
    perUserCap: CHALLENGE_LIMITS.perUser,
  });
  if (tooMany) return conflict(req, res, D, EVENT_MESSAGES.challengesPerUserFull);
  logEvent(createChallengeEvent({ user: req.user, action: 'Create Success', id: challenge.id, detail: `measure=${challenge.measure}`, statusCode: 201 }));
  const entry = await entryOf(challenge.id, req.user.id);
  return sendDataResponse(res, 201, { challenge: await challengeDetail(challenge, req.user.id, entry) });
});

// One challenge (people in it only; anyone else gets a 404)

export const getChallengeHandler = handler(D, 'Get challenge', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  return sendDataResponse(res, 200, { challenge: await challengeDetail(own.challenge, req.user.id, own.entry) });
});

/** PATCH /challenges/:challengeId `{ title?, startsOn?, endsOn?, target?, photosOnly?, resultName?, items? }`: the starter only, until it's settled. */
export const updateChallengeHandler = handler(D, 'Update challenge', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  if (own.challenge.createdById !== req.user.id) return forbidden(req, res, D);
  if (own.challenge.settledAt) return conflict(req, res, D, EVENT_MESSAGES.challengeSettled);
  if (!namesAnyField(req.body, CHALLENGE_CHANGE_FIELDS)) return badRequest(req, res, D, EVENT_MESSAGES.nothingToChange);
  const checklist = own.challenge.measure === 'CHECKLIST';
  const [hasProofs, itemCounts] = await Promise.all([
    checklist && req.body?.items !== undefined ? hasChallengeProofs(own.challenge.id) : false,
    checklist ? countChallengeItems([own.challenge.id]) : new Map(),
  ]);
  const existing = { ...own.challenge, itemCount: itemCounts.get(own.challenge.id) ?? 0 };
  const parsed = parseChallengeInput(req.body, { existing, hasProofs });
  if (!parsed.ok) return (parsed.message === 'challengeItemsFixed' ? conflict : badRequest)(req, res, D, EVENT_MESSAGES[parsed.message]);
  const challenge = await updateChallengeWithItemsInDB(own.challenge.id, parsed.data, parsed.items);
  logEvent(createChallengeEvent({ user: req.user, action: 'Update Success', id: challenge.id, detail: [...Object.keys(parsed.data), ...(parsed.items ? ['items'] : [])].join(',') }));
  return sendDataResponse(res, 200, { challenge: await challengeDetail(challenge, req.user.id, own.entry) });
});

/** DELETE /challenges/:challengeId: the starter only; everyone leaves with it (results already settled stay). */
export const deleteChallengeHandler = handler(D, 'Delete challenge', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  if (own.challenge.createdById !== req.user.id) return forbidden(req, res, D);
  await deleteChallengeInDB(own.challenge.id);
  logEvent(createChallengeEvent({ user: req.user, action: 'Delete Success', id: own.challenge.id }));
  return sendMessageResponse(res, 200, 'Challenge deleted.');
});

/** POST /challenges/:challengeId/reset-link: a new join link; the old one stops working. */
export const resetChallengeLinkHandler = handler(D, 'Reset challenge link', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  if (own.challenge.createdById !== req.user.id) return forbidden(req, res, D);
  const challenge = await resetJoinCodeInDB(own.challenge.id);
  logEvent(createChallengeEvent({ user: req.user, action: 'Link Reset Success', id: challenge.id }));
  return sendDataResponse(res, 200, { challenge: await challengeDetail(challenge, req.user.id, own.entry) });
});

/** PATCH /challenges/:challengeId/me `{ mapId }`: which of the caller's maps counts. */
export const setMyChallengeMapHandler = handler(D, 'Set challenge map', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  if (own.challenge.settledAt) return conflict(req, res, D, EVENT_MESSAGES.challengeSettled);
  const mapId = await checkMapChoice(req, res);
  if (!mapId) return undefined;
  await setEntryMap(own.challenge.id, req.user.id, mapId);
  return sendDataResponse(res, 200, { challenge: await challengeDetail(own.challenge, req.user.id, { ...own.entry, mapId }) });
});

/** DELETE /challenges/:challengeId/me: leave, taking the proofs they added (the starter deletes it instead). */
export const leaveChallengeHandler = handler(D, 'Leave challenge', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  if (own.challenge.createdById === req.user.id) return conflict(req, res, D, EVENT_MESSAGES.challengeCreatorLeaves);
  await deleteChallengeEntry(own.challenge.id, req.user.id);
  logEvent(createChallengeEvent({ user: req.user, action: 'Leave Success', id: own.challenge.id }));
  return sendMessageResponse(res, 200, 'You’ve left the challenge.');
});

/**
 * POST /challenges/:challengeId/seen: the caller has seen the board as it stands (their rank,
 * everyone's counts) and, once settled, the result, so "since you last looked" starts again.
 */
export const markChallengeSeenHandler = handler(D, 'Mark challenge seen', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  const kept = await findKeptStandings([own.challenge.id]);
  const mine = await entryOf(own.challenge.id, req.user.id);
  await markSeenInDB(own.challenge.id, req.user.id, { rank: mine?.rank ?? null, counts: countsByUser(kept), settled: Boolean(own.challenge.settledAt) });
  return res.status(204).end();
});

/** POST /challenges/:challengeId/finish: the starter ends an all-time challenge, fixing its results. */
export const finishChallengeHandler = handler(D, 'Finish challenge', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  if (own.challenge.createdById !== req.user.id) return forbidden(req, res, D);
  if (own.challenge.settledAt) return conflict(req, res, D, EVENT_MESSAGES.challengeSettled);
  if (!isAllTime(own.challenge)) return conflict(req, res, D, EVENT_MESSAGES.challengeNotAllTime);
  const detail = await challengeDetail(own.challenge, req.user.id, own.entry, { finish: true });
  logEvent(createChallengeEvent({ user: req.user, action: 'Finish Success', id: own.challenge.id }));
  return sendDataResponse(res, 200, { challenge: detail });
});

// Proofs: a list's thing done, or a result, each with a photo from the caller's counting map

/** POST /challenges/:challengeId/proofs `{ photoId, itemId? | amount?, note? }`. */
export const addProofHandler = handler(D, 'Add challenge proof', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  const { challenge, entry } = own;
  if (!isProofMeasure(challenge.measure)) return badRequest(req, res, D, EVENT_MESSAGES.challengeProofInvalid);
  if (!takesProofs(challenge)) return conflict(req, res, D, EVENT_MESSAGES.challengeNotTakingProofs);
  const parsed = parseProofInput(req.body, challenge.measure);
  if (!parsed.ok) return badRequest(req, res, D, EVENT_MESSAGES[parsed.message]);
  const counting = Boolean(entry.mapId) && (await canCountMap(req.user.id, entry.mapId));
  if (!counting) return badRequest(req, res, D, EVENT_MESSAGES.challengeMapInvalid);
  const photo = await findProofPhoto(parsed.data.photoId);
  const window = challengeWindow(challenge);
  // A photo, shown, on the map that counts for them; with dates, taken in them
  if (!proofPhotoCounts(photo, entry.mapId)) return badRequest(req, res, D, EVENT_MESSAGES.challengeProofPhoto);
  if (!inWindow(photo.shotAt, window)) return badRequest(req, res, D, EVENT_MESSAGES.challengeProofDates);
  if (parsed.data.itemId && !(await findChallengeItems(challenge.id)).some((thing) => thing.id === parsed.data.itemId)) {
    return badRequest(req, res, D, EVENT_MESSAGES.challengeProofInvalid);
  }
  const result = await createProofInDB({
    challengeId: challenge.id,
    userId: req.user.id,
    data: parsed.data,
    perPersonCap: CHALLENGE_LIMITS.proofsPerPerson,
    // A thing proved by a photo that no longer counts (hidden since, another map) can be proved again
    stillCounts: (earlier) => proofPhotoCounts(earlier, entry.mapId, window),
  });
  if (result.full) return conflict(req, res, D, EVENT_MESSAGES.challengeProofsFull);
  if (result.taken) return conflict(req, res, D, EVENT_MESSAGES.challengeProofTaken);
  logEvent(createChallengeEvent({ user: req.user, action: 'Proof Success', id: challenge.id, statusCode: 201 }));
  return sendDataResponse(res, 201, { challenge: await challengeDetail(challenge, req.user.id, entry) });
});

/** DELETE /challenges/:challengeId/proofs/:proofId: your own, or the starter takes off one that's wrong. */
export const deleteProofHandler = handler(D, 'Delete challenge proof', async (req, res) => {
  const own = await loadOwnChallenge(req);
  if (!own) return notFound(req, res, D, EVENT_MESSAGES.challengeNotFound);
  const proof = isUuid(req.params.proofId) ? await findProof(req.params.proofId) : null;
  if (!proof || proof.challengeId !== own.challenge.id) return notFound(req, res, D, EVENT_MESSAGES.challengeProofNotFound);
  if (proof.userId !== req.user.id && own.challenge.createdById !== req.user.id) return forbidden(req, res, D);
  if (own.challenge.settledAt) return conflict(req, res, D, EVENT_MESSAGES.challengeSettled);
  await deleteProofInDB(proof.id);
  logEvent(createChallengeEvent({ user: req.user, action: 'Proof Delete Success', id: own.challenge.id }));
  return sendDataResponse(res, 200, { challenge: await challengeDetail(own.challenge, req.user.id, own.entry) });
});

// By its link

/** The challenge a link opens, or null: an answer is sent for a code that can't be one. */
async function challengeForCode(req) {
  const code = normaliseShareCode(req.params.code);
  return code ? findChallengeByJoinCode(code) : null;
}

/**
 * GET /challenges/join/:code (anyone): enough to decide whether to join: what it counts,
 * the dates, who started it (their name) and how many are in. Never the others' names.
 */
export const previewChallengeHandler = handler(D, 'Preview challenge', async (req, res) => {
  const challenge = await challengeForCode(req);
  if (!challenge) return notFound(req, res, D, EVENT_MESSAGES.challengeLinkNotFound);
  const [members, entry, itemCounts] = await Promise.all([
    findChallengeMembers(challenge.id),
    req.user ? findChallengeEntry(challenge.id, req.user.id) : null,
    countChallengeItems([challenge.id]),
  ]);
  const starter = members.find((m) => m.userId === challenge.createdById);
  return sendDataResponse(res, 200, {
    challenge: {
      ...challengeFields(challenge, { itemCount: itemCounts.get(challenge.id) ?? 0 }),
      startedBy: starter?.name ?? null,
      memberCount: members.length,
      full: members.length >= CHALLENGE_LIMITS.members,
      youAreIn: Boolean(entry),
    },
  });
});

/** POST /challenges/join/:code `{ mapId }` (signed in, verified): join, counting mapId, until its last day. */
export const joinChallengeHandler = handler(D, 'Join challenge', async (req, res) => {
  const challenge = await challengeForCode(req);
  if (!challenge) return notFound(req, res, D, EVENT_MESSAGES.challengeLinkNotFound);
  if (!isOpen(challenge)) return conflict(req, res, D, EVENT_MESSAGES.challengeEnded);
  const mapId = await checkMapChoice(req, res);
  if (!mapId) return undefined;
  const result = await joinChallengeInDB({
    challengeId: challenge.id,
    userId: req.user.id,
    mapId,
    memberCap: CHALLENGE_LIMITS.members,
    perUserCap: CHALLENGE_LIMITS.perUser,
  });
  if (result.full) return conflict(req, res, D, EVENT_MESSAGES.challengeFull);
  if (result.tooMany) return conflict(req, res, D, EVENT_MESSAGES.challengesPerUserFull);
  if (result.joined) logEvent(createChallengeEvent({ user: req.user, action: 'Join Success', id: challenge.id, statusCode: 201 }));
  const entry = await entryOf(challenge.id, req.user.id);
  return sendDataResponse(res, result.joined ? 201 : 200, { challenge: await challengeDetail(challenge, req.user.id, entry) });
});
