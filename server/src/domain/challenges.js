// Friends challenges (docs/API.md, "Friends challenges"; docs/history/HISTORY.md job 23): the challenges,
// who's in them and the map that counts for each, a list's things, the proofs people add, the
// kept standings and the results once settled. Thin Prisma queries; the rules are
// utils/challenges.js, the counting domain/challengeCounts.js and utils/challengeCounts.js.
import { Prisma } from '@prisma/client';
import { prisma } from '../prisma.js';
import { generateShareCode } from '../utils/shareCodes.js';
import { LIVE_MAP } from './maps.js';

const CHALLENGE_SELECT = {
  id: true,
  title: true,
  measure: true,
  startsOn: true,
  endsOn: true,
  target: true,
  photosOnly: true,
  oneShotList: true,
  resultName: true,
  countedAt: true,
  settledAt: true,
  joinCode: true,
  createdById: true,
  createdAt: true,
};

// A new join code, tried again on the (unlikely) clash with another challenge's
async function withFreshCode(write) {
  for (let attempt = 0; attempt < 5; attempt += 1) {
    try {
      return await write(generateShareCode());
    } catch (err) {
      const clash = err instanceof Prisma.PrismaClientKnownRequestError && err.code === 'P2002' && String(err.meta?.target).includes('joinCode');
      if (!clash) throw err;
    }
  }
  throw new Error('Could not make a unique join code');
}

// The person's row locked while their challenges are counted (starting one, or joining), so
// two at once can't take them past `perUserCap` together (19 Nov 2026, the audit: starting
// one didn't count at all)
const lockPerson = (tx, userId) => tx.$queryRaw`SELECT 1 FROM "user" WHERE "id" = ${userId} FOR NO KEY UPDATE`;

export const findChallengeById = (id) => prisma.friendChallenge.findUnique({ where: { id }, select: CHALLENGE_SELECT });

export const findChallengeByJoinCode = (joinCode) => prisma.friendChallenge.findUnique({ where: { joinCode }, select: CHALLENGE_SELECT });

/** The caller's place in a challenge: `{ mapId, joinedAt, ...kept standing and what they saw }`, or null when they're not in it. */
export const findChallengeEntry = (challengeId, userId) =>
  prisma.friendChallengeEntry.findUnique({ where: { challengeId_userId: { challengeId, userId } }, select: { mapId: true, joinedAt: true, ...ENTRY_KEPT } });

/** How many people are in each of `challengeIds`: Map(id -> count) (one groupBy). */
export async function countMembers(challengeIds) {
  if (!challengeIds.length) return new Map();
  const rows = await prisma.friendChallengeEntry.groupBy({ by: ['challengeId'], where: { challengeId: { in: challengeIds } }, _count: { _all: true } });
  return new Map(rows.map((row) => [row.challengeId, row._count._all]));
}

/** Who's in a challenge: `[{ userId, mapId, joinedAt, name }]`, in the order they joined. */
export async function findChallengeMembers(challengeId) {
  const rows = await prisma.friendChallengeEntry.findMany({
    where: { challengeId },
    select: { userId: true, mapId: true, joinedAt: true, user: { select: { name: true } } },
    orderBy: { joinedAt: 'asc' },
  });
  return rows.map(({ user, ...row }) => ({ ...row, name: user?.name || 'Someone' }));
}

/**
 * Join a challenge counting `mapId`, unless it's full or the person is in too many (counted
 * with the challenge row locked, so two joins at once can't pass the cap together).
 * -> `{ joined: true }`, `{ joined: false }` (already in), `{ full: true }` or `{ tooMany: true }`
 */
export const joinChallengeInDB = ({ challengeId, userId, mapId, memberCap, perUserCap }) =>
  prisma.$transaction(async (tx) => {
    await tx.$queryRaw`SELECT 1 FROM "friend_challenge" WHERE "id" = ${challengeId} FOR NO KEY UPDATE`;
    await lockPerson(tx, userId);
    const existing = await tx.friendChallengeEntry.findUnique({ where: { challengeId_userId: { challengeId, userId } }, select: { userId: true } });
    if (existing) return { joined: false };
    if ((await tx.friendChallengeEntry.count({ where: { challengeId } })) >= memberCap) return { full: true };
    if ((await tx.friendChallengeEntry.count({ where: { userId } })) >= perUserCap) return { tooMany: true };
    await tx.friendChallengeEntry.create({ data: { challengeId, userId, mapId } });
    return { joined: true };
  });

