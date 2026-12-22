// The map's banner and the supporter badge on it went on 23 Dec 2026 (the user's wish: "delete
// this banner on the top of the map"): a paying owner's map no longer carries a badge, for the
// owner, a viewer or a share link, and the badge's old switch in the map settings is dropped.
// The owner still gets their map's plan fields.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, givePlan, prisma, signUp } from './helpers.js';

afterAll(cleanUp);

describe('no supporter badge', () => {
  let owner;
  let viewer;
  let map;
  let shareCode;

  beforeAll(async () => {
    [owner, viewer] = await Promise.all([signUp('NoBadgeOwner'), signUp('NoBadgeViewer')]);
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: viewer.email, role: 'VIEWER' })).status).toBe(201);
    expect((await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    ({ shareCode } = await prisma.travelMap.findUnique({ where: { id: map.id }, select: { shareCode: true } }));
    await givePlan(owner.user.id, { plan: 'PREMIUM' });
  });

  it('is on no map reply of a First Class owner’s map, share links too', async () => {
    const own = data(await owner.agent.get(`/api/maps/${map.id}`)).map;
    expect(own).not.toHaveProperty('supporter');
    expect(own).toMatchObject({ accountPlan: { id: 'PREMIUM' } });
    const viewed = data(await viewer.agent.get(`/api/maps/${map.id}`)).map;
    expect(viewed).not.toHaveProperty('supporter');
    expect(viewed).not.toHaveProperty('accountPlan');
    expect(data(await anon().get(`/api/shared/${shareCode}`)).map).not.toHaveProperty('supporter');
  });

  it('drops the banner’s and the badge’s old switches from the map settings', async () => {
    const res = await owner.agent.put('/api/users/map-settings').send({ mapSettings: { showUserBanner: false, showSupporterBadge: false, showGrid: true } });
    expect(res.status).toBe(200);
    expect(data(res).mapSettings).not.toHaveProperty('showUserBanner');
    expect(data(res).mapSettings).not.toHaveProperty('showSupporterBadge');
    expect(data(res).mapSettings).toMatchObject({ showGrid: true });
  });
});
