// `npm run seed:live`'s accounts (prisma/seed/liveAccounts.js): the owner's and the special
// accounts added to a database that already has people on it, never wiping, never changing an
// account already there, never emailing anyone.
import { afterAll, describe, expect, it } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { PASSWORD, cleanUp, data, prisma, sentEmails, signUp, testEmail, trackUser, uploadPhoto } from './helpers.js';
import { addMissingAccounts, resetOwnerAccount, resetSeedPassword, trimSeededExtraMaps } from '../../prisma/seed/liveAccounts.js';
import { SPECIAL_ACCOUNTS } from '../../prisma/seed/data/specialAccounts.js';
import { OWNER_ACCOUNT } from '../../prisma/seed/owner.js';
import { DEFAULT_MAP_NAME } from '../../src/services/travel/maps.js';
import { FOR_LIFE_ENDS_AT } from '../../src/utils/promoCodes.js';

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

// 26 Dec 2026, the user's wish: the live site's seeded memberships from when they had 2 extra
// maps (scripts/trim-seed-extra-maps.mjs)
describe('trimming the seeded memberships’ extra maps', () => {
  it('brings only the seed’s for-life grants down to its extra maps now, and only with apply', async () => {
    const ownerEmail = testEmail('TrimOwner');
    const friendEmail = testEmail('TrimFriend');
    const owner = ownerAt(ownerEmail);
    const friend = friendAt(friendEmail);
    await addMissingAccounts({ owner, ownerPassword: PASSWORD, accounts: [friend] });
    const [ownerUser, friendUser] = [await track(ownerEmail), await track(friendEmail)];
    // As the old seed wrote them: 2 extra maps each
    await prisma.planGrant.updateMany({ where: { userId: { in: [ownerUser.id, friendUser.id] } }, data: { extraMaps: 2 } });
    // ...and what it must leave alone: an admin's grant to the friend, and someone not on the list
    const admin = await signUp('TrimAdmin');
    const adminGrant = await prisma.planGrant.create({
      data: { userId: friendUser.id, plan: 'PREMIUM', endsAt: FOR_LIFE_ENDS_AT, extraMaps: 3, grantedById: admin.user.id },
    });
    const outsider = await signUp('TrimOutsider');
    const outsiderGrant = await prisma.planGrant.create({ data: { userId: outsider.user.id, plan: 'PREMIUM', endsAt: FOR_LIFE_ENDS_AT, extraMaps: 2 } });
    const extraMapsOf = async (userId) =>
      (await prisma.planGrant.findMany({ where: { userId }, orderBy: { createdAt: 'asc' }, select: { extraMaps: true } })).map((g) => g.extraMaps);

    const expected = [
      { email: ownerEmail, plan: 'PREMIUM', from: 2, to: 0, ownedMaps: 1 },
      { email: friendEmail, plan: 'PREMIUM', from: 2, to: 0, ownedMaps: 2 },
    ];
    const accounts = { owner, accounts: [friend] };
    // Without apply it only says what it would change
    expect(await trimSeededExtraMaps(accounts)).toEqual(expected);
    expect(await extraMapsOf(ownerUser.id)).toEqual([2]);
    expect(await extraMapsOf(friendUser.id)).toEqual([2, 3]);

    expect(await trimSeededExtraMaps({ ...accounts, apply: true })).toEqual(expected);
    expect(await extraMapsOf(ownerUser.id)).toEqual([0]);
    expect(await extraMapsOf(friendUser.id)).toEqual([0, 3]);
    expect((await prisma.planGrant.findUnique({ where: { id: adminGrant.id } })).extraMaps).toBe(3);
    expect((await prisma.planGrant.findUnique({ where: { id: outsiderGrant.id } })).extraMaps).toBe(2);
    // Done once: nothing more to change
    expect(await trimSeededExtraMaps({ ...accounts, apply: true })).toEqual([]);
  });

  it('never raises a grant, and skips one on another plan', async () => {
    const email = testEmail('TrimBusiness');
    const friend = friendAt(email, 'Josh');
    await addMissingAccounts({ owner: ownerAt(testEmail('TrimBusinessOwner')), ownerPassword: null, accounts: [friend] });
    const user = await track(email);
    // An admin later moved it to Business by hand, giving 4 extra
    await prisma.planGrant.updateMany({ where: { userId: user.id }, data: { plan: 'REGULAR', extraMaps: 4 } });
    expect(await trimSeededExtraMaps({ owner: ownerAt(testEmail('TrimNobody')), accounts: [friend], apply: true })).toEqual([]);
    // Fewer than the seed's: left as it is too
    const raised = { ...friend, membership: { ...friend.membership, plan: 'REGULAR', extraMaps: 6 } };
    expect(await trimSeededExtraMaps({ owner: ownerAt(testEmail('TrimNobody')), accounts: [raised], apply: true })).toEqual([]);
    expect((await prisma.planGrant.findFirst({ where: { userId: user.id } })).extraMaps).toBe(4);
  });
});

