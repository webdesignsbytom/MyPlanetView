// The showcase account (20 Dec 2026, the user's wish: an account that looks well used, for
// photos of every page and panel, used in promo): Hannah Taylor, a First Class member with
// three maps (her own, a couple's with Ben and a family's with Joel and Claire), and five
// friends to fill the challenges, the Vs group, the guess game's scores and who has access.
// The data is data/showcase.js; each map's history is made by seed/travelHistory.js, as Maya's.
//
// Run by `npm run seed:showcase` (scripts/seed-showcase.mjs), on a development database only:
// it refuses one marked IS_PRODUCTION_DATABASE=true. It never wipes anything: it adds the
// accounts only while Hannah's address has none, or with `again` removes the earlier run's
// (the showcase's own @example.com addresses, which no real person can have) and makes them
// afresh. Every login's password is 12345678, as the dev seed's.
//
// The photos of people come from the user's own folder (showcase-photos/, made ready by
// images/src/tools/showcase-photos.mjs: `people/web/` and `passport/web/`), never the repo.
// Without STORAGE_PRIVATE_BUCKET the photos are skipped, as every seed's are.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { prisma } from '../../src/prisma.js';
import { deleteUserMedia, disableAuthEmails } from '../../src/auth.js';
import { deleteUserById } from '../../src/domain/users.js';
import { buildPortraitPictureKey, putPrivateObject } from '../../src/services/s3/mediaService.js';
import { mapBadges, mapGoals } from '../../src/services/travel/achievements.js';
import { challengeBoard } from '../../src/services/travel/challenges.js';
import { cleanMapSettings } from '../../src/utils/mapSettings.js';
import { parseSignature } from '../../src/utils/travellerPassport.js';
import { generateInviteToken, hashInviteToken, normaliseShareCode } from '../../src/utils/shareCodes.js';
import { createSpecialAccount } from './specialAccounts.js';
import { day } from './travel.js';
import { historyLandmarkSlugs, historyPeoplePictures, isPeoplePicture, MEDIA_PICTURE_DIRS, plannedHistoryPhotos, seedTravelHistory, seededRandom, webpSize } from './travelHistory.js';
import {
  BEN_TRAVELLER,
  COUPLE_MAP,
  FAMILY_MAP,
  FRIENDS,
  HANNAH,
  HANNAH_HISTORY,
  SHOWCASE_CHALLENGES,
  SHOWCASE_PASSWORD,
  SHOWCASE_SHARING,
  SHOWCASE_VS_GROUP,
} from './data/showcase.js';

const DAY_MS = 24 * 60 * 60 * 1000;
const PORTRAIT_TYPE = 'image/webp';

/** Every address the showcase makes: Hannah's first, then her friends'. */
export const SHOWCASE_EMAILS = [HANNAH.email, ...FRIENDS.map((f) => f.email)];

/** Each map's history, by a name for the messages. */
export const SHOWCASE_HISTORIES = {
  [HANNAH.mapName]: HANNAH_HISTORY,
  [COUPLE_MAP.name]: COUPLE_MAP.history,
  [FAMILY_MAP.name]: FAMILY_MAP.history,
  ...Object.fromEntries(FRIENDS.map((f) => [f.mapName, f.history])),
};

/** Where the user's showcase photos are, by default: beside the projects, in Design Files. */
export const DEFAULT_SHOWCASE_PHOTOS = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../../../../Design Files/MyPlanetView/showcase-photos');

/** Every landmark the histories name. -> a Set of slugs */
export function showcaseLandmarkSlugs() {
  const slugs = new Set();
  for (const history of Object.values(SHOWCASE_HISTORIES)) {
    for (const slug of historyLandmarkSlugs(history, plannedHistoryPhotos({ trips: history.trips, loose: history.loosePhotos }))) slugs.add(slug);
  }
  return slugs;
}

/** Every photo of people the histories use (names, without `people/`). -> a Set */
export function showcasePeoplePictures() {
  const names = new Set();
  for (const history of Object.values(SHOWCASE_HISTORIES)) for (const name of historyPeoplePictures(history)) names.add(name);
  // The picks of moments, One Shots and the bucket list name them too
  const picks = [
    ...(HANNAH_HISTORY.moments ?? []).flatMap((m) => [m.photos].flat()),
    ...(HANNAH_HISTORY.oneShots ?? []).flatMap((o) => [o.photos].flat()),
    ...(HANNAH_HISTORY.bucketList ?? []).flatMap((b) => [b.tick?.photos].flat()),
  ];
  for (const pick of picks) if (isPeoplePicture(pick?.picture)) names.add(pick.picture.slice('people/'.length));
  return names;
}

