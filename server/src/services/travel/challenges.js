// Friends challenges' boards (docs/API.md "Friends challenges"; docs/JOBS.md job 23): worked
// out from everyone's maps at once, kept on the entries (the list's ranks, "since you last
// looked"), settled once finished (each person's result, the win badges), and refreshed every
// day by the clean-up run, so ranks move even when nobody looks.
import { ROLES } from '../../utils/access.js';
import {
  CHALLENGE_LIMITS,
  STALE_STANDING_MS,
  challengeWindow,
  dayKey,
  dueToSettle,
  effectiveTarget,
  isAllTime,
  isProofMeasure,
  rankMembers,
  standing,
  withMedals,
} from '../../utils/challenges.js';
import { challengeItems, unprovedRefs } from '../../utils/challengeCounts.js';
import {
  findChallengeEntries,
  findChallengeItems,
  findChallengeProofs,
  findChallengeResults,
  findChallengesToRefresh,
  findLatestProofs,
  keepStandingsInDB,
  mapsStillTheirs,
  settleChallengeInDB,
} from '../../domain/challenges.js';
import { landmarkNames, loadChallengeRows, unescoAmong } from '../../domain/challengeCounts.js';
import { findPhotosByIds } from '../../domain/photos.js';
import { placePositions } from '../../controllers/helpers/countries.js';
import { photoListItem } from '../../controllers/helpers/views.js';

const time = (value) => (value ? new Date(value).getTime() : null);

/**
 * A challenge's board, worked out from the maps that count (each person's, while they still
 * own or edit it): `{ rows, things, target }`, `rows` ranked with medals, each `{ userId,
 * name, mapId, joinedAt, count, provedCount, reachedAt, counting, rank, medal, entry, items,
 * unproved }` (`items` what counted, `unproved` what has no photo yet, counted or not).
 */
export async function workOutBoard(challenge, { now = new Date() } = {}) {
  const [entries, things] = await Promise.all([
    findChallengeEntries(challenge.id),
    challenge.measure === 'CHECKLIST' ? findChallengeItems(challenge.id) : [],
  ]);
  const theirs = await mapsStillTheirs(entries);
  const countsFor = (entry) => Boolean(entry.mapId) && theirs.has(`${entry.userId}:${entry.mapId}`);
  const window = challengeWindow(challenge);
  const [rowsByMap, proofs, positions] = await Promise.all([
    loadChallengeRows(challenge.measure, entries.filter(countsFor).map((e) => e.mapId), window),
    isProofMeasure(challenge.measure) ? findChallengeProofs(challenge.id) : [],
    challenge.measure === 'DISTANCE' ? placePositions() : new Map(),
  ]);
  const unesco =
    challenge.measure === 'WORLD_HERITAGE'
      ? await unescoAmong([...new Set([...rowsByMap.values()].flatMap((r) => [...(r.stamps ?? []), ...(r.landmarkTicks ?? [])].map((s) => s.landmarkId)))])
      : new Set();
  const target = effectiveTarget(challenge, things.length);
  const everything = { ...challenge, photosOnly: false };
  const rows = entries.map((entry) => {
    const mapRows = countsFor(entry) ? rowsByMap.get(entry.mapId) : null;
    const all = mapRows
      ? challengeItems(everything, mapRows, { window, positions, unesco, proofs: proofs.filter((p) => p.userId === entry.userId), things, mapId: entry.mapId })
      : [];
    const items = challenge.photosOnly ? all.filter((item) => item.proved) : all;
    const stands = standing(items, target);
    // An item with no day of its own reached the target: when the board first saw it
    const reachedAt = stands.reached ? (stands.reachedAt ?? (entry.reachedAt ? new Date(entry.reachedAt) : now)) : null;
    return {
      userId: entry.userId,
      name: entry.name,
      mapId: mapRows ? entry.mapId : null,
      joinedAt: entry.joinedAt,
      count: stands.count,
      provedCount: stands.provedCount,
      reachedAt,
      counting: Boolean(mapRows),
      entry,
      items,
      unproved: all.filter((item) => !item.proved),
    };
  });
  return { rows: withMedals(rankMembers(rows)), things, target };
}

/** Keep the board's standings on the entries (only those that changed) and when it was counted. */
async function keepBoard(challenge, rows, now) {
  const changed = rows.filter(
    (r) => r.entry.count !== r.count || r.entry.provedCount !== r.provedCount || r.entry.rank !== r.rank || time(r.entry.reachedAt) !== time(r.reachedAt),
  );
  await keepStandingsInDB(
    challenge.id,
    changed.map((r) => ({ userId: r.userId, count: r.count, provedCount: r.provedCount, rank: r.rank, reachedAt: r.reachedAt })),
    now,
  );
}

