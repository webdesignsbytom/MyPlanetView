// The showcase account (20 Dec 2026, the user's wish: an account that looks well used, for
// photos of every page and panel, used in promo): Hannah Taylor, a First Class member with
// three maps (her own, a couple's with Ben and a family's with Joel and Claire), and five
// friends to fill the challenges, the Vs group, the guess game's scores and who has access.
// The data is data/showcase.js; each map's history is made by seed/travelHistory.js, as Maya's.
//
// Run by `npm run seed:showcase` (scripts/seed-showcase.mjs), on a development database only:
// it refuses one marked IS_PRODUCTION_DATABASE=true unless made for the live site (`live`, 26 Dec
// 2026), with a new random password, printed, as the live site's other accounts get. It never
// wipes anything: it adds the accounts only while Hannah's address has none, or with `again`
// removes the earlier run's and makes them afresh. Its addresses are on the site's own domain
// (data/showcase.js), which no one else has; of the earlier runs' Gmail ones it only ever removes
// an account that signs in with the showcase's password, 12345678 (as the dev seed's), and
// refuses to run while one is there that doesn't; the first runs' @example.com accounts go
// whenever it runs.
//
// The photos of people come from the user's own folder (showcase-photos/, made ready by
// images/src/tools/showcase-photos.mjs: `people/web/` and `passport/web/`), never the repo.
// Without STORAGE_PRIVATE_BUCKET the photos are skipped, as every seed's are.
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { verifyPassword } from 'better-auth/crypto';
import { prisma } from '../../src/prisma.js';
import { deleteUserMedia, disableAuthEmails } from '../../src/auth.js';
import { deleteUserById } from '../../src/domain/users.js';
import { buildPortraitPictureKey, putPrivateObject } from '../../src/services/s3/mediaService.js';
import { mapBadges, mapGoals } from '../../src/services/travel/achievements.js';
import { challengeBoard } from '../../src/services/travel/challenges.js';
import { parseChallengeInput } from '../../src/utils/challenges.js';
import { planPrice } from '../../src/utils/constants/plans.js';
import { SHOP_PRODUCTS } from '../../src/utils/constants/shopProducts.js';
import { GIFT_REASON } from '../../src/utils/gifts.js';
import { cleanMapSettings } from '../../src/utils/mapSettings.js';
import { addMonths } from '../../src/utils/plans.js';
import { REFERRAL_LABEL, referralCodeFor, referralRewardFor } from '../../src/utils/referrals.js';
import { itemPricePence, parseRecipient, postagePence } from '../../src/utils/shop.js';
import { parseSignature } from '../../src/utils/travellerPassport.js';
import { formatShareCode, generateInviteToken, generateShareCode, hashInviteToken, normaliseShareCode } from '../../src/utils/shareCodes.js';
import { BusinessSiteUrl, BusinessUrl } from '../../src/utils/constants/siteConstants.js';
import { mapsNamed, seedPassword } from './specialAccountRules.js';
import { createSpecialAccount } from './specialAccounts.js';
import { FOR_LIFE_ENDS_AT } from '../../src/utils/promoCodes.js';
import { day } from './travel.js';
import { historyLandmarkSlugs, historyPeoplePictures, isPeoplePicture, MEDIA_PICTURE_DIRS, plannedHistoryPhotos, seedTravelHistory, seededRandom, webpSize } from './travelHistory.js';
import {
  BEN_TRAVELLER,
  COUPLE_MAP,
  FAMILY_MAP,
  FRIENDS,
  HANNAH,
  HANNAH_BINNED_MAP,
  HANNAH_FREE_PICTURES,
  HANNAH_GIFTS,
  HANNAH_HISTORY,
  HANNAH_INVITES,
  HANNAH_SHOP_ORDERS,
  OLD_SHOWCASE_EMAILS,
  SHOWCASE_CHALLENGES,
  SHOWCASE_PASSWORD,
  SHOWCASE_PLACE_PICTURES,
  SHOWCASE_SHARING,
  SHOWCASE_TRAVEL_COPY,
  SHOWCASE_VS_GROUPS,
} from './data/showcase.js';
import { DAY_MS, HOUR_MS, MINUTE_MS } from '../../src/utils/time.js';
import { clamp } from '../../src/utils/numbers.js';

