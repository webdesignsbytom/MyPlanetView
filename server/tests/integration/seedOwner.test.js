// The seed's owner account (prisma/seed/owner.js): a verified developer, First Class for life,
// just the account, its one map a new sign-up's; skipped without SEED_OWNER_PASSWORD.
import { afterAll, describe, expect, it, vi } from 'vitest';
import request from 'supertest';
import app from '../../src/server.js';
import { PASSWORD, cleanUp, data, prisma, trackUser } from './helpers.js';
import { OWNER_ACCOUNT, seedOwnerAccount } from '../../prisma/seed/owner.js';
import { DEFAULT_MAP_NAME } from '../../src/services/travel/maps.js';

afterAll(cleanUp);

describe("the seed's owner account", () => {
  it('is skipped without a password in the env file', async () => {
    delete process.env.SEED_OWNER_PASSWORD;
    await seedOwnerAccount();
    expect(await prisma.user.findUnique({ where: { email: OWNER_ACCOUNT.email } })).toBeNull();
  });

  it('is a verified developer, First Class for life, with just the map a new sign-up gets', async () => {
    const log = vi.spyOn(console, 'log').mockImplementation(() => {});
    process.env.SEED_OWNER_PASSWORD = PASSWORD;
    try {
      await seedOwnerAccount();
    } finally {
      delete process.env.SEED_OWNER_PASSWORD;
    }
    const printed = log.mock.calls.flat().map(String);
    log.mockRestore();
    const user = await prisma.user.findUniqueOrThrow({ where: { email: OWNER_ACCOUNT.email } });
    trackUser(user.id);
    // Its own password, never printed
    expect(printed.some((line) => line.includes(PASSWORD))).toBe(false);
    expect(printed.some((line) => line.includes('a new map to set up'))).toBe(true);
    expect(user).toMatchObject({ name: 'Tom', emailVerified: true, role: 'DEVELOPER' });

    const grants = await prisma.planGrant.findMany({ where: { userId: user.id } });
    expect(grants).toEqual([expect.objectContaining({ plan: 'PREMIUM', extraMaps: 0 })]);
    expect(grants[0].endsAt.toISOString()).toBe('9999-12-31T00:00:00.000Z');

    const maps = await prisma.travelMap.findMany({
      where: { ownerId: user.id },
      orderBy: { createdAt: 'asc' },
      include: { travellers: { orderBy: { position: 'asc' } } },
    });
    // Just the one map every sign-up gets, nothing set up on it
    expect(maps.map((m) => [m.name, m.groupType, m.isDefault, m.travellers.map((t) => [t.name, t.userId])])).toEqual([
      [DEFAULT_MAP_NAME, 'SOLO', true, [['Tom', user.id]]],
    ]);

    // Signing in with that password shows First Class, free for life, on its map
    const agent = request.agent(app);
    expect((await agent.post('/api/auth/sign-in/email').send({ email: OWNER_ACCOUNT.email, password: PASSWORD })).status).toBe(200);
    expect(data(await agent.get('/api/billing'))).toMatchObject({
      plan: 'PREMIUM',
      source: 'COMPLIMENTARY',
      grant: { plan: 'PREMIUM', endsAt: '9999-12-31T00:00:00.000Z' },
      extraMapsGiven: 0,
      economyMapIds: [],
      lockedMapIds: [],
    });
    for (const map of maps) {
      expect(data(await agent.get(`/api/maps/${map.id}`)).map).toMatchObject({ plan: { id: 'PREMIUM' }, tier: 'PLAN' });
    }
    // A developer: the admin pages and the developer's own (the events log)
    expect((await agent.get('/api/users/admin/feedback')).status).toBe(200);
    expect((await agent.get('/api/events/get-paginated-events')).status).toBe(200);
  });
});