/** Fix the results from `board` (the day it ended: its last day, else today). -> true if this call settled it */
export function settleFromBoard(challenge, board, now = new Date()) {
  const endedOn = challenge.endsOn ? new Date(challenge.endsOn) : new Date(dayKey(now));
  const results = board.rows.map((r) => ({ userId: r.userId, mapId: r.mapId, rank: r.rank, count: r.count, medal: r.medal }));
  return settleChallengeInDB({ challenge, results, endedOn, now });
}

// Settled now: past its 7 days' count, or all time with a target someone reached
const settlesNow = (challenge, board, now) =>
  dueToSettle(challenge, now) || (isAllTime(challenge) && Boolean(board.target) && board.rows.some((r) => r.reachedAt));

/**
 * A challenge's board as it stands now: worked out, kept, and settled when due. -> `{ settled,
 * board?, results? }` (`results` once settled, from FriendChallengeResult; `board` when it was
 * worked out this time)
 */
export async function challengeBoard(challenge, { now = new Date(), finish = false } = {}) {
  if (challenge.settledAt) return { settled: true, results: await findChallengeResults(challenge.id) };
  const board = await workOutBoard(challenge, { now });
  await keepBoard(challenge, board.rows, now);
  if (finish || settlesNow(challenge, board, now)) {
    await settleFromBoard(challenge, board, now);
    return { settled: true, board, results: await findChallengeResults(challenge.id) };
  }
  return { settled: false, board };
}

/**
 * The daily refresh (the clean-up run): every unsettled challenge that has started, the oldest
 * counted first, within `budgetMs`; finished ones settle. -> `{ count }` (boards refreshed)
 */
export async function refreshChallenges({ budgetMs = 15000, now = new Date() } = {}) {
  const deadline = Date.now() + budgetMs;
  const challenges = await findChallengesToRefresh(now, 500);
  let count = 0;
  let failed = 0;
  for (const challenge of challenges) {
    if (Date.now() > deadline) break;
    try {
      await challengeBoard(challenge, { now });
      count += 1;
    } catch (err) {
      failed += 1;
      console.error(`[challenges] refreshing ${challenge.id} failed:`, err);
    }
  }
  if (failed && !count) throw new Error(`Every challenge refresh failed (${failed})`);
  return { count };
}

/** Refresh the boards of `challenges` kept longer than STALE_STANDING_MS ago, up to `max`, one at a time. */
export async function refreshStale(challenges, { max = 5, now = new Date() } = {}) {
  const stale = challenges.filter((c) => !c.settledAt && (!c.countedAt || now - new Date(c.countedAt) > STALE_STANDING_MS)).slice(0, max);
  for (const challenge of stale) await challengeBoard(challenge, { now });
}

/**
 * What still has no photo, for the person (`row`), to ask for one: `{ total, items }`, each
 * `{ kind, code?, landmarkId?, capitalKey?, itemKey?, bucketItemId?, tripId?, name }` (a
 * country's name is the client's). None for what people add (it always has a photo).
 */
export async function unprovedFor(challenge, row) {
  if (!row || isProofMeasure(challenge.measure)) return { total: 0, items: [] };
  const { total, refs } = unprovedRefs(row.unproved, CHALLENGE_LIMITS.unprovedShown);
  const names = await landmarkNames(refs.filter((r) => r.kind === 'landmark').map((r) => r.landmarkId));
  const items = refs.map((ref) => {
    if (ref.kind !== 'landmark') return { name: null, ...ref };
    const landmark = names.get(ref.landmarkId);
    return { ...ref, name: landmark?.name ?? null, code: landmark?.countryCode ?? null };
  });
  return { total, items };
}

/**
 * The latest proofs, newest first, as the people in the challenge see them: each photo as a
 * share link's viewer would (never where it was taken: no place, landmark or trip), only
 * while it's shown and on the map that counts for its person (`countingMapOf`: userId -> mapId).
 */
export async function proofViews(challengeId, userId, countingMapOf) {
  const proofs = (await findLatestProofs(challengeId, CHALLENGE_LIMITS.proofsShown)).filter(
    (p) => p.photo && !p.photo.hidden && p.photo.kind === 'PHOTO' && countingMapOf.get(p.userId) === p.photo.mapId,
  );
  if (!proofs.length) return [];
  const photos = await findPhotosByIds([...new Set(proofs.map((p) => p.photoId))], { withDisplay: true });
  const views = new Map(await Promise.all(photos.map(async (photo) => [photo.id, await photoListItem({ ...photo, withDisplay: true }, ROLES.VIEWER)])));
  return proofs.flatMap((p) => {
    const view = views.get(p.photoId);
    if (!view) return [];
    return [
      {
        id: p.id,
        name: p.user?.name || 'Someone',
        isYou: p.userId === userId,
        itemId: p.itemId,
        amount: p.amount,
        note: p.note,
        addedAt: p.createdAt,
        photo: {
          id: view.id,
          caption: view.caption ?? null,
          width: view.width,
          height: view.height,
          thumbUrl: view.thumbUrl,
          displayUrl: view.displayUrl ?? view.thumbUrl,
          takenOn: dayKey(view.takenAt),
        },
      },
    ];
  });
}
