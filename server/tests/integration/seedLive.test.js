// `npm run seed:live`'s accounts (prisma/seed/liveAccounts.js): the owner's and the special
// accounts added to a database that already has people on it, never wiping, never changing an
// account already there, never emailing anyone.
import { afterAll, describe, expect, it } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { PASSWORD, cleanUp, data, prisma, sentEmails, signUp, testEmail, trackUser } from './helpers.js';
import { addMissingAccounts } from '../../prisma/seed/liveAccounts.js';
import { SPECIAL_ACCOUNTS } from '../../prisma/seed/data/specialAccounts.js';
import { OWNER_ACCOUNT } from '../../prisma/seed/owner.js';
import { DEFAULT_MAP_NAME } from '../../src/services/travel/maps.js';

afterAll(cleanUp);

// The owner's account as the seed has it, at a test address
const ownerAt = (email) => ({ ...OWNER_ACCOUNT, email });

const friendAt = (email, name = 'Chloe') => ({
  email,
  name,
  membership: { plan: 'PREMIUM', forLife: true, extraMaps: 0, reason: 'Family' },
  maps: [
    { name: `${name}'s travels`, groupType: 'SOLO', travellers: [name] },
    { name: `${name} & Vladana's travels`, groupType: 'COUPLE', travellers: [name, 'Vladana'] },
  ],
});

async function track(email) {
  const user = await prisma.user.findUnique({ where: { email } });
  if (user) trackUser(user.id);
  return user;
}

async function signIn(email, password) {
  const agent = request.agent(app);
  const res = await agent.post('/api/auth/sign-in/email').send({ email, password });
  return { agent, status: res.status };
}

const mapsOf = (userId) =>
  prisma.travelMap.findMany({
    where: { ownerId: userId },
    orderBy: { createdAt: 'asc' },
    include: { travellers: { orderBy: { position: 'asc' } } },
  });

