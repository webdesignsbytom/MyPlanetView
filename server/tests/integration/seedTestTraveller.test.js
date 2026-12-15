// `npm run seed:traveller` (prisma/seed/liveTestTraveller.js): the test account Maya added to
// the live site on her own, only while her address has no account, never touching anyone
// else's, never emailing anyone. Her map's history is the heavy traveller's
// (seedHeavyTraveller, tested in seedHeavyTraveller.test.js); here a stand-in fills it.
import { afterAll, describe, expect, it } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { PASSWORD, cleanUp, data, prisma, sentEmails, signUp, testEmail, trackUser } from './helpers.js';
import { addTestTraveller, TEST_TRAVELLER_ACCOUNT, testTravellerProblems } from '../../prisma/seed/liveTestTraveller.js';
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
