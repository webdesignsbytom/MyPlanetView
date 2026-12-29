// The Economy traveller (29 Dec 2026, the user's wish: a well-filled free account, local
// database only): economy@gmail.com, Ella Brooks, on Economy (seed/users.js), whose default map
// holds the history in data/economyTraveller.js: 15 countries with exactly 30 photos each (the
// plan's cap), trips, One Shots, moments, a bucket list, pins, goals, two slideshows, a guess
// game and country postcards; and, with the dev seed's other accounts, friends challenges (one
// already finished, with its medals) and a Vs group.
//
// Made by seed/travelHistory.js, as the heavy traveller is, but with the copies an Economy map
// keeps: THUMB, DISPLAY and a PRINT copy, never an ORIGINAL.
import { prisma } from '../../src/prisma.js';
import { generateShareCode } from '../../src/utils/shareCodes.js';
import {
  ECONOMY_BUCKET_LIST,
  ECONOMY_CAPITALS,
  ECONOMY_CHALLENGES,
  ECONOMY_GOALS,
  ECONOMY_GUESS_GAME,
  ECONOMY_LOOSE_PHOTOS,
  ECONOMY_MOMENTS,
  ECONOMY_ONE_SHOTS,
  ECONOMY_PINS,
  ECONOMY_POSTCARDS,
  ECONOMY_SHOWS,
  ECONOMY_STATES,
  ECONOMY_TICKS,
  ECONOMY_TRAVELLER,
  ECONOMY_TRIPS,
  ECONOMY_VISITS,
  ECONOMY_VS_GROUP,
} from './data/economyTraveller.js';
import { day } from './travel.js';
import { historyLandmarkSlugs, MEDIA_PICTURE_DIRS, plannedHistoryPhotos, seedTravelHistory } from './travelHistory.js';

/** Ella's history, as seed/travelHistory.js takes one. */
export const ECONOMY_HISTORY = {
  trips: ECONOMY_TRIPS,
  loosePhotos: ECONOMY_LOOSE_PHOTOS,
  visits: ECONOMY_VISITS,
  ticks: ECONOMY_TICKS,
  capitals: ECONOMY_CAPITALS,
  oneShots: ECONOMY_ONE_SHOTS,
  moments: ECONOMY_MOMENTS,
  bucketList: ECONOMY_BUCKET_LIST,
  shows: ECONOMY_SHOWS,
  guessGame: ECONOMY_GUESS_GAME,
  postcards: ECONOMY_POSTCARDS,
  pins: ECONOMY_PINS,
  states: ECONOMY_STATES,
  goals: ECONOMY_GOALS,
};

// Her own, so her photos and their positions differ from the heavy traveller's
const SEEDS = { photos: 1993, positions: 602 };

/** Every photo the history makes, in the order taken (as plannedHistoryPhotos gives them). */
export const plannedEconomyPhotos = () => plannedHistoryPhotos({ trips: ECONOMY_TRIPS, loose: ECONOMY_LOOSE_PHOTOS, seed: SEEDS.photos });

/** The slugs of every landmark the history names, its photos' too. -> a Set */
export const economyLandmarkSlugs = () => historyLandmarkSlugs(ECONOMY_HISTORY, plannedEconomyPhotos());

// Each email's account and default map (missing ones left out). -> Map email -> { userId, mapId }
async function accountsByEmail(emails) {
  const users = await prisma.user.findMany({ where: { email: { in: [...new Set(emails)] } }, select: { id: true, email: true } });
  const maps = await prisma.travelMap.findMany({ where: { ownerId: { in: users.map((u) => u.id) }, isDefault: true }, select: { id: true, ownerId: true } });
  const mapOf = new Map(maps.map((m) => [m.ownerId, m.id]));
  return new Map(users.map((u) => [u.email, { userId: u.id, mapId: mapOf.get(u.id) ?? null }]));
}

/**
 * Her friends challenges and Vs group with the accounts `ECONOMY_CHALLENGES` names (any that
 * isn't there is left out; a challenge whose starter isn't there isn't made). `made` is her
 * photos (seedTravelHistory's), for the proofs: none without them. -> `{ challenges, settled, vs }`
 */