const PORTRAIT_TYPE = 'image/webp';
// The dev server, for the demo map's link when the showcase isn't the live site's
const DEV_SITE = 'http://localhost:5173';

/** Every address the showcase makes: Hannah's first, then her friends'. */
export const SHOWCASE_EMAILS = [HANNAH.email, ...FRIENDS.map((f) => f.email)];

/**
 * What Hannah's main map, the demo map, keeps (data/showcase.js): her photos of people, her free
 * landmark pictures and the place pictures given (by default all of them). -> `(picture) => bool`
 */
export function demoMapKeeps(placePictures = SHOWCASE_PLACE_PICTURES) {
  const kept = new Set([...HANNAH_FREE_PICTURES, ...placePictures]);
  return (picture) => isPeoplePicture(picture) || kept.has(picture);
}

/** The demo map's rule once every place picture is in the folder. */
export const onDemoMap = demoMapKeeps();

/** The place pictures in the folder (`places/web/`, thumbnail and display copy). -> slugs */
export async function placePicturesIn(photosFolder) {
  const files = new Set(await fs.readdir(path.join(photosFolder, 'places', 'web')).catch(() => []));
  return SHOWCASE_PLACE_PICTURES.filter((slug) => files.has(`${slug}-thumb.webp`) && files.has(`${slug}-display.webp`));
}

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
 * What stops the showcase being made, in words, or [] when nothing does: a production database
 * (unless `live`, the live site's demo account, 26 Dec 2026), landmarks the database lacks, an address someone else has, and (with
 * somewhere to put photos) the photos of people missing from the folder. A place picture not in
 * the folder yet stops nothing: the demo map leaves its photos out and ticks the landmark.
 */
