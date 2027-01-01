// `npm run seed:showcase` (prisma/seed/showcase.js): Hannah, a First Class member with three
// well-used maps, and her five friends, read back through the API as the site reads them:
// her maps, who has access (maps and trips), the passports with their signatures and photos, a
// challenge of every kind, the Vs groups, the guess game's scores, her friends' travels and the
// rest of her account (gifts, invites, print shop orders, the bin); then removed again, files and all.
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { data, inBucket, prisma, trackUser } from './helpers.js';
import { demoMapKeeps, onDemoMap, removeShowcase, seedShowcase, SHOWCASE_EMAILS, showcasePeoplePictures, showcaseProblems } from '../../prisma/seed/showcase.js';
import { keptHistoryPhotos, plannedHistoryPhotos } from '../../prisma/seed/travelHistory.js';
import { referralCodeFor } from '../../src/utils/referrals.js';
import {
  COUPLE_MAP,
  FAMILY_MAP,
  FRIENDS,
  HANNAH,
  HANNAH_GIFTS,
  HANNAH_HISTORY,
  OLD_SHOWCASE_EMAILS,
  SHOWCASE_CHALLENGES,
  SHOWCASE_PASSWORD,
  SHOWCASE_PLACE_PICTURES,
  SHOWCASE_SHARING,
  SHOWCASE_VS_GROUPS,
} from '../../prisma/seed/data/showcase.js';
import { CHALLENGE_MEASURES } from '../../src/utils/challenges.js';
import { BusinessSiteUrl } from '../../src/utils/constants/siteConstants.js';
import { FOR_LIFE_ENDS_AT } from '../../src/utils/promoCodes.js';
import { formatShareCode, normaliseShareCode } from '../../src/utils/shareCodes.js';
import { POSTCARD_FRONT_FONTS, POSTCARD_MESSAGE_FONTS } from '../../src/utils/postcards.js';

// A WebP file's header and no more: enough for the seed to read its size and store it
function fakeWebp(width, height) {
  const buffer = Buffer.alloc(30);
  buffer.write('RIFF', 0, 'ascii');
  buffer.writeUInt32LE(22, 4);
  buffer.write('WEBPVP8X', 8, 'ascii');
  buffer.writeUInt32LE(10, 16);
  buffer.writeUIntLE(width - 1, 24, 3);
  buffer.writeUIntLE(height - 1, 27, 3);
  return buffer;
}

// An account made as anyone makes one, with its own password
async function signUpAs(email, password) {
  const res = await request(app).post('/api/auth/sign-up/email').set('Origin', 'http://localhost:5173').send({ agreedToTerms: true, email, password, name: 'Someone else' });
  expect(res.status).toBe(200);
  const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
  trackUser(user.id);
  return user;
}

async function signIn(email) {
  const agent = request.agent(app);
  const res = await agent.post('/api/auth/sign-in/email').send({ email, password: SHOWCASE_PASSWORD });
  expect(res.status).toBe(200);
  return agent;
}

// The showcase's own challenges or Vs groups with these titles: other seeds use some of the same
// titles (the Economy traveller's "The travel crew" and "Most countries in 2026"), and their tests
// leave those rows in the database before this file runs
const showcaseMade = (specs) => ({ title: { in: specs.map((s) => s.title) }, createdBy: { email: { in: SHOWCASE_EMAILS } } });