/**
 * What stops the showcase being made, in words, or [] when nothing does: a production
 * database, landmarks the database lacks, and (with somewhere to put photos) the photos of
 * people missing from the folder.
 */
export async function showcaseProblems({ photosFolder = DEFAULT_SHOWCASE_PHOTOS, hasBucket = Boolean(process.env.STORAGE_PRIVATE_BUCKET) } = {}) {
  const problems = [];
  if (process.env.IS_PRODUCTION_DATABASE === 'true') problems.push('this is the production database (IS_PRODUCTION_DATABASE=true): the showcase is for development only');
  const slugs = [...showcaseLandmarkSlugs()];
  const found = await prisma.landmark.findMany({ where: { slug: { in: slugs } }, select: { slug: true } });
  const have = new Set(found.map((row) => row.slug));
  const missing = slugs.filter((slug) => !have.has(slug));
  if (missing.length) problems.push(`${missing.length} of the landmarks the showcase names aren't in the database (${missing.slice(0, 5).join(', ')}${missing.length > 5 ? ', …' : ''}): run the seed or npm run db:reference first`);
  if (hasBucket) {
    const peopleDir = path.join(photosFolder, 'people', 'web');
    const files = new Set(await fs.readdir(peopleDir).catch(() => []));
    const lacking = [...showcasePeoplePictures()].filter((name) => !files.has(`${name}-thumb.webp`) || !files.has(`${name}-display.webp`));
    if (lacking.length) {
      problems.push(`${lacking.length} photos of people aren't in ${peopleDir} (${lacking.slice(0, 4).join(', ')}${lacking.length > 4 ? ', …' : ''}): run node images/src/tools/showcase-photos.mjs "<showcase-photos folder>" first`);
    }
  }
  return problems;
}

/**
 * A signature as the passport keeps one: straight strokes in its 300 × 100 box, a name's
 * loops and an underline, the same for the same name every time. -> an SVG path
 */
export function signatureFor(name) {
  const random = seededRandom([...name].reduce((sum, c) => sum * 31 + c.charCodeAt(0), 7));
  const letters = Math.max(4, Math.min(9, name.length + 2));
  const points = [];
  const steps = letters * 9;
  for (let i = 0; i <= steps; i += 1) {
    const t = i / steps;
    const loop = Math.sin(t * letters * 2 * Math.PI);
    const x = 24 + t * 220 + 9 * Math.cos(t * letters * 2 * Math.PI + 0.6);
    const y = 54 - 26 * loop * (0.55 + 0.45 * Math.sin(t * Math.PI)) + (random() - 0.5) * 3 - t * 8;
    points.push([x, y]);
  }
  const clamp = (v, max) => Math.min(max - 1, Math.max(1, v));
  const stroke = (pts) => pts.map(([x, y], i) => `${i ? 'L' : 'M'}${clamp(x, 300).toFixed(1)} ${clamp(y, 100).toFixed(1)}`).join('');
  const underline = [
    [30, 84],
    [120, 80 + random() * 2],
    [210, 77 + random() * 2],
    [262, 72],
  ];
  const signature = stroke(points) + stroke(underline);
  const parsed = parseSignature(signature);
  if (parsed.error) throw new Error(`The signature drawn for ${name} isn't one the passport takes`);
  return parsed.value;
}

// A traveller's passport photo from the folder (`<name>.webp`), uploaded as the passport page
// uploads one: its own file in the private bucket, a MediaItem, the crop in the middle.
// Nothing when there's no such picture or nowhere to put it.
async function givePortrait({ travellerId, mapId, ownerId, name, passportDir }) {
  if (!passportDir || !process.env.STORAGE_PRIVATE_BUCKET) return false;
  const body = await fs.readFile(path.join(passportDir, `${name.toLowerCase()}.webp`)).catch(() => null);
  if (!body || !webpSize(body)) return false;
  const key = buildPortraitPictureKey({ mapId, contentType: PORTRAIT_TYPE });
  await putPrivateObject({ key, body, contentType: PORTRAIT_TYPE });
  const media = await prisma.mediaItem.create({
    data: { key, resource: 'portrait', kind: 'IMAGE', visibility: 'PRIVATE', contentType: PORTRAIT_TYPE, bytes: body.length, ownerId },
    select: { id: true },
  });
  await prisma.traveller.update({ where: { id: travellerId }, data: { portraitPictureId: media.id, portraitFocusX: 0.5, portraitFocusY: 0.5, portraitZoom: 1 } });
  return true;
}