export async function showcaseProblems({ photosFolder = DEFAULT_SHOWCASE_PHOTOS, hasBucket = Boolean(process.env.STORAGE_PRIVATE_BUCKET), live = false } = {}) {
  const problems = [];
  if (process.env.IS_PRODUCTION_DATABASE === 'true' && !live) problems.push('this is the production database (IS_PRODUCTION_DATABASE=true): the showcase is for development only, unless made with --live');
  const slugs = [...showcaseLandmarkSlugs()];
  const found = await prisma.landmark.findMany({ where: { slug: { in: slugs } }, select: { slug: true } });
  const have = new Set(found.map((row) => row.slug));
  const missing = slugs.filter((slug) => !have.has(slug));
  if (missing.length) problems.push(`${missing.length} of the landmarks the showcase names aren't in the database (${missing.slice(0, 5).join(', ')}${missing.length > 5 ? ', …' : ''}): run the seed or npm run db:reference first`);
  const theirs = (await showcaseAccounts()).filter((user) => !user.ours);
  if (theirs.length) problems.push(`${theirs.map((u) => u.email).join(', ')} already ha${theirs.length > 1 ? 've accounts' : 's an account'} the showcase didn't make (another password): it's never removed, so the showcase can't use the address`);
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
  const letters = clamp(name.length + 2, 4, 9);
  const points = [];
  const steps = letters * 9;
  for (let i = 0; i <= steps; i += 1) {
    const t = i / steps;
    const loop = Math.sin(t * letters * 2 * Math.PI);
    const x = 24 + t * 220 + 9 * Math.cos(t * letters * 2 * Math.PI + 0.6);
    const y = 54 - 26 * loop * (0.55 + 0.45 * Math.sin(t * Math.PI)) + (random() - 0.5) * 3 - t * 8;
    points.push([x, y]);
  }
  const inside = (v, max) => clamp(v, 1, max - 1);
  const stroke = (pts) => pts.map(([x, y], i) => `${i ? 'L' : 'M'}${inside(x, 300).toFixed(1)} ${inside(y, 100).toFixed(1)}`).join('');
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

/**
 * The accounts at the showcase's addresses, now or the first runs', each with whether the
 * showcase made it: one on the site's own domain or @example.com (no one else has one), or one
 * signing in with the showcase's password.
 * -> `[{ id, email, ours }]`
 */
export async function showcaseAccounts() {
  const users = await prisma.user.findMany({
    where: { email: { in: [...SHOWCASE_EMAILS, ...OLD_SHOWCASE_EMAILS] } },
    select: { id: true, email: true, accounts: { where: { providerId: 'credential' }, select: { password: true } } },
  });
  return Promise.all(
    users.map(async (user) => {
      const hash = user.accounts[0]?.password;
      const ours = user.email.endsWith(`@${BusinessUrl}`) || user.email.endsWith('@example.com') || (Boolean(hash) && (await verifyPassword({ hash, password: SHOWCASE_PASSWORD })));
      return { id: user.id, email: user.email, ours };
    }),
  );
}

/** The showcase's accounts (an earlier run's, only those it made), gone as the admin's delete takes an account. -> how many */
export async function removeShowcase() {
  await removeLeftovers();
  const users = (await showcaseAccounts()).filter((user) => user.ours);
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
  // What outlives an account (a gift's buyer and a shop order's are set null): theirs go too
  await prisma.giftCode.deleteMany({ where: { OR: [{ buyerId: { in: ids } }, { redeemedById: { in: ids } }] } });
  await prisma.shopOrder.deleteMany({ where: { userId: { in: ids } } });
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

// A challenge or showdown group at one of the showcase's own codes keeps going when its maker's
// account goes some other way (the admin's delete sets its maker null), and the next run's fixed
// code is then taken (1 Jan 2027): those with no maker go too
async function removeLeftovers() {
  const codes = (specs) => specs.map((spec) => normaliseShareCode(spec.code));
  await prisma.friendChallenge.deleteMany({ where: { createdById: null, joinCode: { in: codes(SHOWCASE_CHALLENGES) } } });
  await prisma.vsGroup.deleteMany({ where: { createdById: null, joinCode: { in: codes(SHOWCASE_VS_GROUPS) } } });
}

// One login, made as the special accounts are, with its emails off
async function makeLogin({ email, name, maps, membership = null }, password) {
  await createSpecialAccount({ email, name, membership, maps }, password);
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
 * Hannah's address has no account, or with `again` (an earlier run's removed first). `live`
 * makes it on the live site as its demo account, with a new random password for its accounts.
 * `photosFolder` holds `people/web/`, `places/web/` and `passport/web/`. `log` takes each line of progress.
 * -> `{ created: false }` when she's there already, else `{ created: true, counts, replaced,
 * demoLink, password }` (the demo map's share link; the accounts' password)
 */
export async function seedShowcase({ photosFolder = DEFAULT_SHOWCASE_PHOTOS, again = false, hasBucket, live = false, log = console.log } = {}) {
  const existing = await prisma.user.findUnique({ where: { email: HANNAH.email }, select: { id: true } });
  if (existing && !again) return { created: false, email: HANNAH.email };
  const problems = await showcaseProblems({ photosFolder, live, ...(hasBucket === undefined ? {} : { hasBucket }) });
  if (problems.length) throw new Error(`The showcase not made: ${problems.join('; ')}`);
  // Made afresh, the demo map keeps its share code, so the links already given out still work
  const demoCode = existing ? (await prisma.travelMap.findFirst({ where: { ownerId: existing.id, name: HANNAH.mapName }, select: { shareCode: true } }))?.shareCode : null;
  const replaced = await removeShowcase();
  // The live site's accounts get a new random password (the dev one is in the public repo)
  const password = live ? seedPassword() : SHOWCASE_PASSWORD;
  // The place pictures there are so far: the demo map leaves out the others' photos (ticked instead)
  const places = await placePicturesIn(photosFolder);
  if (places.length < SHOWCASE_PLACE_PICTURES.length) {
    log(`ℹ️  ${SHOWCASE_PLACE_PICTURES.length - places.length} of the ${SHOWCASE_PLACE_PICTURES.length} place pictures aren't in the folder yet: those landmarks are ticked on the demo map, with no photo`);
  }

  disableAuthEmails();
  // The data's join codes are in the public repo: on the live site each is a new random one
  const joinCodeOf = (spec) => (live ? generateShareCode() : normaliseShareCode(spec.code));
  const pictureDirs = { ...MEDIA_PICTURE_DIRS, people: path.join(photosFolder, 'people', 'web'), places: path.join(photosFolder, 'places', 'web') };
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
  }, password);
  const settings = cleanMapSettings(HANNAH.mapSettings);
  if (!settings.ok) throw new Error('The showcase’s map settings aren’t ones the site takes');
  await prisma.profile.update({ where: { userId: hannahId }, data: { mapSettings: settings.value } });

  // First Class, paid yearly, as Stripe's webhook would leave it; on the live site a grant for
  // life instead (no made-up subscription there: the admin's numbers would count it as paid)
  const { plan, interval, extraMaps, renewsOn } = HANNAH.subscription;
  if (live) await prisma.planGrant.create({ data: liveGrant(hannahId, { plan, extraMaps }) });
  else await prisma.subscription.create({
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
  if (!live) await prisma.subscriptionRun.create({
    data: { userId: hannahId, stripeSubscriptionId: 'sub_showcase_hannah', plan, interval, startedAt: new Date('2024-08-14T10:00:00.000Z'), paidAt: new Date('2024-08-14T10:00:00.000Z') },
  });

  // Her friends, each with a map of their own; a paying friend's made-up subscription as hers
  const friendIds = {};
  for (const friend of FRIENDS) {
    const id = await makeLogin({ email: friend.email, name: friend.name, maps: [{ name: friend.mapName, groupType: 'SOLO', travellers: [friend.name.split(' ')[0]] }] }, password);
    friendIds[friend.key] = id;
    if (!friend.subscription) continue;
    if (live) {
      await prisma.planGrant.create({ data: liveGrant(id, { plan: friend.subscription.plan, extraMaps: 0 }) });
      continue;
    }
    const since = new Date(`${friend.subscription.since}T10:00:00.000Z`);
    const stripeSubscriptionId = `sub_showcase_${friend.key}`;
    await prisma.subscription.create({
      data: {
        userId: id,
        stripeCustomerId: `cus_showcase_${friend.key}`,
        stripeSubscriptionId,
        plan: friend.subscription.plan,
        interval: friend.subscription.interval,
        status: 'active',
        extraMaps: 0,
        currency: 'gbp',
        currentPeriodEnd: new Date(now.getTime() + 20 * DAY_MS),
      },
    });
    await prisma.subscriptionRun.create({ data: { userId: id, stripeSubscriptionId, plan: friend.subscription.plan, interval: friend.subscription.interval, startedAt: since, paidAt: since } });
  }
  const benId = friendIds.ben;
  // Who's who: Hannah or a friend, by the data's keys
  const userOf = (key) => (key === 'hannah' ? hannahId : friendIds[key]);

  // The maps set up: the UK in its nations, England home, the extra two on the plan
  const [main, couple, family] = mapsNamed(await mapsOf(hannahId), [HANNAH.mapName, COUPLE_MAP.name, FAMILY_MAP.name]);
  const mapSetUp = { splitUk: true, homeCountryCode: 'GB' };
  await prisma.travelMap.update({ where: { id: main.id }, data: { ...mapSetUp, linkAccess: 'ANYONE_WITH_LINK', ...HANNAH.visitedLook, ...(demoCode ? { shareCode: demoCode } : {}) } });
  await prisma.travelMap.update({ where: { id: couple.id }, data: { ...mapSetUp, passportColour: COUPLE_MAP.passportColour, upgradedAt: new Date(now.getTime() - 2 * MINUTE_MS) } });
  await prisma.travelMap.update({ where: { id: family.id }, data: { ...mapSetUp, passportColour: FAMILY_MAP.passportColour, upgradedAt: new Date(now.getTime() - MINUTE_MS) } });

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

  // Who has access: Ben co-owns the couple's and family maps and edits Hannah's own, Priya and
  // Chloe view it, her mum hasn't answered her invite yet, and three friends share theirs with her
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
    { label: HANNAH.mapName, history: HANNAH_HISTORY, map: main, userId: hannahId, seeds: { photos: 2026, positions: 1405 }, keepPicture: demoMapKeeps(places) },
    { label: COUPLE_MAP.name, history: COUPLE_MAP.history, map: couple, userId: hannahId, seeds: { photos: 1407, positions: 617 } },
    { label: FAMILY_MAP.name, history: FAMILY_MAP.history, map: family, userId: hannahId, seeds: { photos: 1802, positions: 319 } },
    ...FRIENDS.map((friend, i) => ({ label: friend.mapName, history: friend.history, map: friendMaps[friend.key], userId: friendIds[friend.key], seeds: { photos: 500 + i, positions: 900 + i } })),
  ];
  let gameId = null;
  let gameLandmarks = [];
  // Each map's photos (in the order taken) and trips, for the proofs, shared trips and copies
  const photosOn = {};
  const tripsOn = {};
  for (const { label, history, map, userId, seeds, keepPicture } of histories) {
    const ids = travellerIds[map.id] ?? { me: map.travellers[0].id };
    const made = await seedTravelHistory({ history, mapId: map.id, userId, travellerIds: ids, splitUk: true, pictureDirs, keepPicture, seeds, label });
    counts[label] = { trips: made.trips, places: made.places, photos: made.photos, moments: made.moments, oneShots: made.oneShots };
    photosOn[map.id] = made.made;
    tripsOn[map.id] = made.tripIds;
    if (map.id === main.id) {
      gameId = made.gameId;
      gameLandmarks = made.gameLandmarks;
    }
    log(`✅ ${label}: ${made.trips} trips, ${made.places} places, ${made.photos} photos, ${made.moments} moments, ${made.oneShots} One Shots`);
  }
  // Someone's own map (Hannah's main one), and the map their challenges count (Ben's: the couple's)
  const ownMapOf = (key) => (key === 'hannah' ? main.id : friendMaps[key].id);
  const challengeMapOf = (key) => (key === 'ben' ? couple.id : ownMapOf(key));
  const tripOn = (key, tripKey) => {
    const id = tripsOn[ownMapOf(key)]?.[tripKey];
    if (!id) throw new Error(`The showcase names a trip ${key} hasn't got: ${tripKey}`);
    return id;
  };

  // Trips shared one by one, and the group trip on Hannah's own map too
  for (const share of SHOWCASE_SHARING.trips) {
    const tripId = tripOn(share.on, share.trip);
    await prisma.tripMember.create({ data: { tripId, userId: userOf(share.with), role: share.role } });
    if (share.addToMap) await prisma.tripMap.create({ data: { tripId, mapId: ownMapOf(share.with), addedById: userOf(share.with), addedAt: new Date(now.getTime() - 9 * DAY_MS) } });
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
    // As many rounds' points as the game has (fewer while place pictures are still to come)
    for (const [i, play] of HANNAH_HISTORY.guessGame.plays.entries()) {
      const finishedAt = new Date(now.getTime() - (i * 3 + 2) * DAY_MS);
      const points = play.points.slice(0, gameLandmarks.length);
      await prisma.guessPlay.create({
        data: { gameId, points, score: points.reduce((sum, p) => sum + p, 0), name: play.name, finishedAt, createdAt: new Date(finishedAt.getTime() - 6 * MINUTE_MS) },
      });
    }
  }

  // The friends challenges, one of every kind, each counting its people's maps
  const challenges = [];
  for (const spec of SHOWCASE_CHALLENGES) challenges.push(await makeChallenge(spec, { now, userOf, challengeMapOf, photosOn, joinCode: joinCodeOf(spec) }));
  // Each board counted now, and those past their final count settled (docs/history/HISTORY.md job 23), so
  // a challenge Hannah has won earns its badge with the rest below, never as a first visit's pop-up
  for (const challenge of challenges) await challengeBoard(challenge, { now });
  for (const [i, spec] of SHOWCASE_CHALLENGES.entries()) await markHannahSeen(challenges[i], spec, { now, userOf, hannahId });

  // Vs mode: everyone's own map counts
  for (const spec of SHOWCASE_VS_GROUPS) {
    await prisma.vsGroup.create({
      data: {
        title: spec.title,
        joinCode: joinCodeOf(spec),
        createdById: userOf(spec.by),
        members: { create: spec.people.map((key, i) => ({ userId: userOf(key), mapId: ownMapOf(key), joinedAt: new Date(now.getTime() - (30 - i) * DAY_MS) })) },
      },
    });
  }

  await seedAccountExtras({ now, live, hannahId, userOf, friendIds, family, travellerIds, photosOn, tripsOn, benMapId: friendMaps.ben.id });

  // Badges and goals awarded quietly, a few days back, so no pop-up greets the first visit
  const earlier = new Date(now.getTime() - 3 * DAY_MS);
  for (const mapId of [main.id, couple.id, family.id, ...FRIENDS.map((f) => friendMaps[f.key].id)]) {
    await mapBadges(mapId, { award: true });
    await mapGoals(mapId, { award: true });
    await prisma.badgeAward.updateMany({ where: { mapId }, data: { earnedAt: earlier } });
  }

  // The demo map's share link: the live site's, or the dev server's
  const { shareCode } = await prisma.travelMap.findUniqueOrThrow({ where: { id: main.id }, select: { shareCode: true } });
  const demoLink = `${live ? BusinessSiteUrl : DEV_SITE}/shared/${formatShareCode(shareCode)}`;
  log(`✅ The showcase: ${HANNAH.email} (First Class, three maps) and ${FRIENDS.length} friends${live ? '' : `, every password ${password}`}${portraits ? `, ${portraits} passport photos` : ''}`);
  log(`🔗 The demo map: ${demoLink}`);
  return { created: true, email: HANNAH.email, counts, portraits, replaced: replaced > 0, demoLink, password, mapIds: { main: main.id, couple: couple.id, family: family.id } };
}