describe('the showcase account', () => {
  let folder;
  let result;
  let hannah;

  beforeAll(async () => {
    // The showcase is pinned to the days it was made for (its challenges' stages, the trip she's
    // on): the clock stands at 21 Dec 2026, whenever the tests run
    vi.useFakeTimers({ toFake: ['Date'], now: new Date('2026-12-21T12:00:00.000Z') });
    // The photos of people and two of the four passport photos, as the user's folder has them
    folder = await fs.mkdtemp(path.join(os.tmpdir(), 'showcase-'));
    await fs.mkdir(path.join(folder, 'people', 'web'), { recursive: true });
    await fs.mkdir(path.join(folder, 'passport', 'web'), { recursive: true });
    for (const name of showcasePeoplePictures()) {
      await fs.writeFile(path.join(folder, 'people', 'web', `${name}-thumb.webp`), fakeWebp(400, 267));
      await fs.writeFile(path.join(folder, 'people', 'web', `${name}-display.webp`), fakeWebp(1600, 1067));
    }
    for (const name of ['hannah', 'ben']) await fs.writeFile(path.join(folder, 'passport', 'web', `${name}.webp`), fakeWebp(900, 1200));
    // The place pictures, a size no other picture has, so the test can tell them apart
    await fs.mkdir(path.join(folder, 'places', 'web'), { recursive: true });
    for (const slug of SHOWCASE_PLACE_PICTURES) {
      await fs.writeFile(path.join(folder, 'places', 'web', `${slug}-thumb.webp`), fakeWebp(400, 250));
      await fs.writeFile(path.join(folder, 'places', 'web', `${slug}-display.webp`), fakeWebp(1800, 1125));
    }
    // An account the first runs made, at their @example.com address: it goes as the seed runs
    await signUpAs(OLD_SHOWCASE_EMAILS[0], 'An-earlier-run-1');
    result = await seedShowcase({ photosFolder: folder, log: () => {} });
    hannah = await signIn(HANNAH.email);
  }, 600_000);

  afterAll(async () => {
    await removeShowcase();
    await fs.rm(folder, { recursive: true, force: true });
    vi.useRealTimers();
  });

  it('makes Hannah and her five friends, each signing in with the dev seed’s password', async () => {
    // Hannah's on all three maps and Ben on two: five passport photos from the two files
    expect(result).toMatchObject({ created: true, email: HANNAH.email, portraits: 5 });
    const users = await prisma.user.findMany({ where: { email: { in: SHOWCASE_EMAILS } }, select: { email: true, emailVerified: true } });
    expect(users).toHaveLength(FRIENDS.length + 1);
    expect(users.every((u) => u.emailVerified)).toBe(true);
    await signIn(FRIENDS[1].email);
    // The first runs' account is gone
    expect(await prisma.user.count({ where: { email: { in: OLD_SHOWCASE_EMAILS } } })).toBe(0);
  });

  it('does nothing the second time, unless asked to make it afresh', async () => {
    expect(await seedShowcase({ photosFolder: folder, log: () => {} })).toEqual({ created: false, email: HANNAH.email });
  });

  it('gives the demo map’s share link, on the dev server here', async () => {
    const { shareCode } = await prisma.travelMap.findUniqueOrThrow({ where: { id: result.mapIds.main }, select: { shareCode: true } });
    expect(result.demoLink).toBe(`http://localhost:5173/shared/${formatShareCode(shareCode)}`);
    const reply = await request(app).get(`/api/shared/${shareCode}`);
    expect(reply.status).toBe(200);
  });

  it('gives her three First Class maps and the three her friends share with her', async () => {
    const { maps } = data(await hannah.get('/api/maps'));
    const owned = maps.filter((m) => m.role === 'OWNER');
    expect(owned.map((m) => m.name)).toEqual(expect.arrayContaining([HANNAH.mapName, COUPLE_MAP.name, FAMILY_MAP.name]));
    expect(owned).toHaveLength(3);
    for (const { friend, role } of SHOWCASE_SHARING.sharedWithHannah) {
      expect(maps.find((m) => m.name === FRIENDS.find((f) => f.key === friend).mapName)).toMatchObject({ role });
    }
    for (const id of Object.values(result.mapIds)) {
      const { map } = data(await hannah.get(`/api/maps/${id}`));
      expect(map.uploadRules.plan).toBe('PREMIUM');
      expect(map.splitUk).toBe(true);
    }
  });

  it('fills her own map: about thirty countries, hundreds of photos, England lived in, the strings written out', async () => {
    const { map } = data(await hannah.get(`/api/maps/${result.mapIds.main}`));
    expect(map.stats.countries).toBeGreaterThanOrEqual(28);
    // Hundreds, though her main map keeps only the demo map’s photos (26 Dec 2026)
    expect(map.stats.photos).toBeGreaterThan(300);
    expect(map.visits.find((v) => v.countryCode === 'XE')).toMatchObject({ status: 'LIVED' });
    // Her places been to show by badge and the user's deep purple
    expect(map).toMatchObject({ visitedLook: 'BOTH', visitedColour: '#4c1d95', visitedFinish: null });
    expect(map.strings.filter((s) => s.kind === 'VISITED')).toHaveLength(HANNAH_HISTORY.strings.visited.length);
    expect(map.strings.filter((s) => s.kind === 'PLANNED')).toHaveLength(HANNAH_HISTORY.strings.planned.length);
    expect(map.travellers[0]).toMatchObject({ name: 'Hannah', lastName: 'Taylor', birthCountryCode: 'GB', homeCountryCode: 'GB' });

    const settings = await prisma.profile.findFirst({ where: { user: { email: HANNAH.email } }, select: { mapSettings: true } });
    expect(settings.mapSettings).toMatchObject({ distanceUnit: 'miles', welcomeShown: true, showTips: false });

    // Every photo's files in the bucket, the people's among them
    const people = await prisma.photo.findMany({
      where: { mapId: result.mapIds.main, tripId: { not: null } },
      select: { variants: { select: { media: { select: { key: true } } } } },
      take: 50,
    });
    expect(people.flatMap((p) => p.variants).every((v) => inBucket(v.media.key))).toBe(true);

    // France's and Japan's moments with a full row of photos (24 Dec 2026, the user's wish)
    const moments = await prisma.moment.findMany({
      where: { mapId: result.mapIds.main, title: { in: ['My first trip abroad', 'Hanami in Ueno Park', 'Temples in kimono'] } },
      select: { title: true, photos: { select: { photoId: true } } },
    });
    expect(moments.map((m) => [m.title, new Set(m.photos.map((p) => p.photoId)).size]).sort()).toEqual([
      ['Hanami in Ueno Park', 4],
      ['My first trip abroad', 4],
      ['Temples in kimono', 4],
    ]);

    const { passport } = data(await hannah.get(`/api/maps/${result.mapIds.main}/passport`));
    expect(passport.totals.landmarks).toBeGreaterThan(40);

    // Her postcards in every lettering and hand, one with its own words on the front
    const cards = await prisma.postcard.findMany({ where: { sender: { email: HANNAH.email } }, select: { frontFont: true, messageFont: true, frontLines: true } });
    expect(new Set(cards.map((c) => c.frontFont))).toEqual(new Set(POSTCARD_FRONT_FONTS));
    expect(new Set(cards.map((c) => c.messageFont))).toEqual(new Set(POSTCARD_MESSAGE_FONTS));
    expect(cards.filter((c) => c.frontLines.length)).toEqual([expect.objectContaining({ frontLines: ['Ciao from', 'Roma', 'Gelato count: 9'] })]);

    // The people who came along on her trips
    const withCompanions = await prisma.trip.findMany({ where: { mapId: result.mapIds.main, NOT: { companions: { isEmpty: true } } }, select: { companions: true } });
    expect(withCompanions.map((t) => t.companions)).toEqual(expect.arrayContaining([['Emma Hughes', 'Raúl, our guide'], ['Sophie Wright', 'Emily Carter']]));
  });

  it('shares her map with Ben as an editor, Priya and Chloe as viewers, and invites her mum', async () => {
    const members = await prisma.mapMember.findMany({ where: { mapId: result.mapIds.main }, select: { role: true, user: { select: { email: true } } } });
    expect(members.map((m) => [m.user.email, m.role]).sort()).toEqual([
      ['bentaylor@myplanetview.me', 'EDITOR'],
      ['chloemartin@myplanetview.me', 'VIEWER'],
      ['priyashah@myplanetview.me', 'VIEWER'],
    ]);
    expect(await prisma.shareInvite.count({ where: { mapId: result.mapIds.main, email: 'sueclarke@myplanetview.me', acceptedAt: null } })).toBe(1);
  });

  it('shares trips: Priya’s group trip on Hannah’s map too, Chloe’s trip with her, Ben on her planned one', async () => {
    const { trips } = data(await hannah.get(`/api/maps/${result.mapIds.main}/trips`));
    const group = trips.find((t) => t.title === 'Priya’s 35th in Marrakech');
    expect(group).toMatchObject({ linked: true, status: 'PLANNED' });
    const shared = await prisma.tripMember.findMany({ where: { user: { email: HANNAH.email } }, select: { role: true, trip: { select: { title: true } } } });
    expect(shared.map((m) => [m.trip.title, m.role]).sort()).toEqual([
      ['Petra and Wadi Rum', 'VIEWER'],
      ['Priya’s 35th in Marrakech', 'EDITOR'],
    ]);
    expect(await prisma.tripMember.count({ where: { user: { email: 'bentaylor@myplanetview.me' }, trip: { mapId: result.mapIds.main } } })).toBe(1);
    // Planned trips with both days, none, and a leaving day only
    const planned = trips.filter((t) => t.status === 'PLANNED' && !t.linked);
    expect(planned.length).toBeGreaterThanOrEqual(4);
    expect(planned.some((t) => t.startDate && !t.endDate)).toBe(true);
    expect(planned.some((t) => !t.startDate && !t.endDate)).toBe(true);
  });

  it('makes Ben a co-owner of the couple’s and family maps, with signatures and passport photos', async () => {
    for (const mapId of [result.mapIds.couple, result.mapIds.family]) {
      const ben = await prisma.mapMember.findFirst({ where: { mapId, user: { email: 'bentaylor@myplanetview.me' } }, select: { role: true, userId: true } });
      expect(ben.role).toBe('CO_OWNER');
      const travellers = await prisma.traveller.findMany({ where: { mapId }, orderBy: { position: 'asc' }, select: { name: true, userId: true, signature: true, birthDate: true, portraitPictureId: true } });
      expect(travellers.find((t) => t.name === 'Ben').userId).toBe(ben.userId);
      expect(travellers.every((t) => t.signature && t.birthDate)).toBe(true);
      // Hannah's and Ben's photos were in the folder, the children's weren't
      expect(travellers.filter((t) => t.portraitPictureId).map((t) => t.name).sort()).toEqual(['Ben', 'Hannah']);
    }
    const family = await prisma.traveller.findMany({ where: { mapId: result.mapIds.family }, select: { name: true } });
    expect(family.map((t) => t.name)).toEqual(expect.arrayContaining(['Joel', 'Claire']));

    const { passport } = data(await hannah.get(`/api/maps/${result.mapIds.couple}/passport`));
    expect(passport.travellers.map((t) => t.name)).toEqual(expect.arrayContaining(['Hannah', 'Ben']));
  });

  it('puts her in a challenge of every kind, at every stage, with her friends in each', async () => {
    const { challenges } = data(await hannah.get('/api/challenges'));
    expect(challenges.map((c) => c.title).sort()).toEqual(SHOWCASE_CHALLENGES.map((c) => c.title).sort());
    expect(new Set(challenges.map((c) => c.measure))).toEqual(new Set(CHALLENGE_MEASURES));
    expect(new Set(challenges.map((c) => c.status))).toEqual(new Set(['RUNNING', 'UPCOMING', 'FINAL_COUNT', 'ENDED']));
    expect(challenges.some((c) => c.allTime)).toBe(true);
    expect(challenges.some((c) => !c.youStartedIt)).toBe(true);
    // What changed since she last looked, on the list
    expect(challenges.filter((c) => c.news).map((c) => c.title).sort()).toEqual(SHOWCASE_CHALLENGES.filter((c) => c.news).map((c) => c.title).sort());

    const detail = {};
    for (const summary of challenges) {
      const spec = SHOWCASE_CHALLENGES.find((c) => c.title === summary.title);
      const { challenge } = data(await hannah.get(`/api/challenges/${summary.id}`));
      expect(challenge.members).toHaveLength(spec.people.length);
      expect(challenge.members.every((m) => m.counting)).toBe(true);
      detail[spec.title] = challenge;
    }
    const me = (title) => detail[title].members.find((m) => m.isYou);
    const first = (title) => [...detail[title].members].sort((a, b) => a.rank - b.rank)[0].name;

    // Settled: her gold (its celebration still to see) and her bronze
    expect(detail['Autumn landmarks'].result).toMatchObject({ rank: 1, medal: 'GOLD', seen: false });
    expect(detail['Spring flights'].result).toMatchObject({ medal: 'BRONZE', seen: true });
    expect(first('Spring flights')).toBe('Priya Shah');
    // Running: ahead in some, behind in others
    expect(me('Gelato count')).toMatchObject({ rank: 1, count: 9 });
    expect(detail['Gelato count'].proofs.length).toBeGreaterThanOrEqual(6);
    expect(first('Wildlife spotters')).toBe('Chloe Martin');
    expect(first('Capital collectors')).toBe('Tom Walsh');
    expect(first('New countries this year')).toBe('Chloe Martin');
    expect(me('2026 travel bingo')).toMatchObject({ rank: 1, count: 5 });
    expect(detail['2026 travel bingo'].items.filter((i) => i.oneShotKey).every((i) => i.doneByYou)).toBe(true);
    expect(detail['2026 travel bingo'].news).toMatchObject({ newProofs: 1 });
    expect(detail['Miles before Christmas']).toMatchObject({ status: 'FINAL_COUNT', news: { rankBefore: 2 } });
    expect(detail['Most days away in 2027'].members.every((m) => m.count === 0)).toBe(true);
  });

  it('puts the crew in a Vs group, and Chloe head to head with Hannah', async () => {
    const groups = await prisma.vsGroup.findMany({ where: showcaseMade(SHOWCASE_VS_GROUPS), select: { id: true, title: true } });
    expect(groups).toHaveLength(SHOWCASE_VS_GROUPS.length);
    for (const spec of SHOWCASE_VS_GROUPS) {
      const { group } = data(await hannah.get(`/api/vs/${groups.find((g) => g.title === spec.title).id}`));
      expect(group.members).toHaveLength(spec.people.length);
    }
  });

  it('fills her account: gifts bought, friends invited, print shop orders, a map in the bin, a copy request waiting', async () => {
    const { gifts } = data(await hannah.get('/api/gifts'));
    expect(gifts).toHaveLength(HANNAH_GIFTS.length);
    const { referral } = data(await hannah.get('/api/users/referral'));
    expect(referral).toMatchObject({ friendsJoined: 2, friendsPaid: 1 });
    expect(referral.code).toMatch(/^HANNAH/);
    const { orders } = data(await hannah.get('/api/shop/orders'));
    expect(orders.map((o) => o.status).sort()).toEqual(['SENT', 'SHIPPED', 'SHIPPED']);
    expect(orders.find((o) => o.status === 'SENT').giftNote).toBeTruthy();
    const { maps } = data(await hannah.get('/api/maps/deleted'));
    expect(maps.map((m) => m.name)).toEqual(['Hen do ideas']);
    expect(await prisma.travelCopyRequest.count({ where: { fromMapId: result.mapIds.family, status: 'PENDING' } })).toBe(1);
    // Chloe's year of First Class, Hannah's gift
    expect(await prisma.planGrant.count({ where: { user: { email: 'chloemartin@myplanetview.me' }, plan: 'PREMIUM' } })).toBe(1);
  });

  it('gives her friends years of travel: trips, photos, flights and a bucket list each', async () => {
    for (const friend of FRIENDS.filter((f) => f.key !== 'ben')) {
      const map = await prisma.travelMap.findFirst({ where: { owner: { email: friend.email } }, select: { id: true } });
      expect(await prisma.trip.count({ where: { mapId: map.id } })).toBeGreaterThanOrEqual(5);
      expect(await prisma.photo.count({ where: { mapId: map.id } })).toBeGreaterThan(30);
      expect(await prisma.flight.count({ where: { mapId: map.id } })).toBeGreaterThanOrEqual(8);
      expect(await prisma.bucketItem.count({ where: { mapId: map.id } })).toBeGreaterThanOrEqual(5);
    }
  });

  it('has five friends’ scores on her guess game', async () => {
    const game = await prisma.guessGame.findFirst({ where: { mapId: result.mapIds.main }, select: { code: true } });
    const reply = data(await request(app).get(`/api/guess/${game.code}`));
    expect(reply.leaderboard.map((row) => row.name)).toEqual(expect.arrayContaining(HANNAH_HISTORY.guessGame.plays.map((p) => p.name)));
  });

  it('awards her badges quietly, days ago, so the first visit has no pop-up', async () => {
    const awards = await prisma.badgeAward.findMany({ where: { mapId: result.mapIds.main }, select: { earnedAt: true } });
    expect(awards.length).toBeGreaterThan(10);
    expect(awards.every((a) => a.earnedAt < new Date(Date.now() - 24 * 60 * 60 * 1000))).toBe(true);
    const { newlyEarned } = data(await hannah.get(`/api/maps/${result.mapIds.main}/badges`));
    expect(newlyEarned).toEqual([]);
  });

  // 26 Dec 2026, the user's wish: "the lighter live version of Hannah"
  it('gives her main map, the demo map, only the photos it keeps, the place pictures among them, and ticks the landmarks it leaves out', async () => {
    const planned = plannedHistoryPhotos({ trips: HANNAH_HISTORY.trips, loose: HANNAH_HISTORY.loosePhotos, seed: 2026 });
    const { photos, ticks } = keptHistoryPhotos(planned, onDemoMap);
    const own = await prisma.photo.findMany({ where: { mapId: result.mapIds.main, copiedFromId: null }, select: { width: true } });
    expect(own).toHaveLength(photos.length);
    const places = new Set(SHOWCASE_PLACE_PICTURES);
    expect(own.filter((p) => p.width === 1800)).toHaveLength(photos.filter((p) => places.has(p.slug)).length);
    const visits = await prisma.landmarkVisit.findMany({ where: { mapId: result.mapIds.main }, select: { landmark: { select: { slug: true } } } });
    const ticked = new Set(visits.map((v) => v.landmark.slug));
    expect(ticks.filter((t) => !ticked.has(t.landmark))).toEqual([]);
  });

  it('is removed again with every map and file of it', async () => {
    const keys = (
      await prisma.mediaItem.findMany({ where: { owner: { email: { in: SHOWCASE_EMAILS } } }, select: { key: true }, take: 20 })
    ).map((m) => m.key);
    expect(keys.length).toBeGreaterThan(0);
    // Its challenges by id: once their makers are gone, a challenge left behind has no maker to find it by
    const challengeIds = (await prisma.friendChallenge.findMany({ where: showcaseMade(SHOWCASE_CHALLENGES), select: { id: true } })).map((c) => c.id);
    expect(challengeIds).toHaveLength(SHOWCASE_CHALLENGES.length);
    expect(await removeShowcase()).toBe(FRIENDS.length + 1);
    expect(await prisma.user.count({ where: { email: { in: SHOWCASE_EMAILS } } })).toBe(0);
    expect(await prisma.travelMap.count({ where: { id: { in: Object.values(result.mapIds) } } })).toBe(0);
    expect(await prisma.friendChallenge.count({ where: { id: { in: challengeIds } } })).toBe(0);
    expect(keys.filter(inBucket)).toEqual([]);
  });

  it('isn’t stopped by place pictures still to come, only by photos of people', async () => {
    const bare = await fs.mkdtemp(path.join(os.tmpdir(), 'showcase-bare-'));
    const problems = await showcaseProblems({ photosFolder: bare, hasBucket: true });
    expect(problems).toHaveLength(1);
    expect(problems[0]).toMatch(/photos of people/);
    await fs.rm(bare, { recursive: true, force: true });
  });

  it('never removes an account at one of its old Gmail addresses that someone else made, and won’t run while one is there', async () => {
    const gmail = OLD_SHOWCASE_EMAILS.find((email) => email.endsWith('@gmail.com'));
    const someone = await signUpAs(gmail, 'Someone-elses-password-1');
    expect(await removeShowcase()).toBe(0);
    expect(await prisma.user.count({ where: { id: someone.id } })).toBe(1);
    const problems = await showcaseProblems({ photosFolder: folder, hasBucket: false });
    expect(problems.some((p) => p.includes(gmail))).toBe(true);
    await expect(seedShowcase({ photosFolder: folder, log: () => {} })).rejects.toThrow(gmail);
    await prisma.user.delete({ where: { id: someone.id } });
  });

  it('takes an account at one of its own domain addresses as its own, whatever its password (no one else has that domain)', async () => {
    await signUpAs(FRIENDS[0].email, 'Someone-elses-password-1');
    expect(await showcaseProblems({ photosFolder: folder, hasBucket: false })).toEqual([]);
    expect(await removeShowcase()).toBe(1);
    expect(await prisma.user.count({ where: { email: FRIENDS[0].email } })).toBe(0);
  });

  // 1 Jan 2027: a run stopped on a showdown group's code, its maker's account gone some other way
  it('clears a challenge or showdown group left at one of its codes with no maker, and nothing else', async () => {
    const [group] = SHOWCASE_VS_GROUPS;
    const [challenge] = SHOWCASE_CHALLENGES;
    await prisma.vsGroup.create({ data: { title: group.title, joinCode: normaliseShareCode(group.code) } });
    await prisma.friendChallenge.create({ data: { title: challenge.title, measure: CHALLENGE_MEASURES[0], joinCode: normaliseShareCode(challenge.code) } });
    const someone = await signUpAs('not-the-showcase@gmail.com', 'Someone-elses-password-1');
    const kept = await prisma.vsGroup.create({ data: { title: 'Not the showcase', joinCode: 'ABCDEFGHJKMN', createdById: someone.id } });
    await prisma.vsGroup.create({ data: { title: 'No maker, not the showcase', joinCode: 'ABCDEFGHJKMP' } });

    expect(await removeShowcase()).toBe(0);
    expect(await prisma.vsGroup.count({ where: { joinCode: normaliseShareCode(group.code) } })).toBe(0);
    expect(await prisma.friendChallenge.count({ where: { joinCode: normaliseShareCode(challenge.code) } })).toBe(0);
    expect(await prisma.vsGroup.count({ where: { joinCode: { in: [kept.joinCode, 'ABCDEFGHJKMP'] } } })).toBe(2);

    await prisma.vsGroup.deleteMany({ where: { joinCode: { in: [kept.joinCode, 'ABCDEFGHJKMP'] } } });
    await prisma.user.delete({ where: { id: someone.id } });
  });
});