export const setEntryMap = (challengeId, userId, mapId) =>
  prisma.friendChallengeEntry.update({ where: { challengeId_userId: { challengeId, userId } }, data: { mapId } });

/** Leave a challenge: their place and the proofs they added go (docs/history/HISTORY.md job 23). -> true if they were in it */
export const deleteChallengeEntry = async (challengeId, userId) => {
  const [, left] = await prisma.$transaction([
    prisma.friendChallengeProof.deleteMany({ where: { challengeId, userId } }),
    prisma.friendChallengeEntry.deleteMany({ where: { challengeId, userId } }),
  ]);
  return left.count > 0;
};


export const resetJoinCodeInDB = (id) =>
  withFreshCode((joinCode) => prisma.friendChallenge.update({ where: { id }, data: { joinCode }, select: CHALLENGE_SELECT }));

export const deleteChallengeInDB = (id) => prisma.friendChallenge.delete({ where: { id } });

/**
 * Which of `pairs` (`[{ userId, mapId }]`) still hold: the user owns the map or edits it.
 * -> Set of "userId:mapId" (two flat queries, whatever the number of people)
 */
export async function mapsStillTheirs(pairs) {
  const wanted = pairs.filter((p) => p.mapId);
  if (!wanted.length) return new Set();
  const mapIds = [...new Set(wanted.map((p) => p.mapId))];
  const userIds = [...new Set(wanted.map((p) => p.userId))];
  const [maps, editors] = await Promise.all([
    prisma.travelMap.findMany({ where: { id: { in: mapIds }, ...LIVE_MAP }, select: { id: true, ownerId: true } }),
    prisma.mapMember.findMany({ where: { mapId: { in: mapIds }, userId: { in: userIds }, role: { in: ['EDITOR', 'CO_OWNER'] }, map: LIVE_MAP }, select: { mapId: true, userId: true } }),
  ]);
  const ok = new Set([...maps.map((m) => `${m.ownerId}:${m.id}`), ...editors.map((e) => `${e.userId}:${e.mapId}`)]);
  return new Set(wanted.map((p) => `${p.userId}:${p.mapId}`).filter((key) => ok.has(key)));
}

/** Can `userId` count `mapId` (they own it, or edit it)? */
export const canCountMap = async (userId, mapId) => (await mapsStillTheirs([{ userId, mapId }])).size === 1;

export const findMapName = async (mapId) => (await prisma.travelMap.findUnique({ where: { id: mapId, ...LIVE_MAP }, select: { name: true } }))?.name ?? null;

// A list's things (CHECKLIST), in order

const ITEM_SELECT = { id: true, title: true, position: true, oneShotKey: true };

export const findChallengeItems = (challengeId) =>
  prisma.friendChallengeItem.findMany({ where: { challengeId }, select: ITEM_SELECT, orderBy: [{ position: 'asc' }, { id: 'asc' }] });

/** How many things each of `challengeIds` lists: Map(id -> count). */
export async function countChallengeItems(challengeIds) {
  if (!challengeIds.length) return new Map();
  const rows = await prisma.friendChallengeItem.groupBy({ by: ['challengeId'], where: { challengeId: { in: challengeIds } }, _count: { _all: true } });
  return new Map(rows.map((row) => [row.challengeId, row._count._all]));
}

/** Put a challenge's things in place of whatever it had (only while nobody has ticked one). */
export const replaceChallengeItems = (tx, challengeId, items) =>
  tx.friendChallengeItem
    .deleteMany({ where: { challengeId } })
    .then(() => tx.friendChallengeItem.createMany({ data: items.map((item, position) => ({ challengeId, title: item.title, oneShotKey: item.oneShotKey, position })) }));