/**
 * One of a map's photos, as a challenge's proof picks it: on `trip`, of `picture` or taken at
 * `landmark`, the `index`th (in the order taken), never a hidden one. -> the photo, or undefined
 */
export const pickPhoto = (photos, { trip, picture, landmark, index = 0 }) =>
  photos.filter((p) => !p.hidden && (trip ? p.trip === trip : true) && (picture ? p.slug === picture : true) && (landmark ? p.landmark === landmark : true))[index];

// A showcase account's plan on the live site: granted for life, as the special accounts' are
const liveGrant = (userId, { plan, extraMaps }) => ({ userId, plan, startsAt: new Date(), endsAt: FOR_LIFE_ENDS_AT, extraMaps, reason: 'Showcase account (the demo map)' });

// A day in the data at a time of day, UTC
const dayAt = (iso, hour = 10) => new Date(`${iso}T${String(hour).padStart(2, '0')}:00:00.000Z`);

// One friends challenge: checked as the site checks one, its people joined a day or so apart
// (the starter first), a list's things, and the photos added as proofs
async function makeChallenge(spec, { now, userOf, challengeMapOf, photosOn, joinCode }) {
  const parsed = parseChallengeInput({
    title: spec.title,
    measure: spec.measure,
    startsOn: spec.startsOn ?? null,
    endsOn: spec.endsOn ?? null,
    target: spec.target ?? null,
    photosOnly: spec.photosOnly ?? false,
    oneShotList: spec.oneShotList ?? null,
    resultName: spec.resultName,
    items: spec.items,
  });
  if (!parsed.ok) throw new Error(`The showcase’s challenge “${spec.title}” isn’t one the site takes (${parsed.message})`);
  if (!spec.people.includes(spec.by)) throw new Error(`The showcase’s challenge “${spec.title}” has its starter outside it`);
  const createdAt = spec.createdOn ? dayAt(spec.createdOn, 9) : new Date(now.getTime() - 4 * DAY_MS);
  const lastJoin = now.getTime() - DAY_MS;
  const people = [spec.by, ...spec.people.filter((key) => key !== spec.by)];
  const challenge = await prisma.friendChallenge.create({
    data: {
      ...parsed.data,
      joinCode,
      createdById: userOf(spec.by),
      createdAt,
      entries: {
        create: people.map((key, i) => ({
          userId: userOf(key),
          mapId: challengeMapOf(key),
          joinedAt: new Date(Math.min(createdAt.getTime() + i * 27 * HOUR_MS, lastJoin + i * MINUTE_MS)),
        })),
      },
      ...(parsed.items ? { items: { create: parsed.items.map((item, position) => ({ ...item, position })) } } : {}),
    },
  });

  // The proofs, only with photos made (none without somewhere to put them)
  const things = parsed.items ? await prisma.friendChallengeItem.findMany({ where: { challengeId: challenge.id }, orderBy: { position: 'asc' }, select: { id: true } }) : [];
  for (const [key, proofs] of Object.entries(spec.proofs ?? {})) {
    const photos = photosOn[challengeMapOf(key)] ?? [];
    if (!photos.length) continue;
    for (const proof of proofs) {
      const photo = pickPhoto(photos, proof);
      if (!photo) throw new Error(`The showcase’s challenge “${spec.title}” names a photo ${key}’s map hasn’t got: ${JSON.stringify(proof)}`);
      const added = proof.fresh ? now.getTime() - 5 * HOUR_MS : Math.min(photo.uploadAt.getTime() + 2 * HOUR_MS, now.getTime() - 3 * DAY_MS);
      await prisma.friendChallengeProof.create({
        data: {
          challengeId: challenge.id,
          userId: userOf(key),
          photoId: photo.id,
          itemId: proof.item === undefined ? null : things[proof.item].id,
          amount: spec.measure === 'OWN_RESULTS' ? (proof.amount ?? 1) : null,
          note: proof.note ?? null,
          createdAt: new Date(added),
        },
      });
    }
  }
  return challenge;
}