describe('adding your accounts to the live site', () => {
  it('adds the owner and the special accounts that have no login, as written, without an email', async () => {
    const ownerEmail = testEmail('LiveOwner');
    const friendEmail = testEmail('LiveFriend');
    const announced = [];
    const result = await addMissingAccounts({
      owner: ownerAt(ownerEmail),
      ownerPassword: PASSWORD,
      accounts: [friendAt(friendEmail)],
      onCreated: (login) => announced.push(login),
    });
    const owner = await track(ownerEmail);
    const friend = await track(friendEmail);

    expect(result.existing).toEqual([]);
    expect(result.ownerSkipped).toBe(false);
    // The owner's password is never handed back; the friend's new one is, as each is made
    expect(result.created).toEqual([
      { email: ownerEmail, password: null },
      { email: friendEmail, password: expect.any(String) },
    ]);
    expect(announced).toEqual(result.created);

    expect(owner).toMatchObject({ name: 'Tom', role: 'DEVELOPER', emailVerified: true });
    expect(friend).toMatchObject({ name: 'Chloe', role: 'USER', emailVerified: true });
    // The owner's is just the account: the one map a new sign-up gets, left to set up
    expect((await mapsOf(owner.id)).map((m) => [m.name, m.groupType, m.isDefault, m.travellers.map((t) => [t.name, t.userId])])).toEqual([
      [DEFAULT_MAP_NAME, 'SOLO', true, [['Tom', owner.id]]],
    ]);

    // Nobody is emailed
    expect(sentEmails().filter((e) => [ownerEmail, friendEmail].includes(e.to))).toEqual([]);

    // Both sign in, First Class for life on every map
    for (const [email, password, user] of [
      [ownerEmail, PASSWORD, owner],
      [friendEmail, result.created[1].password, friend],
    ]) {
      const { agent, status } = await signIn(email, password);
      expect(status).toBe(200);
      expect(data(await agent.get('/api/billing'))).toMatchObject({
        plan: 'PREMIUM',
        source: 'COMPLIMENTARY',
        grant: { plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' },
        extraMapsGiven: 0,
        lockedMapIds: [],
      });
      for (const map of await mapsOf(user.id)) {
        expect(data(await agent.get(`/api/maps/${map.id}`)).map).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN' });
      }
    }
  });

  it('leaves an account already there as it is: its password, maps and plan', async () => {
    const { user, email } = await signUp('AlreadyLive');
    const before = await mapsOf(user.id);

    const result = await addMissingAccounts({
      owner: ownerAt(email),
      ownerPassword: 'a-different-password',
      accounts: [friendAt(email.replace('@', '-friend@'))],
    });
    await track(email.replace('@', '-friend@'));

    expect(result.existing).toEqual([email]);
    expect(result.created.map((login) => login.email)).toEqual([email.replace('@', '-friend@')]);
    expect(await mapsOf(user.id)).toEqual(before);
    expect(await prisma.planGrant.findMany({ where: { userId: user.id } })).toEqual([]);
    expect(await prisma.user.findUniqueOrThrow({ where: { id: user.id } })).toMatchObject({ role: user.role, name: user.name });
    expect((await signIn(email, PASSWORD)).status).toBe(200);
    expect((await signIn(email, 'a-different-password')).status).not.toBe(200);
  });

  it('skips the owner without a password, and still adds the others', async () => {
    const ownerEmail = testEmail('NoPasswordOwner');
    const friendEmail = testEmail('StillAdded');
    const result = await addMissingAccounts({ owner: ownerAt(ownerEmail), ownerPassword: undefined, accounts: [friendAt(friendEmail, 'Sam')] });
    await track(friendEmail);

    expect(result.ownerSkipped).toBe(true);
    expect(await prisma.user.findUnique({ where: { email: ownerEmail } })).toBeNull();
    expect(result.created.map((login) => login.email)).toEqual([friendEmail]);
  });

  it('adds none when one is written wrong', async () => {
    const ownerEmail = testEmail('WrongOwner');
    const good = testEmail('FineButNotAdded');
    await expect(
      addMissingAccounts({
        owner: ownerAt(ownerEmail),
        ownerPassword: PASSWORD,
        accounts: [friendAt(good), { email: testEmail('Wrong'), name: 'Wrong', membership: { plan: 'GOLD', forLife: true }, maps: [] }],
      })
    ).rejects.toThrow(/No accounts added/);
    expect(await prisma.user.findUnique({ where: { email: ownerEmail } })).toBeNull();
    expect(await prisma.user.findUnique({ where: { email: good } })).toBeNull();
  });

  it('adds a Business for life account as written, signing in with its 8-character password', async () => {
    // Mandy's entry as the seed has it, at a test address
    const email = testEmail('LiveBusiness');
    const written = { ...SPECIAL_ACCOUNTS.find((a) => a.email === 'mandy@myplanetview.me'), email };
    const result = await addMissingAccounts({ owner: ownerAt(testEmail('LiveBusinessOwner')), ownerPassword: null, accounts: [written] });
    const user = await track(email);

    expect(result.ownerSkipped).toBe(true);
    const [{ password }] = result.created;
    expect(password).toMatch(/^[A-Za-z2-9!@#$%&*?]{8}$/);
    expect(password).not.toContain('-');
    expect(user).toMatchObject({ name: 'Mandy', role: 'USER', emailVerified: true });

    const { agent, status } = await signIn(email, password);
    expect(status).toBe(200);
    expect(data(await agent.get('/api/billing'))).toMatchObject({
      plan: 'REGULAR',
      source: 'COMPLIMENTARY',
      grant: { plan: 'REGULAR', endsAt: '9999-12-31T00:00:00.000Z' },
      extraMapsGiven: 0,
    });
    const maps = await mapsOf(user.id);
    expect(maps.map((m) => [m.name, m.groupType, m.isDefault, m.travellers.map((t) => [t.name, t.userId])])).toEqual([
      ["Mandy's travels", 'SOLO', true, [['Mandy', user.id]]],
    ]);
    expect(data(await agent.get(`/api/maps/${maps[0].id}`)).map).toMatchObject({ plan: { id: 'REGULAR' }, tier: 'PLAN' });
  });

  it('adds Gigie First Class for life on every map, as written', async () => {
    // Gigie's entry as the seed has it, at a test address
    const email = testEmail('LiveGigie');
    const written = { ...SPECIAL_ACCOUNTS.find((a) => a.email === 'gigie@myplanetview.me'), email };
    const result = await addMissingAccounts({ owner: ownerAt(testEmail('LiveGigieOwner')), ownerPassword: null, accounts: [written] });
    const user = await track(email);

    const [{ password }] = result.created;
    expect(user).toMatchObject({ name: 'Gigie', role: 'USER', emailVerified: true });

    const { agent, status } = await signIn(email, password);
    expect(status).toBe(200);
    expect(data(await agent.get('/api/billing'))).toMatchObject({
      plan: 'PREMIUM',
      source: 'COMPLIMENTARY',
      grant: { plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' },
      extraMapsGiven: 0,
      lockedMapIds: [],
    });
    const maps = await mapsOf(user.id);
    expect(maps.map((m) => [m.name, m.groupType, m.isDefault, m.travellers.map((t) => [t.name, t.userId])])).toEqual([
      ["Gigie's travels", 'SOLO', true, [['Gigie', user.id]]],
    ]);
    expect(data(await agent.get(`/api/maps/${maps[0].id}`)).map).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN' });
  });
});