/** Make a challenge with its things in one transaction (createChallengeInDB's `data` and `items`). */
export const createChallengeWithItemsInDB = ({ data, items = [], userId, mapId, perUserCap }) =>
  withFreshCode((joinCode) =>
    prisma.$transaction(async (tx) => {
      await lockPerson(tx, userId);
      if ((await tx.friendChallengeEntry.count({ where: { userId } })) >= perUserCap) return { tooMany: true };
      const challenge = await tx.friendChallenge.create({ data: { ...data, joinCode, createdById: userId }, select: CHALLENGE_SELECT });
      await tx.friendChallengeEntry.create({ data: { challengeId: challenge.id, userId, mapId } });
      if (items.length) await replaceChallengeItems(tx, challenge.id, items);
      return { challenge };
    }),
  );

/** Change a challenge, and its things when sent. */
export const updateChallengeWithItemsInDB = (id, data, items) =>
  prisma.$transaction(async (tx) => {
    const challenge = Object.keys(data).length
      ? await tx.friendChallenge.update({ where: { id }, data, select: CHALLENGE_SELECT })
      : await tx.friendChallenge.findUnique({ where: { id }, select: CHALLENGE_SELECT });
    if (items) await replaceChallengeItems(tx, id, items);
    return challenge;
  });

// Proofs: the photos people link (a list's thing done, or a result)

const PROOF_SELECT = {
  id: true,
  userId: true,
  itemId: true,
  amount: true,
  note: true,
  createdAt: true,
  photoId: true,
  photo: { select: { mapId: true, shotAt: true, hidden: true, kind: true } },
};

/** Every proof in a challenge (the counting needs each person's). */
export const findChallengeProofs = (challengeId) => prisma.friendChallengeProof.findMany({ where: { challengeId }, select: PROOF_SELECT });

export const hasChallengeProofs = async (challengeId) => (await prisma.friendChallengeProof.count({ where: { challengeId }, take: 1 })) > 0;

/** The latest proofs, newest first, with who added them. */
export const findLatestProofs = (challengeId, take) =>
  prisma.friendChallengeProof.findMany({
    where: { challengeId },
    select: { ...PROOF_SELECT, user: { select: { name: true } } },
    orderBy: [{ createdAt: 'desc' }, { id: 'desc' }],
    take,
  });

export const findProof = (id) => prisma.friendChallengeProof.findUnique({ where: { id }, select: { id: true, challengeId: true, userId: true } });

/** A photo as a proof needs it: `{ id, mapId, kind, hidden, shotAt }`, or null. */
export const findProofPhoto = (photoId) =>
  prisma.photo.findUnique({ where: { id: photoId }, select: { id: true, mapId: true, kind: true, hidden: true, shotAt: true } });

/**
 * Add a proof, unless the person has `perPersonCap` in the challenge already or has done that
 * thing (counted with their entry locked). A thing's earlier proof whose photo no longer counts
 * (`stillCounts(photo)` false: hidden since, or on a map that no longer counts for them) is
 * replaced, so a thing can always be proved again. -> `{ proof }`, `{ full: true }` or `{ taken: true }`
 */
export const createProofInDB = ({ challengeId, userId, data, perPersonCap, stillCounts = () => true }) =>
  prisma.$transaction(async (tx) => {
    await tx.$queryRaw`SELECT 1 FROM "friend_challenge_entry" WHERE "challengeId" = ${challengeId} AND "userId" = ${userId} FOR NO KEY UPDATE`;
    if (data.itemId) {
      const earlier = await tx.friendChallengeProof.findFirst({ where: { challengeId, userId, itemId: data.itemId }, select: { id: true, photo: { select: PROOF_SELECT.photo.select } } });
      if (earlier && stillCounts(earlier.photo)) return { taken: true };
      // Replaced: one goes as one comes, so the cap below can't refuse it
      if (earlier) await tx.friendChallengeProof.deleteMany({ where: { id: earlier.id } });
    }
    if ((await tx.friendChallengeProof.count({ where: { challengeId, userId } })) >= perPersonCap) return { full: true };
    const proof = await tx.friendChallengeProof.create({ data: { challengeId, userId, ...data }, select: { id: true } });
    return { proof };
  });

export const deleteProofInDB = (id) => prisma.friendChallengeProof.deleteMany({ where: { id } });