// 26 Dec 2026, the user's wish: Gigie's printed password wasn't kept (scripts/reset-seed-password.mjs)
describe('a new password for a special account', () => {
  it('sets one that signs in, the old one no longer does, and signs out its sessions', async () => {
    const email = testEmail('ResetFriend');
    const friend = friendAt(email);
    const { created } = await addMissingAccounts({ owner: ownerAt(testEmail('ResetOwner')), ownerPassword: null, accounts: [friend] });
    const user = await track(email);
    const [{ password: old }] = created;
    expect((await signIn(email, old)).status).toBe(200);
    // (its sign-up's session and this one)
    expect(await prisma.session.count({ where: { userId: user.id } })).toBeGreaterThan(0);

    const login = await resetSeedPassword(`  ${email.toUpperCase()} `, { accounts: [friend] });
    expect(login.email).toBe(email);
    expect(login.password).not.toBe(old);
    expect(await prisma.session.count({ where: { userId: user.id } })).toBe(0);
    expect((await signIn(email, old)).status).toBe(401);
    expect((await signIn(email, login.password)).status).toBe(200);
  });

  it('changes no one else’s', async () => {
    const outsider = await signUp('ResetOutsider');
    await expect(resetSeedPassword(outsider.email, { accounts: [friendAt(testEmail('ResetListed'))] })).rejects.toThrow(/isn’t one of the special accounts/);
    expect((await signIn(outsider.email, PASSWORD)).status).toBe(200);
    // On the list, but not on the site yet
    const missing = testEmail('ResetMissing');
    await expect(resetSeedPassword(missing, { accounts: [friendAt(missing)] })).rejects.toThrow(/has no account yet/);
    await expect(resetSeedPassword('', { accounts: [] })).rejects.toThrow(/No address/);
  });
});

