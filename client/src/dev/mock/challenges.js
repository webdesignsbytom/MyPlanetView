// Mock mode only: friends challenges' boards (docs/API.md "Friends challenges"; docs/history/HISTORY.md job
// 23), as the server's services/travel/challenges.js: worked out from everyone's maps in the
// store, kept on the entries ("since you last looked"), settled once finished. The rules are the
// client's copy of the server's (utils/challenges/challengeRules.js) and ./challengeCounts.js.
// Challenges are kept as `{ id, title, measure, startsOn, endsOn, target, photosOnly,
// oneShotList, resultName, countedAt, settledAt, joinCode, createdById, createdAt }` (days
// "YYYY-MM-DD", or null all time), people in them as `{ challengeId, userId, mapId, joinedAt,
// count, provedCount, rank, reachedAt, seenAt, seenRank, seenCounts, resultSeenAt }`, a list's
// things as `db.challengeItems` `{ id, challengeId, title, position, oneShotKey }`, proofs as
// `db.challengeProofs` `{ id, challengeId, userId, photoId, itemId, amount, note, createdAt }`
// and results as `db.challengeResults`.
import {
  CHALLENGE_LIMITS,
  challengeWindow,
  dayKey,
  dueToSettle,
  effectiveTarget,
  isProofMeasure,
  rankMembers,
  settlesByTarget,
  standing,
  withMedals,
} from '@/utils/challenges/challengeRules';
import { PLACE_PINS, challengeItems, landmarkName, rowsFromStore, unescoIds, unprovedRefs } from './challengeCounts';

/** Does `userId` own or edit `mapId` (so it can count for them)? */
export const canCountMap = (db, userId, mapId) =>
  db.maps.some((m) => m.id === mapId && m.ownerId === userId) ||
  db.mapMembers.some((m) => m.mapId === mapId && m.userId === userId && (m.role === 'EDITOR' || m.role === 'CO_OWNER'));

const list = (db, name) => {
  if (!Array.isArray(db[name])) db[name] = [];
  return db[name];
};

export const challengeThings = (db, challengeId) =>
  list(db, 'challengeItems')
    .filter((t) => t.challengeId === challengeId)
    .sort((a, b) => a.position - b.position);

/** A store photo as a proof's checks need it (the server's findProofPhoto): `{ id, mapId, kind, hidden, shotAt }`, or null. */
export const proofPhoto = (db, photoId) => {
  const photo = db.photos.find((ph) => ph.id === photoId);
  return photo
    ? { id: photo.id, mapId: photo.mapId, hidden: Boolean(photo.hidden), kind: photo.kind || 'PHOTO', shotAt: photo.shotAt ?? photo.takenAt ?? photo.createdAt }
    : null;
};

// A proof as the counting needs it: its photo's map, day and whether it's shown
function proofRows(db, challengeId) {
  return list(db, 'challengeProofs')
    .filter((p) => p.challengeId === challengeId)
    .map((p) => ({ ...p, photo: proofPhoto(db, p.photoId) }));
}