export async function seedEconomyFriends({ email = ECONOMY_TRAVELLER.email, made = [], challenges = ECONOMY_CHALLENGES, vsGroup = ECONOMY_VS_GROUP } = {}) {
  // The challenges and the group name her by the seed's address; `email` stands in for it
  const who = (address) => (address === ECONOMY_TRAVELLER.email ? email : address);
  const addresses = [...challenges.flatMap((c) => [c.startedBy, ...c.members]), vsGroup.startedBy, ...vsGroup.members].map(who);
  const accounts = await accountsByEmail(addresses);
  const ella = accounts.get(email);
  if (!ella) throw new Error(`The Economy traveller (${email}) has no account`);

  // Her photos of a landmark, each used once
  const used = new Set();
  const photoAt = (landmark) => {
    const photo = made.find((p) => p.landmark === landmark && !p.hidden && !used.has(p.id));
    if (photo) used.add(photo.id);
    return photo?.id ?? null;
  };

  let created = 0;
  let settled = 0;
  for (const c of challenges) {
    const starter = accounts.get(who(c.startedBy));
    if (!starter) continue;
    const people = [starter, ...c.members.map((m) => accounts.get(who(m))).filter(Boolean)];
    const challenge = await prisma.friendChallenge.create({
      data: {
        title: c.title,
        measure: c.measure,
        startsOn: day(c.startsOn),
        endsOn: day(c.endsOn),
        target: c.target ?? null,
        resultName: c.resultName ?? null,
        joinCode: generateShareCode(),
        createdById: starter.userId,
        entries: { create: people.map((p) => ({ userId: p.userId, mapId: p.mapId })) },
        items: { create: (c.items ?? []).map((item, position) => ({ title: item.title, position })) },
      },
      include: { items: { orderBy: { position: 'asc' }, select: { id: true } } },
    });
    created += 1;

    // Her proofs: the things done (CHECKLIST), her results (OWN_RESULTS), each with a photo
    const proofs = [
      ...(c.items ?? []).flatMap((item, i) => (item.proof ? [{ ...item.proof, itemId: challenge.items[i].id }] : [])),
      ...(c.proofs ?? []),
    ]
      .map((p) => ({ challengeId: challenge.id, userId: ella.userId, photoId: photoAt(p.landmark), itemId: p.itemId ?? null, amount: p.itemId ? null : p.amount, note: p.note ?? null }))
      .filter((p) => p.photoId);
    if (proofs.length) await prisma.friendChallengeProof.createMany({ data: proofs });

    // A finished one: its results fixed from the board, as its last count would
    if (c.settle) {
      const { challengeBoard } = await import('../../src/services/travel/challenges.js');
      const { settled: done } = await challengeBoard(challenge, { finish: true });
      if (done) settled += 1;
    }
  }

  let vs = 0;
  const vsStarter = accounts.get(who(vsGroup.startedBy));
  if (vsStarter) {
    const people = [vsStarter, ...vsGroup.members.map((m) => accounts.get(who(m))).filter(Boolean)];
    await prisma.vsGroup.create({
      data: {
        title: vsGroup.title,
        joinCode: generateShareCode(),
        createdById: vsStarter.userId,
        members: { create: people.map((p) => ({ userId: p.userId, mapId: p.mapId })) },
      },
    });
    vs = 1;
  }
  return { challenges: created, settled, vs };
}

/**
 * The Economy traveller's map: `email` owns it (its default map), then her challenges and Vs
 * group (`friends: false` leaves them out; an object, seedEconomyFriends' options, such as other
 * `challenges`). `pictureDirs` is where the pictures are
 * (assets/media/ by default). -> counts of what was made, `photos: 0` when the photos were skipped.
 */
export async function seedEconomyTraveller({ email = ECONOMY_TRAVELLER.email, pictureDirs = MEDIA_PICTURE_DIRS, friends = {} } = {}) {
  const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
  const map = await prisma.travelMap.findFirstOrThrow({
    where: { ownerId: user.id, isDefault: true },
    select: { id: true, travellers: { select: { id: true }, orderBy: { position: 'asc' } } },
  });
  const me = map.travellers[0].id;

  // The map and its traveller
  const { name, lastName, birthDate, birthCountryCode, nationalityCode, homeCountryCode, favouriteCountryCode } = ECONOMY_TRAVELLER.traveller;
  await prisma.travelMap.update({
    where: { id: map.id },
    data: { name: ECONOMY_TRAVELLER.mapName, groupType: 'SOLO', splitUk: false, homeCountryCode: 'GB', linkAccess: 'ANYONE_WITH_LINK' },
  });
  await prisma.traveller.update({
    where: { id: me },
    data: { name, lastName, birthDate: day(birthDate), birthCountryCode, nationalityCode, homeCountryCode, favouriteCountryCode },
  });

  const history = await seedTravelHistory({
    history: ECONOMY_HISTORY,
    mapId: map.id,
    userId: user.id,
    travellerIds: { me },
    pictureDirs,
    seeds: SEEDS,
    bestCopy: 'PRINT',
    label: 'The Economy traveller',
  });
  const { trips, places, photos, flights, oneShots, moments, bucketItems, shows, games, covers } = history;
  const together = friends ? await seedEconomyFriends({ email, made: history.made, ...friends }) : { challenges: 0, settled: 0, vs: 0 };
  const counts = { trips, places, photos, flights, oneShots, moments, bucketItems, shows, games, covers, ...together };
  console.log(
    `✅ Seeded the Economy traveller on ${email}'s map: ${counts.trips} trips, ${counts.places} places, ${counts.photos} photos, ${counts.oneShots} One Shots, ${counts.moments} moments, ${counts.bucketItems} bucket list items, ${counts.challenges} challenges`,
  );
  return counts;
}
