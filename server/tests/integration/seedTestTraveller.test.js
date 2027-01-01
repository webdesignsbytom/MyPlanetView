// `npm run seed:traveller` (prisma/seed/liveTestTraveller.js): the test account Maya added to
// the live site on her own, only while her address has no account, never touching anyone
// else's, never emailing anyone. Her map's history is the heavy traveller's
// (seedHeavyTraveller, tested in seedHeavyTraveller.test.js); here a stand-in fills it.
import { afterAll, describe, expect, it } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { ORIGINAL_SIZES, PASSWORD, cleanUp, data, inBucket, prisma, sentEmails, signUp, testEmail, trackUser, uploadPhoto } from './helpers.js';
import { addTestTraveller, removeTestTraveller, TEST_TRAVELLER_ACCOUNT, testTravellerProblems } from '../../prisma/seed/liveTestTraveller.js';
import { specialAccountProblem } from '../../prisma/seed/specialAccountRules.js';

afterAll(cleanUp);

const mayaAt = (email) => ({ ...TEST_TRAVELLER_ACCOUNT, email });

// Stands in for the heavy traveller's history, noting what it was asked to fill
function standIn() {
  const calls = [];
  const seed = async ({ email }) => {
    const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
    trackUser(user.id);
    calls.push({ email, maps: await prisma.travelMap.findMany({ where: { ownerId: user.id }, include: { travellers: true } }) });
    return { trips: 36 };
  };
  return { seed, calls };
}

async function signIn(email, password) {
  const agent = request.agent(app);
  const res = await agent.post('/api/auth/sign-in/email').send({ email, password });
  return { agent, status: res.status };
}