// A traveller's own details, as the passport's "Travellers' details" saves them
const travellerDetails = (t) => ({
  name: t.name,
  lastName: t.lastName ?? null,
  birthDate: day(t.birthDate),
  birthCountryCode: t.birthCountryCode ?? null,
  nationalityCode: t.nationalityCode ?? null,
  homeCountryCode: t.homeCountryCode ?? null,
  favouriteCountryCode: t.favouriteCountryCode ?? null,
  signature: signatureFor(t.name),
});

/** The showcase's accounts (an earlier run's), gone as the admin's delete takes an account. -> how many */
export async function removeShowcase() {
  const users = await prisma.user.findMany({ where: { email: { in: SHOWCASE_EMAILS.filter((e) => e.endsWith('@example.com')) } }, select: { id: true } });
  if (!users.length) {
    await prisma.subscriptionRun.deleteMany({ where: { stripeSubscriptionId: { startsWith: 'sub_showcase_' } } });
    return 0;
  }
  const ids = users.map((u) => u.id);
  // No heirs: every map of theirs goes with them, not to one of the others
  await prisma.mapMember.deleteMany({ where: { OR: [{ userId: { in: ids } }, { map: { ownerId: { in: ids } } }] } });
  await prisma.shareInvite.deleteMany({ where: { invitedById: { in: ids } } });
  await prisma.friendChallenge.deleteMany({ where: { createdById: { in: ids } } });
  await prisma.vsGroup.deleteMany({ where: { createdById: { in: ids } } });
  // The made-up subscription: no Stripe to tell
  await prisma.subscription.deleteMany({ where: { userId: { in: ids }, stripeSubscriptionId: { startsWith: 'sub_showcase_' } } });
  // Its record outlives an account (the price numbers count it), so it goes by its own id
  await prisma.subscriptionRun.deleteMany({ where: { stripeSubscriptionId: { startsWith: 'sub_showcase_' } } });
  for (const id of ids) {
    const user = await prisma.user.findUniqueOrThrow({ where: { id } });
    await deleteUserMedia(user);
    await deleteUserById(id);
  }
  return ids.length;
}

// One login, made as the special accounts are, with its emails off
async function makeLogin({ email, name, maps }) {
  await createSpecialAccount({ email, name, membership: null, maps }, SHOWCASE_PASSWORD);
  const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
  await prisma.profile.upsert({
    where: { userId: user.id },
    create: { userId: user.id, onThisDayEmails: false, tripShareEmails: false, currency: 'gbp' },
    update: { onThisDayEmails: false, tripShareEmails: false, currency: 'gbp' },
  });
  return user.id;
}

// A user's maps, oldest first, each with its travellers
const mapsOf = (ownerId) =>
  prisma.travelMap.findMany({
    where: { ownerId },
    orderBy: [{ isDefault: 'desc' }, { createdAt: 'asc' }],
    select: { id: true, name: true, travellers: { select: { id: true, name: true }, orderBy: { position: 'asc' } } },
  });

/**
 * Makes the showcase: Hannah, her friends, their maps and everything between them. Only while
 * Hannah's address has no account, or with `again` (an earlier run's removed first).
 * `photosFolder` holds `people/web/` and `passport/web/`. `log` takes each line of progress.
 * -> `{ created: false }` when she's there already, else `{ created: true, counts, replaced }`
 */
