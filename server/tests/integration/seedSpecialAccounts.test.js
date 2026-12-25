// The seed's special accounts (prisma/seed/specialAccounts.js): verified logins with a printed
// password, their free memberships and their maps exactly as written.
import { afterAll, describe, expect, it, vi } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { cleanUp, data, prisma, testEmail, trackUser } from './helpers.js';
import { printSpecialLogins, seedSpecialAccounts } from '../../prisma/seed/specialAccounts.js';
import { SPECIAL_ACCOUNTS } from '../../prisma/seed/data/specialAccounts.js';

afterAll(cleanUp);

async function signIn(email, password) {
  const agent = request.agent(app);
  expect((await agent.post('/api/auth/sign-in/email').send({ email, password })).status).toBe(200);
  return agent;
}

const mapsOf = (userId) =>
  prisma.travelMap.findMany({
    where: { ownerId: userId },
    orderBy: { createdAt: 'asc' },
    include: { travellers: { orderBy: { position: 'asc' } } },
  });

describe("the seed's special accounts", () => {
  it('gives Chloe First Class for life on her solo, couple’s and family maps, with a new password', async () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {});
    const logins = await seedSpecialAccounts(SPECIAL_ACCOUNTS.filter((a) => a.email === 'chloe@myplanetview.me'));
    printSpecialLogins(logins);
    const printed = log.mock.calls.flat().map(String);
    log.mockRestore();
    // Tracked first, so a failed check below still cleans the account up
    const user = await prisma.user.findUniqueOrThrow({ where: { email: 'chloe@myplanetview.me' } });
    trackUser(user.id);

    const [{ email, password }] = logins;
    expect(email).toBe('chloe@myplanetview.me');
    // Printed, as nothing else keeps it
    expect(printed.filter((line) => line.includes(password))).toHaveLength(2);
    expect(user).toMatchObject({ name: 'Chloe', emailVerified: true, role: 'USER' });
    const grants = await prisma.planGrant.findMany({ where: { userId: user.id } });
    expect(grants).toEqual([expect.objectContaining({ plan: 'PREMIUM', extraMaps: 0 })]);
    expect(grants[0].endsAt.toISOString()).toBe('9999-12-31T00:00:00.000Z');

    const maps = await mapsOf(user.id);
    expect(maps.map((m) => [m.name, m.groupType, m.isDefault])).toEqual([
      ["Chloe's travels", 'SOLO', true],
      ["Chloe & Vladana's travels", 'COUPLE', false],
      ["Chloe, Vladana & Luka's travels", 'FAMILY', false],
    ]);
    // She's the first traveller on each, linked to her login
    expect(maps.map((m) => m.travellers.map((t) => [t.name, t.userId]))).toEqual([
      [['Chloe', user.id]],
      [['Chloe', user.id], ['Vladana', null]],
      [['Chloe', user.id], ['Vladana', null], ['Luka', null]],
    ]);

    // Signed in with the printed password: every map First Class, free for life
    const agent = await signIn(email, password);
    expect(data(await agent.get('/api/billing'))).toMatchObject({
      plan: 'PREMIUM',
      source: 'COMPLIMENTARY',
      grant: { plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' },
      extraMapsPaid: 0,
      extraMapsGiven: 0,
      economyMapIds: [],
      lockedMapIds: [],
    });
    const listed = data(await agent.get('/api/maps')).maps;
    expect(listed.map((m) => [m.name, m.tier])).toEqual(
      expect.arrayContaining(maps.map((m) => [m.name, 'PLAN']))
    );
    for (const map of maps) {
      expect(data(await agent.get(`/api/maps/${map.id}`)).map).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN' });
    }
  });

  it('gives Sam the same on a solo and a couple’s map, and a family map made later is First Class too', async () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {});
    const [login] = await seedSpecialAccounts(SPECIAL_ACCOUNTS.filter((a) => a.email === 'sam@myplanetview.me'));
    log.mockRestore();
    const user = await prisma.user.findUniqueOrThrow({ where: { email: 'sam@myplanetview.me' } });
    trackUser(user.id);

    const maps = await mapsOf(user.id);
    expect(maps.map((m) => [m.name, m.groupType, m.travellers.map((t) => [t.name, t.userId])])).toEqual([
      ["Sam's travels", 'SOLO', [['Sam', user.id]]],
      ["Sam & Alex's travels", 'COUPLE', [['Sam', user.id], ['Alex', null]]],
    ]);

    const agent = await signIn('sam@myplanetview.me', login.password);
    for (const map of maps) {
      expect(data(await agent.get(`/api/maps/${map.id}`)).map).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN' });
    }
    const family = await agent
      .post('/api/maps')
      .send({ name: 'The family', groupType: 'FAMILY', travellers: [{ name: 'Sam' }, { name: 'Alex' }, { name: 'Baby' }] });
    expect(family.status).toBe(201);
    expect(data(await agent.get(`/api/maps/${data(family).map.id}`)).map).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN' });
  });

  it('seeds Business for life on all three free maps, and memberships for some months', async () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {});
    const business = testEmail('BusinessFriend');
    const promoter = testEmail('Promoter');
    const logins = await seedSpecialAccounts([
      {
        email: business,
        name: 'Sam',
        membership: { plan: 'REGULAR', forLife: true, extraMaps: 0 },
        maps: [
          { name: 'Main', groupType: 'SOLO', travellers: [{ name: 'Sam', lastName: 'Lee', birthDate: '1990-04-02' }] },
          { name: 'Second', groupType: 'SOLO', travellers: ['Sam'] },
        ],
      },
      { email: promoter, name: 'Pat', membership: { plan: 'PREMIUM', months: 24, extraMaps: 1 }, maps: [{ name: 'Pat', groupType: 'SOLO', travellers: ['Pat'] }] },
    ]);
    log.mockRestore();
    const [samLogin, patLogin] = logins;

    const sam = await prisma.user.findUniqueOrThrow({ where: { email: business } });
    trackUser(sam.id);
    const pat = await prisma.user.findUniqueOrThrow({ where: { email: promoter } });
    trackUser(pat.id);
    expect(samLogin.password).not.toBe(patLogin.password);

    const [main, second] = await mapsOf(sam.id);
    expect(main.travellers[0]).toMatchObject({ name: 'Sam', lastName: 'Lee', userId: sam.id });
    expect(main.travellers[0].birthDate.toISOString()).toBe('1990-04-02T00:00:00.000Z');
    const samAgent = await signIn(business, samLogin.password);
    expect(data(await samAgent.get(`/api/maps/${main.id}`)).map).toMatchObject({ plan: { id: 'REGULAR' }, tier: 'PLAN' });
    expect(data(await samAgent.get(`/api/maps/${second.id}`)).map).toMatchObject({ plan: { id: 'REGULAR' }, accountPlan: { id: 'REGULAR' }, tier: 'PLAN' });

    const [patGrant] = await prisma.planGrant.findMany({ where: { userId: pat.id } });
    expect(patGrant).toMatchObject({ plan: 'PREMIUM', extraMaps: 1 });
    const days = (patGrant.endsAt - patGrant.startsAt) / (24 * 60 * 60 * 1000);
    expect(days).toBeGreaterThanOrEqual(730);
    expect(days).toBeLessThanOrEqual(731);
  });

  it('seeds none when one is written wrong', async () => {
    const good = testEmail('NotSeeded');
    await expect(
      seedSpecialAccounts([
        { email: good, name: 'Fine', membership: null, maps: [{ name: 'M', groupType: 'SOLO', travellers: ['Fine'] }] },
        { email: testEmail('Wrong'), name: 'Wrong', membership: { plan: 'GOLD', forLife: true }, maps: [] },
      ])
    ).rejects.toThrow(/Special account not seeded/);
    expect(await prisma.user.findUnique({ where: { email: good } })).toBeNull();
  });
});