// 2 Jan 2027, the user's wish: the live site's owner account still had the two maps the seed
// wrote before 25 Dec, then "a full reset... nothing done on the site" (`npm run seed:live --
// --reset-owner`)
describe('wiping the owner’s account and making it again, as new', () => {
  const oldOwnerAt = (email) => ({
    ...ownerAt(email),
    maps: [
      { name: "Tom & Gigie's travels", groupType: 'COUPLE', travellers: ['Tom', 'Gigie'] },
      { name: "Tom's travels", groupType: 'SOLO', travellers: ['Tom'] },
    ],
  });

  it('leaves nothing of the old account: a new one with its role, a verified email, First Class for life and one new map', async () => {
    const email = testEmail('ResetOwnerMaps');
    await addMissingAccounts({ owner: oldOwnerAt(email), ownerPassword: PASSWORD, accounts: [] });
    const old = await track(email);
    const oldMaps = await mapsOf(old.id);
    expect(oldMaps).toHaveLength(2);
    const { agent: oldAgent } = await signIn(email, PASSWORD);
    // Shared on a friend's map, with a photo it put there
    const friend = await signUp('ResetOwnerFriend');
    const friendMap = await prisma.travelMap.findFirstOrThrow({ where: { ownerId: friend.user.id } });
    await prisma.mapMember.create({ data: { mapId: friendMap.id, userId: old.id, role: 'EDITOR' } });
    expect((await oldAgent.put(`/api/maps/${friendMap.id}/visits/FR`).send({ status: 'VISITED' })).status).toBe(200);
    const uploaded = await uploadPhoto(oldAgent, friendMap.id, { countryCode: 'FR' });
    expect(uploaded.status, JSON.stringify(uploaded.body)).toBe(201);
    const { photo } = data(uploaded);
    // One map in the bin, map settings saved (the welcome seen), another plan given, and the
    // account changed since: a plain user, unverified, switched off
    await prisma.travelMap.update({ where: { id: oldMaps[1].id }, data: { deletedAt: new Date() } });
    const saved = { welcomeShown: true, mapType: 'regular' };
    await prisma.profile.upsert({ where: { userId: old.id }, create: { userId: old.id, mapSettings: saved }, update: { mapSettings: saved } });
    await prisma.planGrant.create({ data: { userId: old.id, plan: 'REGULAR', endsAt: new Date(Date.now() + 86_400_000), reason: 'A test' } });
    await prisma.user.update({ where: { id: old.id }, data: { role: 'USER', emailVerified: false, isActive: false } });

    expect(await resetOwnerAccount({ owner: ownerAt(email), ownerPassword: PASSWORD })).toEqual({ email, mapsDeleted: 2, sharesLeft: 1, photosLeft: 1 });

    // The old account is gone, and everything of its own with it
    expect(await prisma.user.findUnique({ where: { id: old.id } })).toBeNull();
    expect(await prisma.session.count({ where: { userId: old.id } })).toBe(0);
    expect(await prisma.planGrant.count({ where: { userId: old.id } })).toBe(0);
    expect(await prisma.profile.count({ where: { userId: old.id } })).toBe(0);
    expect(await prisma.travelMap.count({ where: { id: { in: oldMaps.map((m) => m.id) } } })).toBe(0);
    // The friend's map stays, the photo on it now theirs
    expect(await prisma.travelMap.count({ where: { id: friendMap.id } })).toBe(1);
    expect((await prisma.photo.findUniqueOrThrow({ where: { id: photo.id } })).uploaderId).toBe(friend.user.id);
    // Signed out everywhere
    expect((await oldAgent.get('/api/users/map-settings')).status).toBe(401);

    // The new one, as the seed makes it
    const user = await track(email);
    expect(user.id).not.toBe(old.id);
    expect(user).toMatchObject({ name: 'Tom', role: 'DEVELOPER', emailVerified: true, isActive: true });
    expect(await prisma.planGrant.findMany({ where: { userId: user.id } })).toMatchObject([{ plan: 'PREMIUM', endsAt: FOR_LIFE_ENDS_AT, extraMaps: 0 }]);
    const maps = await mapsOf(user.id);
    expect(maps.map((m) => [m.name, m.groupType, m.isDefault, m.deletedAt, m.travellers.map((t) => t.userId)])).toEqual([
      [DEFAULT_MAP_NAME, 'SOLO', true, null, [user.id]],
    ]);
    expect(await prisma.mapMember.count({ where: { userId: user.id } })).toBe(0);
    expect(await prisma.photo.count({ where: { uploaderId: user.id } })).toBe(0);
    // Nobody is emailed
    expect(sentEmails().filter((e) => e.to === email)).toEqual([]);
    // It signs in with the password given, with no map settings saved, so the map greets it
    const { agent, status } = await signIn(email, PASSWORD);
    expect(status).toBe(200);
    expect(data(await agent.get('/api/users/map-settings'))).toEqual({ mapSettings: null });
    expect(data(await agent.get('/api/billing'))).toMatchObject({ plan: 'PREMIUM', source: 'COMPLIMENTARY' });
  });

  it('changes nothing without a password to sign in with, and nothing for an address with no account', async () => {
    const email = testEmail('ResetOwnerNoPassword');
    await addMissingAccounts({ owner: ownerAt(email), ownerPassword: PASSWORD, accounts: [] });
    const user = await track(email);
    const before = await mapsOf(user.id);

    for (const ownerPassword of ['', 'short']) {
      await expect(resetOwnerAccount({ owner: ownerAt(email), ownerPassword })).rejects.toThrow(/SEED_OWNER_PASSWORD.*Nothing was changed/);
    }
    expect((await prisma.user.findUniqueOrThrow({ where: { email } })).id).toBe(user.id);
    expect(await mapsOf(user.id)).toEqual(before);
    expect((await signIn(email, PASSWORD)).status).toBe(200);

    expect(await resetOwnerAccount({ owner: ownerAt(testEmail('ResetOwnerNobody')), ownerPassword: PASSWORD })).toBeNull();
  });
});