export async function seedShowcase({ photosFolder = DEFAULT_SHOWCASE_PHOTOS, again = false, hasBucket, log = console.log } = {}) {
  const existing = await prisma.user.findUnique({ where: { email: HANNAH.email }, select: { id: true } });
  if (existing && !again) return { created: false, email: HANNAH.email };
  const problems = await showcaseProblems({ photosFolder, ...(hasBucket === undefined ? {} : { hasBucket }) });
  if (problems.length) throw new Error(`The showcase not made: ${problems.join('; ')}`);
  const replaced = await removeShowcase();

  disableAuthEmails();
  const pictureDirs = { ...MEDIA_PICTURE_DIRS, people: path.join(photosFolder, 'people', 'web') };
  const passportDir = path.join(photosFolder, 'passport', 'web');
  const now = new Date();

  // Hannah and her three maps
  const firstName = HANNAH.traveller.name;
  const hannahId = await makeLogin({
    email: HANNAH.email,
    name: HANNAH.name,
    maps: [
      { name: HANNAH.mapName, groupType: 'SOLO', travellers: [firstName] },
      { name: COUPLE_MAP.name, groupType: 'COUPLE', travellers: [firstName, BEN_TRAVELLER.name] },
      { name: FAMILY_MAP.name, groupType: 'FAMILY', travellers: [firstName, BEN_TRAVELLER.name, FAMILY_MAP.children.joel.name, FAMILY_MAP.children.claire.name] },
    ],
  });
  const settings = cleanMapSettings(HANNAH.mapSettings);
  if (!settings.ok) throw new Error('The showcase’s map settings aren’t ones the site takes');
  await prisma.profile.update({ where: { userId: hannahId }, data: { mapSettings: settings.value } });

  // First Class, paid yearly with two extra maps, as Stripe's webhook would leave it
  const { plan, interval, extraMaps, renewsOn } = HANNAH.subscription;
  await prisma.subscription.create({
    data: {
      userId: hannahId,
      stripeCustomerId: 'cus_showcase_hannah',
      stripeSubscriptionId: 'sub_showcase_hannah',
      plan,
      interval,
      status: 'active',
      extraMaps,
      currency: 'gbp',
      currentPeriodEnd: new Date(Math.max(day(renewsOn).getTime(), now.getTime() + 30 * DAY_MS)),
    },
  });
  await prisma.subscriptionRun.create({
    data: { userId: hannahId, stripeSubscriptionId: 'sub_showcase_hannah', plan, interval, startedAt: new Date('2024-08-14T10:00:00.000Z'), paidAt: new Date('2024-08-14T10:00:00.000Z') },
  });

  // Her friends, each with a map of their own
  const friendIds = {};
  for (const friend of FRIENDS) {
    friendIds[friend.key] = await makeLogin({ email: friend.email, name: friend.name, maps: [{ name: friend.mapName, groupType: 'SOLO', travellers: [friend.name.split(' ')[0]] }] });
  }
  const benId = friendIds.ben;

  // The maps set up: the UK in its nations, England home, the extra two on the plan
  const [main, couple, family] = await mapsOf(hannahId);
  const mapSetUp = { splitUk: true, homeCountryCode: 'GB' };
  await prisma.travelMap.update({ where: { id: main.id }, data: { ...mapSetUp, linkAccess: 'ANYONE_WITH_LINK', visitedLook: 'BOTH' } });
  await prisma.travelMap.update({ where: { id: couple.id }, data: { ...mapSetUp, passportColour: COUPLE_MAP.passportColour, upgradedAt: new Date(now.getTime() - 2 * 60 * 1000) } });
  await prisma.travelMap.update({ where: { id: family.id }, data: { ...mapSetUp, passportColour: FAMILY_MAP.passportColour, upgradedAt: new Date(now.getTime() - 60 * 1000) } });

  // Their people: Hannah on all three, Ben (linked to his login) on two, the children
  const people = { hannah: HANNAH.traveller, ben: BEN_TRAVELLER, ...FAMILY_MAP.children };
  const travellerIds = {};
  for (const [map, keys] of [
    [main, ['hannah']],
    [couple, COUPLE_MAP.travellers],
    [family, FAMILY_MAP.travellers],
  ]) {
    travellerIds[map.id] = {};
    for (const [index, key] of keys.entries()) {
      const travellerId = map.travellers[index].id;
      travellerIds[map.id][key] = travellerId;
      await prisma.traveller.update({ where: { id: travellerId }, data: { ...travellerDetails(people[key]), ...(key === 'ben' ? { userId: benId } : {}) } });
    }
  }

  // Who has access: Ben co-owns the couple's and family maps and edits Hannah's own, Priya
  // views it, her mum hasn't answered her invite yet, and Priya's map is shared with Hannah
  await prisma.mapMember.createMany({
    data: [
      { mapId: couple.id, userId: benId, role: 'CO_OWNER' },
      { mapId: family.id, userId: benId, role: 'CO_OWNER' },
      ...SHOWCASE_SHARING.mainMap.map((m) => ({ mapId: main.id, userId: friendIds[m.friend], role: m.role })),
    ],
  });
  for (const invite of SHOWCASE_SHARING.invites) {
    await prisma.shareInvite.create({
      data: { email: invite.email, role: invite.role, mapId: main.id, invitedById: hannahId, tokenHash: hashInviteToken(generateInviteToken()), expiresAt: new Date(now.getTime() + 14 * DAY_MS) },
    });
  }
  const friendMaps = {};
  for (const friend of FRIENDS) friendMaps[friend.key] = (await mapsOf(friendIds[friend.key]))[0];
  for (const shared of SHOWCASE_SHARING.sharedWithHannah) {
    await prisma.mapMember.create({ data: { mapId: friendMaps[shared.friend].id, userId: hannahId, role: shared.role } });
  }

  // The travel: Hannah's three maps, then each friend's
  const counts = {};
  const histories = [
    { label: HANNAH.mapName, history: HANNAH_HISTORY, map: main, userId: hannahId, seeds: { photos: 2026, positions: 1405 } },
    { label: COUPLE_MAP.name, history: COUPLE_MAP.history, map: couple, userId: hannahId, seeds: { photos: 1407, positions: 617 } },
    { label: FAMILY_MAP.name, history: FAMILY_MAP.history, map: family, userId: hannahId, seeds: { photos: 1802, positions: 319 } },
    ...FRIENDS.map((friend, i) => ({ label: friend.mapName, history: friend.history, map: friendMaps[friend.key], userId: friendIds[friend.key], seeds: { photos: 500 + i, positions: 900 + i } })),
  ];
  let gameId = null;
  for (const { label, history, map, userId, seeds } of histories) {
    const ids = travellerIds[map.id] ?? { me: map.travellers[0].id };
    const made = await seedTravelHistory({ history, mapId: map.id, userId, travellerIds: ids, splitUk: true, pictureDirs, seeds, label });
    counts[label] = { trips: made.trips, places: made.places, photos: made.photos, moments: made.moments, oneShots: made.oneShots };
    if (map.id === main.id) gameId = made.gameId;
    log(`✅ ${label}: ${made.trips} trips, ${made.places} places, ${made.photos} photos, ${made.moments} moments, ${made.oneShots} One Shots`);
  }

  // Passport photos, when the user has put them in the folder
  let portraits = 0;
  for (const [mapId, ids] of Object.entries(travellerIds)) {
    for (const [key, travellerId] of Object.entries(ids)) {
      if (await givePortrait({ travellerId, mapId, ownerId: hannahId, name: key, passportDir })) portraits += 1;
    }
  }

  // The friends' scores on Hannah's guess game
  if (gameId) {
    for (const [i, play] of HANNAH_HISTORY.guessGame.plays.entries()) {
      const finishedAt = new Date(now.getTime() - (i * 3 + 2) * DAY_MS);
      await prisma.guessPlay.create({
        data: { gameId, points: play.points, score: play.points.reduce((sum, p) => sum + p, 0), name: play.name, finishedAt, createdAt: new Date(finishedAt.getTime() - 6 * 60 * 1000) },
      });
    }
  }

  // The challenges and the Vs group, everyone in them: Ben's challenges count the couple's
  // map (his photos are there), his Vs place his own map
  const challengeMap = (key) => (key === 'ben' ? couple.id : friendMaps[key].id);
  const madeChallenges = [];
  for (const challenge of SHOWCASE_CHALLENGES) {
    const made = await prisma.friendChallenge.create({
      data: {
        title: challenge.title,
        measure: challenge.measure,
        startsOn: day(challenge.startsOn),
        endsOn: day(challenge.endsOn),
        target: challenge.target ?? null,
        joinCode: normaliseShareCode(challenge.code),
        createdById: hannahId,
        entries: {
          create: [
            { userId: hannahId, mapId: main.id },
            ...FRIENDS.map((f, i) => ({ userId: friendIds[f.key], mapId: challengeMap(f.key), joinedAt: new Date(now.getTime() - (20 - i) * DAY_MS) })),
          ],
        },
      },
    });
    madeChallenges.push(made);
  }
  // Each board counted now, and one past its final count settled (docs/JOBS.md job 23), so a
  // challenge Hannah has won earns its badge with the rest below, never as a first visit's pop-up
  for (const challenge of madeChallenges) await challengeBoard(challenge, { now });
  await prisma.vsGroup.create({
    data: {
      title: SHOWCASE_VS_GROUP.title,
      joinCode: normaliseShareCode(SHOWCASE_VS_GROUP.code),
      createdById: hannahId,
      members: { create: [{ userId: hannahId, mapId: main.id }, ...FRIENDS.map((f) => ({ userId: friendIds[f.key], mapId: friendMaps[f.key].id }))] },
    },
  });

  // Badges and goals awarded quietly, a few days back, so no pop-up greets the first visit
  const earlier = new Date(now.getTime() - 3 * DAY_MS);
  for (const map of [main, couple, family]) {
    await mapBadges(map.id, { award: true });
    await mapGoals(map.id, { award: true });
    await prisma.badgeAward.updateMany({ where: { mapId: map.id }, data: { earnedAt: earlier } });
  }

  log(`✅ The showcase: ${HANNAH.email} (First Class, three maps) and ${FRIENDS.length} friends, every password ${SHOWCASE_PASSWORD}${portraits ? `, ${portraits} passport photos` : ''}`);
  return { created: true, email: HANNAH.email, counts, portraits, replaced: replaced > 0, mapIds: { main: main.id, couple: couple.id, family: family.id } };
}