/** Others' proofs added since `since` in each of `challengeIds`: Map(id -> count). */
export async function countNewProofs(challengeIds, userId, since) {
  if (!challengeIds.length) return new Map();
  const rows = await prisma.friendChallengeProof.groupBy({
    by: ['challengeId'],
    where: { challengeId: { in: challengeIds }, userId: { not: userId }, ...(since ? { createdAt: { gt: since } } : {}) },
    _count: { _all: true },
  });
  return new Map(rows.map((row) => [row.challengeId, row._count._all]));
}

/** When others added proofs in each of `challengeIds` since `since`: `[{ challengeId, createdAt }]`. */
export const findOthersProofTimes = (challengeIds, userId, since) =>
  challengeIds.length && since
    ? prisma.friendChallengeProof.findMany({
        where: { challengeId: { in: challengeIds }, userId: { not: userId }, createdAt: { gt: since } },
        select: { challengeId: true, createdAt: true },
      })
    : [];

/** Everyone's kept standing in each of `challengeIds`: `[{ challengeId, userId, count, joinedAt }]`. */
export const findKeptStandings = (challengeIds) =>
  challengeIds.length
    ? prisma.friendChallengeEntry.findMany({ where: { challengeId: { in: challengeIds } }, select: { challengeId: true, userId: true, count: true, joinedAt: true } })
    : [];

// Kept standings and "since you last looked"

const ENTRY_KEPT = {
  count: true,
  provedCount: true,
  rank: true,
  reachedAt: true,
  countedAt: true,
  seenAt: true,
  seenRank: true,
  seenCounts: true,
  resultSeenAt: true,
};

/** Who's in a challenge with their kept standing: `[{ userId, mapId, joinedAt, name, ...kept }]`, in the order they joined. */
export async function findChallengeEntries(challengeId) {
  const rows = await prisma.friendChallengeEntry.findMany({
    where: { challengeId },
    select: { userId: true, mapId: true, joinedAt: true, ...ENTRY_KEPT, user: { select: { name: true } } },
    orderBy: [{ joinedAt: 'asc' }, { userId: 'asc' }],
  });
  return rows.map(({ user, ...row }) => ({ ...row, name: user?.name || 'Someone' }));
}

/**
 * Keep a board's standings (only the rows that changed) and when it was worked out, in one
 * statement for the entries. `rows`: `[{ userId, count, provedCount, rank, reachedAt }]`.
 */
export async function keepStandingsInDB(challengeId, rows, now = new Date()) {
  if (rows.length) {
    const users = rows.map((r) => r.userId);
    const counts = rows.map((r) => r.count);
    const proved = rows.map((r) => r.provedCount);
    const ranks = rows.map((r) => r.rank);
    const reached = rows.map((r) => (r.reachedAt ? new Date(r.reachedAt) : null));
    await prisma.$executeRaw`
      UPDATE "friend_challenge_entry" AS e
      SET "count" = v.count, "provedCount" = v.proved, "rank" = v.rank, "reachedAt" = v.reached, "countedAt" = ${now}
      FROM unnest(${users}::text[], ${counts}::int[], ${proved}::int[], ${ranks}::int[], ${reached}::timestamp(3)[])
        AS v("userId", count, proved, rank, reached)
      WHERE e."challengeId" = ${challengeId} AND e."userId" = v."userId"`;
  }
  await prisma.friendChallenge.update({ where: { id: challengeId }, data: { countedAt: now } });
}

/** Note what someone has seen: their rank, everyone's counts, and the result once settled. */
export const markSeenInDB = (challengeId, userId, { rank, counts, settled }) =>
  prisma.friendChallengeEntry.updateMany({
    where: { challengeId, userId },
    data: { seenAt: new Date(), seenRank: rank ?? null, seenCounts: counts, ...(settled ? { resultSeenAt: new Date() } : {}) },
  });

/** Every challenge `userId` is in, with their kept standing: `[{ challenge, mapId, joinedAt, ...kept }]`. */
export const findUserEntries = (userId) =>
  prisma.friendChallengeEntry.findMany({
    where: { userId },
    select: { userId: true, mapId: true, joinedAt: true, ...ENTRY_KEPT, challenge: { select: CHALLENGE_SELECT } },
    orderBy: { joinedAt: 'desc' },
  });