// What Hannah has seen of a challenge: everything (an hour ago), or, with `news`, a board two
// days old (her friends' counts before their `gains`, her place `rankBefore`), so the list, the
// site bar and the page say what changed; a settled one's result seen unless `resultSeen: false`
async function markHannahSeen(challenge, spec, { now, userOf, hannahId }) {
  const entries = await prisma.friendChallengeEntry.findMany({ where: { challengeId: challenge.id }, select: { userId: true, count: true, rank: true } });
  const counts = Object.fromEntries(entries.map((e) => [e.userId, e.count]));
  for (const [key, gain] of Object.entries(spec.news?.gains ?? {})) counts[userOf(key)] = Math.max(0, counts[userOf(key)] - gain);
  const mine = entries.find((e) => e.userId === hannahId);
  await prisma.friendChallengeEntry.update({
    where: { challengeId_userId: { challengeId: challenge.id, userId: hannahId } },
    data: {
      seenAt: new Date(now.getTime() - (spec.news ? 2 * DAY_MS : HOUR_MS)),
      seenRank: spec.news?.rankBefore ?? mine.rank,
      seenCounts: counts,
      resultSeenAt: spec.resultSeen ? new Date(now.getTime() - 10 * DAY_MS) : null,
    },
  });
}

// The rest of Hannah's account: gifts she bought, friends she invited, her print shop orders, a
// map in the bin, and Ben's request for copies of the family's safari on his own map. On the live
// site none of the made-up money (gifts, orders, the referral credit: the admin's numbers would
// count them, and an unused gift code works), and her invite code is a random one
async function seedAccountExtras({ now, live, hannahId, userOf, friendIds, family, travellerIds, photosOn, tripsOn, benMapId }) {
  for (const gift of live ? [] : HANNAH_GIFTS) {
    const paidAt = dayAt(gift.paidOn, 11);
    let redeemed = {};
    if (gift.redeemedBy) {
      const startsAt = dayAt(gift.redeemedOn, 12);
      const grant = await prisma.planGrant.create({
        data: { userId: userOf(gift.redeemedBy), plan: gift.plan, startsAt, endsAt: addMonths(startsAt, gift.months), reason: GIFT_REASON },
        select: { id: true },
      });
      redeemed = { redeemedById: userOf(gift.redeemedBy), redeemedAt: startsAt, grantId: grant.id };
    }
    await prisma.giftCode.create({
      data: {
        code: generateShareCode(),
        plan: gift.plan,
        months: gift.months,
        amountPence: planPrice(gift.plan, 'YEAR', 'GBP'),
        currency: 'gbp',
        buyerId: hannahId,
        toName: gift.toName,
        message: gift.message,
        paidAt,
        createdAt: new Date(paidAt.getTime() - 4 * MINUTE_MS),
        ...redeemed,
      },
    });
  }

  // Her invite code, the friends who joined with it, and the month's credit Leo's payment gave
  const code = await prisma.promoCode.create({ data: { code: referralCodeFor(HANNAH.name, live ? undefined : Buffer.from([7, 19, 3, 26])), label: REFERRAL_LABEL, ownerId: hannahId }, select: { id: true } });
  for (const key of HANNAH_INVITES.joined) await prisma.profile.update({ where: { userId: friendIds[key] }, data: { promoCodeId: code.id } });
  const subscription = await prisma.subscription.findUnique({ where: { userId: hannahId } });
  for (const { friend, on } of live ? [] : HANNAH_INVITES.paid) {
    const reward = referralRewardFor({ subscription, now });
    const at = dayAt(on, 15);
    await prisma.referralReward.create({
      data: { referrerId: hannahId, friendId: friendIds[friend], kind: reward.kind, amountPence: reward.amountPence ?? null, currency: reward.currency ?? null, appliedAt: at, createdAt: at },
    });
  }

  for (const order of live ? [] : HANNAH_SHOP_ORDERS) {
    const product = SHOP_PRODUCTS.find((p) => p.key === order.productKey);
    const variant = product?.variants.find((v) => v.size === order.size && (order.frame ? v.frame === order.frame : true));
    const recipient = parseRecipient(order.recipient);
    if (!variant || !recipient.ok) throw new Error(`The showcase’s print shop order isn’t one the shop takes: ${order.productKey} ${order.size}`);
    const unitPence = itemPricePence(variant.fallbackCostPence);
    const shippingPence = 450;
    const paidAt = dayAt(order.paidOn, 14);
    const shipped = order.status === 'SHIPPED';
    await prisma.shopOrder.create({
      data: {
        userId: hannahId,
        status: order.status,
        productKey: product.key,
        variantId: variant.id,
        quantity: order.quantity,
        layout: order.layout ?? null,
        recipient: recipient.value,
        giftNote: order.giftNote ?? null,
        currency: 'gbp',
        unitPence,
        itemsPence: unitPence * order.quantity,
        postagePence: postagePence(shippingPence),
        totalPence: unitPence * order.quantity + postagePence(shippingPence),
        costPence: variant.fallbackCostPence * order.quantity + shippingPence,
        printfulStatus: shipped ? 'fulfilled' : 'inprocess',
        carrier: order.carrier ?? null,
        trackingNumber: order.trackingNumber ?? null,
        trackingUrl: order.trackingNumber ? `https://www.royalmail.com/track-your-item#/tracking-results/${order.trackingNumber}` : null,
        paidAt,
        sentAt: new Date(paidAt.getTime() + MINUTE_MS),
        shippedAt: shipped ? dayAt(order.shippedOn, 16) : null,
        endedAt: shipped ? dayAt(order.shippedOn, 16) : null,
        createdAt: new Date(paidAt.getTime() - 6 * MINUTE_MS),
      },
    });
  }

  await prisma.travelMap.create({
    data: {
      name: HANNAH_BINNED_MAP.name,
      groupType: 'SOLO',
      ownerId: hannahId,
      shareCode: generateShareCode(),
      createdAt: new Date(now.getTime() - 40 * DAY_MS),
      deletedAt: new Date(now.getTime() - HANNAH_BINNED_MAP.binnedDaysAgo * DAY_MS),
      travellers: { create: [{ name: HANNAH.traveller.name, lastName: HANNAH.traveller.lastName, userId: hannahId, position: 0 }] },
    },
  });

  const copyTrip = tripsOn[family.id]?.[SHOWCASE_TRAVEL_COPY.trip];
  if (!copyTrip) throw new Error(`The family map has no trip ${SHOWCASE_TRAVEL_COPY.trip} to copy`);
  await prisma.travelCopyRequest.create({
    data: {
      fromMapId: family.id,
      toMapId: benMapId,
      travellerId: travellerIds[family.id][SHOWCASE_TRAVEL_COPY.by],
      requestedById: userOf(SHOWCASE_TRAVEL_COPY.by),
      status: 'PENDING',
      tripIds: [copyTrip],
      momentIds: [],
      photoIds: (photosOn[family.id] ?? []).filter((p) => p.trip === SHOWCASE_TRAVEL_COPY.trip && !p.hidden).map((p) => p.id),
      createdAt: new Date(now.getTime() - DAY_MS),
    },
  });
}