// 26 Dec 2026: Hannah's main map is the live site's demo map, made with `-- --live`
describe('the showcase on the live site', () => {
  let folder;
  let result;

  beforeAll(async () => {
    vi.useFakeTimers({ toFake: ['Date'], now: new Date('2026-12-21T12:00:00.000Z') });
    vi.stubEnv('IS_PRODUCTION_DATABASE', 'true');
    // The photos of people, and of the place pictures only Santorini's so far
    folder = await fs.mkdtemp(path.join(os.tmpdir(), 'showcase-live-'));
    await fs.mkdir(path.join(folder, 'people', 'web'), { recursive: true });
    await fs.mkdir(path.join(folder, 'places', 'web'), { recursive: true });
    for (const name of showcasePeoplePictures()) {
      await fs.writeFile(path.join(folder, 'people', 'web', `${name}-thumb.webp`), fakeWebp(400, 267));
      await fs.writeFile(path.join(folder, 'people', 'web', `${name}-display.webp`), fakeWebp(1600, 1067));
    }
    await fs.writeFile(path.join(folder, 'places', 'web', 'santorini-thumb.webp'), fakeWebp(400, 250));
    await fs.writeFile(path.join(folder, 'places', 'web', 'santorini-display.webp'), fakeWebp(1800, 1125));
    result = await seedShowcase({ photosFolder: folder, live: true, log: () => {} });
  }, 600_000);

  afterAll(async () => {
    await removeShowcase();
    await fs.rm(folder, { recursive: true, force: true });
    vi.unstubAllEnvs();
    vi.useRealTimers();
  });

  it('won’t run on the production database unless made for the live site (its own accounts no bar)', async () => {
    const problemsWith = (options) => showcaseProblems({ photosFolder: folder, hasBucket: true, ...options });
    expect((await problemsWith({})).some((p) => p.includes('IS_PRODUCTION_DATABASE'))).toBe(true);
    expect(await problemsWith({ live: true })).toEqual([]);
  });

  it('makes her with a new random password, her plan and Leo’s granted for life, and none of the made-up money', async () => {
    expect(result.demoLink).toMatch(new RegExp(`^${BusinessSiteUrl}/shared/[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$`));
    const signIn = (pass) => request(app).post('/api/auth/sign-in/email').send({ email: HANNAH.email, password: pass });
    expect(result.password).not.toBe(SHOWCASE_PASSWORD);
    expect((await signIn(result.password)).status).toBe(200);
    expect((await signIn(SHOWCASE_PASSWORD)).status).not.toBe(200);
    expect(await prisma.subscription.count({ where: { user: { email: { in: SHOWCASE_EMAILS } } } })).toBe(0);
    expect(await prisma.subscriptionRun.count({ where: { stripeSubscriptionId: { startsWith: 'sub_showcase_' } } })).toBe(0);
    const grants = await prisma.planGrant.findMany({ where: { user: { email: { in: SHOWCASE_EMAILS } } }, select: { plan: true, endsAt: true, user: { select: { email: true } } } });
    const leo = FRIENDS.find((p) => p.key === 'leo');
    expect(grants.map((g) => [g.user.email, g.plan]).sort()).toEqual([[HANNAH.email, 'PREMIUM'], [leo.email, leo.subscription.plan]].sort());
    expect(grants.every((g) => g.endsAt.getTime() === FOR_LIFE_ENDS_AT.getTime())).toBe(true);
    const hannahId = (await prisma.user.findUniqueOrThrow({ where: { email: HANNAH.email }, select: { id: true } })).id;
    expect(await prisma.giftCode.count({ where: { buyerId: hannahId } })).toBe(0);
    expect(await prisma.shopOrder.count({ where: { userId: hannahId } })).toBe(0);
    expect(await prisma.referralReward.count({ where: { referrerId: hannahId } })).toBe(0);
  });

  it('gives her invite code and every join code new random ones, not the repo’s', async () => {
    const { code } = await prisma.promoCode.findFirstOrThrow({ where: { owner: { email: HANNAH.email } }, select: { code: true } });
    expect(code).not.toBe(referralCodeFor(HANNAH.name, Buffer.from([7, 19, 3, 26])));
    const written = new Set([...SHOWCASE_CHALLENGES, ...SHOWCASE_VS_GROUPS].map((spec) => normaliseShareCode(spec.code)));
    const challenges = await prisma.friendChallenge.findMany({ where: showcaseMade(SHOWCASE_CHALLENGES), select: { joinCode: true } });
    const groups = await prisma.vsGroup.findMany({ where: showcaseMade(SHOWCASE_VS_GROUPS), select: { joinCode: true } });
    expect(challenges).toHaveLength(SHOWCASE_CHALLENGES.length);
    expect(groups).toHaveLength(SHOWCASE_VS_GROUPS.length);
    expect([...challenges, ...groups].filter((row) => written.has(row.joinCode))).toEqual([]);
  });

  it('keeps the place pictures there are, ticks the landmarks of those to come, and fills the guess game’s rounds', async () => {
    const planned = plannedHistoryPhotos({ trips: HANNAH_HISTORY.trips, loose: HANNAH_HISTORY.loosePhotos, seed: 2026 });
    const { photos, ticks } = keptHistoryPhotos(planned, demoMapKeeps(['santorini']));
    const own = await prisma.photo.findMany({ where: { mapId: result.mapIds.main, copiedFromId: null }, select: { width: true } });
    expect(own).toHaveLength(photos.length);
    expect(own.filter((p) => p.width === 1800)).toHaveLength(photos.filter((p) => p.slug === 'santorini').length);
    const visits = await prisma.landmarkVisit.findMany({ where: { mapId: result.mapIds.main }, select: { landmark: { select: { slug: true } } } });
    const ticked = new Set(visits.map((v) => v.landmark.slug));
    expect(ticks.filter((t) => !ticked.has(t.landmark))).toEqual([]);
    // A landmark whose only photos wait on its place picture is ticked
    const toCome = SHOWCASE_PLACE_PICTURES.filter((slug) => planned.some((p) => p.landmark === slug) && !photos.some((p) => p.landmark === slug));
    expect(toCome.length).toBeGreaterThan(10);
    expect(toCome.filter((slug) => !ticked.has(slug))).toEqual([]);
    // Santorini and the fill-ins: as many rounds as the game was written with
    const game = await prisma.guessGame.findFirstOrThrow({ where: { mapId: result.mapIds.main }, select: { id: true, photoIds: true } });
    expect(game.photoIds).toHaveLength(HANNAH_HISTORY.guessGame.landmarks.length);
    const plays = await prisma.guessPlay.findMany({ where: { gameId: game.id }, select: { points: true, score: true } });
    expect(plays).toHaveLength(HANNAH_HISTORY.guessGame.plays.length);
    expect(plays.every((p) => p.points.length === game.photoIds.length && p.score === p.points.reduce((sum, n) => sum + n, 0))).toBe(true);
  });

  it('keeps the demo map’s share link when made afresh', async () => {
    const again = await seedShowcase({ photosFolder: folder, live: true, again: true, log: () => {} });
    expect(again).toMatchObject({ created: true, replaced: true, demoLink: result.demoLink });
    const code = result.demoLink.split('/shared/')[1];
    expect((await request(app).get(`/api/shared/${code}`)).status).toBe(200);
  }, 600_000);
});