// Settling: each person's final place, kept when the challenge is deleted

/**
 * Fix a challenge's results, once: `results` `[{ userId, mapId, rank, count, medal }]`, with
 * `memberCount`, its title, measure and the day it ended. Two at once can't both write them
 * (`settledAt` is set only where it's still null). -> true if this call settled it
 */
export const settleChallengeInDB = ({ challenge, results, endedOn, now = new Date() }) =>
  prisma.$transaction(async (tx) => {
    const claimed = await tx.friendChallenge.updateMany({ where: { id: challenge.id, settledAt: null }, data: { settledAt: now, countedAt: now } });
    if (!claimed.count) return false;
    await tx.friendChallengeResult.createMany({
      data: results.map((r) => ({
        challengeId: challenge.id,
        userId: r.userId,
        mapId: r.mapId ?? null,
        rank: r.rank,
        count: r.count,
        memberCount: results.length,
        medal: r.medal ?? null,
        title: challenge.title,
        measure: challenge.measure,
        endedOn,
      })),
      skipDuplicates: true,
    });
    return true;
  });

/** A settled challenge's results with names, by place: `[{ userId, name, rank, count, medal, mapId }]`. */
export async function findChallengeResults(challengeId) {
  const rows = await prisma.friendChallengeResult.findMany({
    where: { challengeId },
    select: { userId: true, rank: true, count: true, medal: true, mapId: true, user: { select: { name: true } } },
    orderBy: [{ rank: 'asc' }, { userId: 'asc' }],
  });
  return rows.map(({ user, ...row }) => ({ ...row, name: user?.name || 'Someone' }));
}

/** Medals people won in each of `challengeIds`: Map(challengeId -> medal) for `userId`. */
export async function findMyMedals(challengeIds, userId) {
  if (!challengeIds.length) return new Map();
  const rows = await prisma.friendChallengeResult.findMany({ where: { challengeId: { in: challengeIds }, userId }, select: { challengeId: true, medal: true } });
  return new Map(rows.map((row) => [row.challengeId, row.medal]));
}

/** Challenges won on a map (the win badges and their story), oldest first: `[{ title, measure, endedOn, memberCount }]`. */
export const findChallengeWins = (mapId) =>
  prisma.friendChallengeResult.findMany({
    where: { mapId, medal: 'GOLD' },
    select: { title: true, measure: true, endedOn: true, memberCount: true },
    orderBy: [{ endedOn: 'asc' }, { createdAt: 'asc' }],
  });

/** Has the map counted in any finished challenge (its badges' group shows)? */
export const mapHasChallengeResults = async (mapId) => (await prisma.friendChallengeResult.count({ where: { mapId }, take: 1 })) > 0;

/**
 * The unsettled challenges to refresh, the oldest counted first (never counted before
 * anything): those running, in their final count, or due to settle; not before they start.
 */
export const findChallengesToRefresh = (now, take) =>
  prisma.friendChallenge.findMany({
    where: { settledAt: null, OR: [{ startsOn: null }, { startsOn: { lte: now } }] },
    select: CHALLENGE_SELECT,
    orderBy: [{ countedAt: { sort: 'asc', nulls: 'first' } }, { id: 'asc' }],
    take,
  });

/**
 * When someone's account goes, each challenge they started passes to the longest-standing
 * person left in it (an all-time one would otherwise never be finished); one with nobody
 * else in it is deleted.
 */
export async function handOnStartedChallengesInDB(userId) {
  const started = await prisma.friendChallenge.findMany({ where: { createdById: userId }, select: { id: true } });
  for (const { id } of started) {
    const heir = await prisma.friendChallengeEntry.findFirst({
      where: { challengeId: id, userId: { not: userId } },
      select: { userId: true },
      orderBy: [{ joinedAt: 'asc' }, { userId: 'asc' }],
    });
    if (heir) await prisma.friendChallenge.update({ where: { id }, data: { createdById: heir.userId } });
    else await prisma.friendChallenge.delete({ where: { id } });
  }
  return started.length;
}