/** The server's workOutBoard over the store: `{ rows, things, target }`. */
export function workOutBoard(db, challenge, now = new Date()) {
  const entries = list(db, 'challengeEntries')
    .filter((e) => e.challengeId === challenge.id)
    .sort((a, b) => (a.joinedAt < b.joinedAt ? -1 : a.joinedAt > b.joinedAt ? 1 : 0));
  const things = challenge.measure === 'CHECKLIST' ? challengeThings(db, challenge.id) : [];
  const window = challengeWindow(challenge);
  const proofs = isProofMeasure(challenge.measure) ? proofRows(db, challenge.id) : [];
  const target = effectiveTarget(challenge, things.length);
  const everything = { ...challenge, photosOnly: false };
  const rows = entries.map((entry) => {
    const counting = Boolean(entry.mapId) && canCountMap(db, entry.userId, entry.mapId);
    const mapRows = counting ? rowsFromStore(db, entry.mapId, window) : null;
    const unesco = challenge.measure === 'WORLD_HERITAGE' && mapRows ? unescoIds([...mapRows.stamps, ...mapRows.landmarkTicks].map((s) => s.landmarkId)) : new Set();
    const all = mapRows
      ? challengeItems(everything, mapRows, {
          window,
          positions: PLACE_PINS,
          unesco,
          proofs: proofs.filter((p) => p.userId === entry.userId),
          things,
          mapId: entry.mapId,
        })
      : [];
    const items = challenge.photosOnly ? all.filter((item) => item.proved) : all;
    const stands = standing(items, target);
    const reachedAt = stands.reached ? (stands.reachedAt ?? (entry.reachedAt ? new Date(entry.reachedAt) : now)) : null;
    return {
      userId: entry.userId,
      name: db.users.find((u) => u.id === entry.userId)?.name || 'Someone',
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

/** Keep the board on the entries, as the server's keepStandingsInDB. */
function keepBoard(db, challenge, rows, now) {
  for (const row of rows) {
    Object.assign(row.entry, {
      count: row.count,
      provedCount: row.provedCount,
      rank: row.rank,
      reachedAt: row.reachedAt ? new Date(row.reachedAt).toISOString() : null,
      countedAt: now.toISOString(),
    });
  }
  challenge.countedAt = now.toISOString();
}

/** Fix the results from a board, once. */
export function settleFromBoard(db, challenge, board, now = new Date()) {
  if (challenge.settledAt) return false;
  challenge.settledAt = now.toISOString();
  const endedOn = challenge.endsOn ?? dayKey(now);
  for (const row of board.rows) {
    list(db, 'challengeResults').push({
      id: `result-${challenge.id}-${row.userId}`,
      challengeId: challenge.id,
      userId: row.userId,
      mapId: row.mapId,
      rank: row.rank,
      count: row.count,
      memberCount: board.rows.length,
      medal: row.medal ?? null,
      title: challenge.title,
      measure: challenge.measure,
      endedOn,
      createdAt: now.toISOString(),
    });
  }
  return true;
}

/** A settled challenge's results with names, by place. */
export const challengeResults = (db, challengeId) =>
  list(db, 'challengeResults')
    .filter((r) => r.challengeId === challengeId)
    .sort((a, b) => a.rank - b.rank || String(a.userId).localeCompare(String(b.userId)))
    .map((r) => ({ ...r, name: db.users.find((u) => u.id === r.userId)?.name || 'Someone' }));

/** The server's challengeBoard: worked out, kept, settled when due. -> `{ settled, board?, results? }` */
export function challengeBoard(db, challenge, { now = new Date(), finish = false } = {}) {
  if (challenge.settledAt) return { settled: true, results: challengeResults(db, challenge.id) };
  const board = workOutBoard(db, challenge, now);
  keepBoard(db, challenge, board.rows, now);
  if (finish || dueToSettle(challenge, now) || settlesByTarget(challenge, board.target, board.rows)) {
    settleFromBoard(db, challenge, board, now);
    return { settled: true, board, results: challengeResults(db, challenge.id) };
  }
  return { settled: false, board };
}

/** The server's unprovedFor. */
export function unprovedFor(challenge, row) {
  if (!row || isProofMeasure(challenge.measure)) return { total: 0, items: [] };
  const { total, refs } = unprovedRefs(row.unproved, CHALLENGE_LIMITS.unprovedShown);
  return {
    total,
    items: refs.map((ref) => {
      if (ref.kind !== 'landmark') return { name: null, ...ref };
      const landmark = landmarkName(ref.landmarkId);
      return { ...ref, name: landmark?.name ?? null, code: landmark?.countryCode ?? null };
    }),
  };
}

/** Challenges won on a map (the win badges): `[{ title, measure, endedOn, memberCount }]`, oldest first. */
export const challengeWinsOn = (db, mapId) =>
  list(db, 'challengeResults')
    .filter((r) => r.mapId === mapId && r.medal === 'GOLD')
    .sort((a, b) => String(a.endedOn).localeCompare(String(b.endedOn)))
    .map((r) => ({ title: r.title, measure: r.measure, endedOn: r.endedOn, memberCount: r.memberCount }));

/** Has the map counted in a finished challenge (its badges' group shows)? */
export const mapHasChallengeResults = (db, mapId) => list(db, 'challengeResults').some((r) => r.mapId === mapId);