describe('adding Maya to the live site', () => {
  it('is written as the live accounts are: First Class for life, one solo map with Maya on it', () => {
    expect(specialAccountProblem(TEST_TRAVELLER_ACCOUNT)).toBeNull();
    expect(TEST_TRAVELLER_ACCOUNT).toMatchObject({
      email: 'traveller@gmail.com',
      name: 'Maya Lindqvist',
      membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0 },
      maps: [{ name: "Maya's world", groupType: 'SOLO', travellers: [{ name: 'Maya', lastName: 'Lindqvist', birthDate: '1988-03-12' }] }],
    });
  });

  it('adds her with a new password, a membership for life, her map, and her emails off, without emailing anyone', async () => {
    const email = testEmail('LiveMaya');
    const { seed, calls } = standIn();
    const announced = [];
    const result = await addTestTraveller({ account: mayaAt(email), seed, hasBucket: true, onCreated: (login) => announced.push(login) });
    const user = await prisma.user.findUniqueOrThrow({ where: { email } });
    trackUser(user.id);

    expect(result).toEqual({ created: true, email, password: expect.any(String), counts: { trips: 36 } });
    expect(result.password).not.toBe('12345678');
    expect(announced).toEqual([{ email, password: result.password }]);
    expect(user).toMatchObject({ name: 'Maya Lindqvist', role: 'USER', emailVerified: true });

    // Her map, set up as the heavy traveller's history expects it: the default, her on it
    expect(calls).toHaveLength(1);
    expect(calls[0].email).toBe(email);
    expect(calls[0].maps.map((m) => [m.name, m.groupType, m.isDefault, m.travellers.map((t) => [t.name, t.lastName, t.userId])])).toEqual([
      ["Maya's world", 'SOLO', true, [['Maya', 'Lindqvist', user.id]]],
    ]);

    // A membership, never a subscription that would count as paying
    expect(await prisma.subscription.findUnique({ where: { userId: user.id } })).toBeNull();
    const { agent, status } = await signIn(email, result.password);
    expect(status).toBe(200);
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY', grant: { plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' } });

    // No "On this day" or "Welcome home" emails to an address that isn't ours, and none sent now
    expect(await prisma.profile.findUnique({ where: { userId: user.id } })).toMatchObject({ onThisDayEmails: false, tripShareEmails: false });
    expect(data(await agent.get('/api/users/email-preferences'))).toMatchObject({ onThisDay: false, tripShare: false });
    expect(sentEmails().filter((e) => e.to === email)).toEqual([]);
  });

  it('leaves her as she is when her address has an account already, and touches nobody else', async () => {
    const { user, email } = await signUp('MayaThereAlready');
    const other = await signUp('SomeoneElseLive');
    const before = await prisma.travelMap.findMany({ where: { ownerId: { in: [user.id, other.user.id] } }, include: { travellers: true }, orderBy: { id: 'asc' } });
    const users = await prisma.user.count();
    const { seed, calls } = standIn();

    const result = await addTestTraveller({ account: mayaAt(email), seed, hasBucket: true });

    expect(result).toEqual({ created: false, email });
    expect(calls).toEqual([]);
    expect(await prisma.user.count()).toBe(users);
    expect(await prisma.travelMap.findMany({ where: { ownerId: { in: [user.id, other.user.id] } }, include: { travellers: true }, orderBy: { id: 'asc' } })).toEqual(before);
    expect(await prisma.planGrant.findMany({ where: { userId: { in: [user.id, other.user.id] } } })).toEqual([]);
    expect((await signIn(email, PASSWORD)).status).toBe(200);
  });

  it('makes no account when her photos would have nowhere to go', async () => {
    const email = testEmail('MayaNoBucket');
    const { seed, calls } = standIn();
    expect(await testTravellerProblems({ hasBucket: true })).toEqual([]);
    expect(await testTravellerProblems({ hasBucket: false })).toEqual([expect.stringContaining('STORAGE_PRIVATE_BUCKET')]);

    await expect(addTestTraveller({ account: mayaAt(email), seed, hasBucket: false })).rejects.toThrow(/Maya not added: .*STORAGE_PRIVATE_BUCKET/);
    expect(await prisma.user.findUnique({ where: { email } })).toBeNull();
    expect(calls).toEqual([]);
  });

  it('makes no account when her trips name landmarks the database hasn’t got', async () => {
    const email = testEmail('MayaNoLandmarks');
    const { seed, calls } = standIn();
    // A landmark her history names, renamed for the length of the test
    const { slug } = await prisma.landmark.findFirstOrThrow({ where: { slug: 'eiffel-tower' }, select: { slug: true } });
    await prisma.landmark.update({ where: { slug }, data: { slug: `${slug}-away-for-a-test` } });
    try {
      const problems = await testTravellerProblems({ hasBucket: true });
      expect(problems).toEqual([expect.stringMatching(/^1 of the landmarks her trips name aren't in the database \(eiffel-tower\): run npm run seed:live/)]);
      await expect(addTestTraveller({ account: mayaAt(email), seed, hasBucket: true })).rejects.toThrow(/Maya not added: 1 of the landmarks/);
    } finally {
      await prisma.landmark.update({ where: { slug: `${slug}-away-for-a-test` }, data: { slug } });
    }
    expect(await prisma.user.findUnique({ where: { email } })).toBeNull();
    expect(calls).toEqual([]);
  });

  it('refuses an account written wrong before looking anything up', async () => {
    await expect(addTestTraveller({ account: { ...TEST_TRAVELLER_ACCOUNT, maps: [] }, seed: standIn().seed, hasBucket: true })).rejects.toThrow(/Maya not added: .* needs at least one map/);
  });
});

describe('making her again (npm run seed:traveller -- --again)', () => {
  // A first run that stops part way, as on the live database on 15 Dec 2026: the account and her
  // membership made, then a failure. Its password is the one onCreated was given.
  async function stoppedPartWay(email, { withMap = true } = {}) {
    let login = null;
    await expect(
      addTestTraveller({
        account: mayaAt(email),
        seed: async () => {
          throw new Error('timeout exceeded when trying to connect');
        },
        hasBucket: true,
        onCreated: (made) => (login = made),
      })
    ).rejects.toThrow('timeout exceeded');
    const user = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
    trackUser(user.id);
    if (!withMap) await prisma.travelMap.deleteMany({ where: { ownerId: user.id } });
    return { user, login };
  }

  it('removes an earlier run’s Maya, map and all, and makes her afresh, touching nobody else', async () => {
    const email = testEmail('MayaAgain');
    const other = await signUp('SomeoneElseAgain');
    const otherMaps = await prisma.travelMap.findMany({ where: { ownerId: other.user.id }, include: { travellers: true } });
    const { user: earlier, login } = await stoppedPartWay(email);
    const earlierMaps = await prisma.travelMap.findMany({ where: { ownerId: earlier.id }, select: { id: true } });
    expect(earlierMaps).toHaveLength(1);

    // Without --again she's left as she is
    expect(await addTestTraveller({ account: mayaAt(email), seed: standIn().seed, hasBucket: true })).toEqual({ created: false, email });

    const { seed, calls } = standIn();
    const result = await addTestTraveller({ account: mayaAt(email), seed, hasBucket: true, again: true });
    const now = await prisma.user.findUniqueOrThrow({ where: { email } });
    trackUser(now.id);

    expect(result).toEqual({ created: true, replaced: true, email, password: expect.any(String), counts: { trips: 36 } });
    expect(result.password).not.toBe(login.password);
    expect(now.id).not.toBe(earlier.id);
    expect(await prisma.user.findUnique({ where: { id: earlier.id } })).toBeNull();
    expect(await prisma.travelMap.count({ where: { id: { in: earlierMaps.map((m) => m.id) } } })).toBe(0);
    expect(calls).toHaveLength(1);
    expect(calls[0].maps.map((m) => [m.name, m.isDefault])).toEqual([["Maya's world", true]]);
    expect(await prisma.planGrant.count({ where: { userId: now.id } })).toBe(1);
    expect((await signIn(email, result.password)).status).toBe(200);
    expect((await signIn(email, login.password)).status).toBe(401);
    expect(await prisma.travelMap.findMany({ where: { ownerId: other.user.id }, include: { travellers: true } })).toEqual(otherMaps);
  });

  it('remakes her when the earlier run left her account with no map, as on the live site', async () => {
    const email = testEmail('MayaAgainNoMap');
    const { user: earlier } = await stoppedPartWay(email, { withMap: false });
    expect(await prisma.travelMap.count({ where: { ownerId: earlier.id } })).toBe(0);

    const result = await addTestTraveller({ account: mayaAt(email), seed: standIn().seed, hasBucket: true, again: true });
    const now = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
    trackUser(now.id);

    expect(result).toMatchObject({ created: true, replaced: true });
    expect(await prisma.user.findUnique({ where: { id: earlier.id } })).toBeNull();
    expect(await prisma.travelMap.count({ where: { ownerId: now.id, isDefault: true } })).toBe(1);
  });

  it('never removes an account this script didn’t make, even when asked to', async () => {
    const { user, email } = await signUp('NotMayaAgain');
    // Even one with a membership of its own, given for another reason
    await prisma.planGrant.create({
      data: { userId: user.id, plan: 'PREMIUM', startsAt: new Date(), endsAt: new Date('9999-12-31'), reason: 'A friend' },
    });
    const { seed, calls } = standIn();

    await expect(addTestTraveller({ account: mayaAt(email), seed, hasBucket: true, again: true })).rejects.toThrow(
      /Maya not added: .* has an account this script didn't make, so it's left as it is/
    );
    expect(calls).toEqual([]);
    expect(await prisma.user.findUnique({ where: { id: user.id } })).not.toBeNull();
    expect(await prisma.travelMap.count({ where: { ownerId: user.id } })).toBe(1);
    expect((await signIn(email, PASSWORD)).status).toBe(200);
  });

  it('removes nothing when she couldn’t be made again', async () => {
    const email = testEmail('MayaAgainNoBucket');
    const { user: earlier } = await stoppedPartWay(email);

    await expect(addTestTraveller({ account: mayaAt(email), seed: standIn().seed, hasBucket: false, again: true })).rejects.toThrow(
      /STORAGE_PRIVATE_BUCKET/
    );
    expect(await prisma.user.findUnique({ where: { id: earlier.id } })).not.toBeNull();
    expect(await prisma.travelMap.count({ where: { ownerId: earlier.id } })).toBe(1);
  });
});

describe('taking her off (npm run seed:traveller -- --remove)', () => {
  it('removes the Maya this script made, her map and every photo’s files with her, touching nobody else', async () => {
    const email = testEmail('MayaRemove');
    const other = await signUp('SomeoneElseRemove');
    const otherMaps = await prisma.travelMap.findMany({ where: { ownerId: other.user.id }, include: { travellers: true } });
    const made = await addTestTraveller({ account: mayaAt(email), seed: standIn().seed, hasBucket: true });
    const maya = await prisma.user.findUniqueOrThrow({ where: { email }, select: { id: true } });
    const [map] = await prisma.travelMap.findMany({ where: { ownerId: maya.id }, select: { id: true } });
    const { agent } = await signIn(email, made.password);
    const photo = data(await uploadPhoto(agent, map.id, { countryCode: 'FR', sizes: ORIGINAL_SIZES })).photo;
    const keys = (await prisma.photoVariant.findMany({ where: { photoId: photo.id }, select: { media: { select: { key: true } } } })).map((v) => v.media.key);
    expect(keys.length).toBeGreaterThan(0);
    expect(keys.every(inBucket)).toBe(true);

    expect(await removeTestTraveller({ account: mayaAt(email) })).toEqual({ removed: true, email, maps: 1, photos: 1 });
    expect(await prisma.user.findUnique({ where: { id: maya.id } })).toBeNull();
    expect(await prisma.travelMap.count({ where: { id: map.id } })).toBe(0);
    expect(keys.filter(inBucket)).toEqual([]);
    expect(await prisma.travelMap.findMany({ where: { ownerId: other.user.id }, include: { travellers: true } })).toEqual(otherMaps);
    // Run again, there's nothing left to take
    expect(await removeTestTraveller({ account: mayaAt(email) })).toEqual({ removed: false, email, reason: 'none' });
  });

  it('never removes an account at her address that this script didn’t make', async () => {
    const { user, email } = await signUp('NotMayaRemove');
    expect(await removeTestTraveller({ account: mayaAt(email) })).toEqual({ removed: false, email, reason: 'not ours' });
    expect(await prisma.user.findUnique({ where: { id: user.id } })).not.toBeNull();
    expect((await signIn(email, PASSWORD)).status).toBe(200);
  });
});
