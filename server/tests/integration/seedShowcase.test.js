// `npm run seed:showcase` (prisma/seed/showcase.js): Hannah, a First Class member with three
// well-used maps, and her five friends, read back through the API as the site reads them:
// her maps, who has access, the passports with their signatures and photos, the challenges,
// the Vs group and the guess game's scores; then removed again, files and all.
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { data, inBucket, prisma } from './helpers.js';
import { removeShowcase, seedShowcase, SHOWCASE_EMAILS, showcasePeoplePictures } from '../../prisma/seed/showcase.js';
import { COUPLE_MAP, FAMILY_MAP, FRIENDS, HANNAH, HANNAH_HISTORY, SHOWCASE_CHALLENGES, SHOWCASE_PASSWORD } from '../../prisma/seed/data/showcase.js';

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

async function signIn(email) {
  const agent = request.agent(app);
  const res = await agent.post('/api/auth/sign-in/email').send({ email, password: SHOWCASE_PASSWORD });
  expect(res.status).toBe(200);
  return agent;
}

describe('the showcase account', () => {
  let folder;
  let result;
  let hannah;

  beforeAll(async () => {
    // The photos of people and two of the four passport photos, as the user's folder has them
    folder = await fs.mkdtemp(path.join(os.tmpdir(), 'showcase-'));
    await fs.mkdir(path.join(folder, 'people', 'web'), { recursive: true });
    await fs.mkdir(path.join(folder, 'passport', 'web'), { recursive: true });
    for (const name of showcasePeoplePictures()) {
      await fs.writeFile(path.join(folder, 'people', 'web', `${name}-thumb.webp`), fakeWebp(400, 267));
      await fs.writeFile(path.join(folder, 'people', 'web', `${name}-display.webp`), fakeWebp(1600, 1067));
    }
    for (const name of ['hannah', 'ben']) await fs.writeFile(path.join(folder, 'passport', 'web', `${name}.webp`), fakeWebp(900, 1200));
    result = await seedShowcase({ photosFolder: folder, log: () => {} });
    hannah = await signIn(HANNAH.email);
  }, 600_000);

  afterAll(async () => {
    await removeShowcase();
    await fs.rm(folder, { recursive: true, force: true });
  });

  it('makes Hannah and her five friends, each signing in with the dev seed’s password', async () => {
    // Hannah's on all three maps and Ben on two: five passport photos from the two files
    expect(result).toMatchObject({ created: true, email: HANNAH.email, portraits: 5 });
    const users = await prisma.user.findMany({ where: { email: { in: SHOWCASE_EMAILS } }, select: { email: true, emailVerified: true } });
    expect(users).toHaveLength(FRIENDS.length + 1);
    expect(users.every((u) => u.emailVerified)).toBe(true);
    await signIn(FRIENDS[1].email);
  });

  it('does nothing the second time, unless asked to make it afresh', async () => {
    expect(await seedShowcase({ photosFolder: folder, log: () => {} })).toEqual({ created: false, email: HANNAH.email });
  });

  it('gives her three First Class maps and the one Priya shares with her', async () => {
    const { maps } = data(await hannah.get('/api/maps'));
    const owned = maps.filter((m) => m.role === 'OWNER');
    expect(owned.map((m) => m.name)).toEqual(expect.arrayContaining([HANNAH.mapName, COUPLE_MAP.name, FAMILY_MAP.name]));
    expect(owned).toHaveLength(3);
    expect(maps.find((m) => m.name === FRIENDS.find((f) => f.key === 'priya').mapName)).toMatchObject({ role: 'VIEWER' });
    for (const id of Object.values(result.mapIds)) {
      const { map } = data(await hannah.get(`/api/maps/${id}`));
      expect(map.uploadRules.plan).toBe('PREMIUM');
      expect(map.splitUk).toBe(true);
    }
  });

  it('fills her own map: about thirty countries, hundreds of photos, England lived in, the strings written out', async () => {
    const { map } = data(await hannah.get(`/api/maps/${result.mapIds.main}`));
    expect(map.stats.countries).toBeGreaterThanOrEqual(28);
    expect(map.stats.photos).toBeGreaterThan(700);
    expect(map.visits.find((v) => v.countryCode === 'XE')).toMatchObject({ status: 'LIVED' });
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

    const { passport } = data(await hannah.get(`/api/maps/${result.mapIds.main}/passport`));
    expect(passport.totals.landmarks).toBeGreaterThan(40);
  });

  it('shares her map with Ben as an editor and Priya as a viewer, and invites her mum', async () => {
    const members = await prisma.mapMember.findMany({ where: { mapId: result.mapIds.main }, select: { role: true, user: { select: { email: true } } } });
    expect(members.map((m) => [m.user.email, m.role]).sort()).toEqual([
      ['ben@example.com', 'EDITOR'],
      ['priya@example.com', 'VIEWER'],
    ]);
    expect(await prisma.shareInvite.count({ where: { mapId: result.mapIds.main, email: 'mum@example.com', acceptedAt: null } })).toBe(1);
  });

  it('makes Ben a co-owner of the couple’s and family maps, with signatures and passport photos', async () => {
    for (const mapId of [result.mapIds.couple, result.mapIds.family]) {
      const ben = await prisma.mapMember.findFirst({ where: { mapId, user: { email: 'ben@example.com' } }, select: { role: true, userId: true } });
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

  it('puts everyone in the challenges and the Vs group, Hannah ahead', async () => {
    const { challenges } = data(await hannah.get('/api/challenges'));
    expect(challenges.map((c) => c.title).sort()).toEqual(SHOWCASE_CHALLENGES.map((c) => c.title).sort());
    for (const summary of challenges) {
      const { challenge } = data(await hannah.get(`/api/challenges/${summary.id}`));
      expect(challenge.members).toHaveLength(FRIENDS.length + 1);
      expect(challenge.members.every((m) => m.counting)).toBe(true);
      expect(challenge.members.find((m) => m.isYou).rank).toBe(1);
    }
    const autumn = challenges.find((c) => c.title === 'Autumn landmarks');
    const { challenge } = data(await hannah.get(`/api/challenges/${autumn.id}`));
    expect(challenge.members.find((m) => m.isYou).reachedTarget).toBe(true);

    const groups = await prisma.vsGroup.findMany({ where: { createdBy: { email: HANNAH.email } }, select: { id: true } });
    expect(groups).toHaveLength(1);
    const { group } = data(await hannah.get(`/api/vs/${groups[0].id}`));
    expect(group.members).toHaveLength(FRIENDS.length + 1);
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

  it('is removed again with every map and file of it', async () => {
    const keys = (
      await prisma.mediaItem.findMany({ where: { owner: { email: { in: SHOWCASE_EMAILS } } }, select: { key: true }, take: 20 })
    ).map((m) => m.key);
    expect(keys.length).toBeGreaterThan(0);
    expect(await removeShowcase()).toBe(FRIENDS.length + 1);
    expect(await prisma.user.count({ where: { email: { in: SHOWCASE_EMAILS } } })).toBe(0);
    expect(await prisma.travelMap.count({ where: { id: { in: Object.values(result.mapIds) } } })).toBe(0);
    expect(await prisma.friendChallenge.count({ where: { title: { in: SHOWCASE_CHALLENGES.map((c) => c.title) } } })).toBe(0);
    expect(keys.filter(inBucket)).toEqual([]);
  });
});
