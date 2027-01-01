// Junk sent to every route the app serves (26 Dec 2026, the test audit): what a careless user
// or someone probing the API might send, in the address, the body and the query (junk.js). Each
// route tests its own bad input; this checks the rest: whatever arrives, the answer is a 4xx
// (or a 503 for a service turned off here, like Stripe: junkPaid.test.js turns those on), never
// a 500, and nothing leaks onto Object.prototype. The routes come off the app itself
// (tests/routeList.js), so a new route is covered the day it's added.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';
import { probeRoute } from './junk.js';

const { default: app } = await import('../../src/server.js');
const { routesOf } = await import('../routeList.js');

afterAll(cleanUp);

const { routes } = routesOf(app);
// better-auth's own routes are its library's to test; the "delete all" admin tools would wipe
// tables other test files read
const SKIP = (route) => route.path.startsWith('/api/auth/') || route.path.includes('delete-all');

describe('junk sent to every route', () => {
  let owner;
  let real;

  beforeAll(async () => {
    owner = await signUp('JunkOwner');
    // An admin, so the admin routes read their input too
    await prisma.user.update({ where: { id: owner.user.id }, data: { role: 'ADMIN' } });
    const map = await defaultMapOf(owner.agent);
    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Lisbon', startDate: '2025-03-01', endDate: '2025-03-08' })).trip;
    const photo = data(await uploadPhoto(owner.agent, map.id, { countryCode: 'PT', tripId: trip.id })).photo;
    expect((await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    const { shareCode } = data(await owner.agent.get(`/api/maps/${map.id}/sharing`));
    real = { mapId: map.id, tripId: trip.id, photoId: photo.id, code: shareCode };
  });

  const groups = Object.entries(Object.groupBy(routes.filter((r) => !SKIP(r)), (r) => r.path.split('/').slice(0, 3).join('/') || '/'));

  it('reaches every group of routes', () => {
    expect(groups.length).toBeGreaterThan(25);
  });

  it.each(groups)('%s: never a 500, signed in', async (_, list) => {
    const failures = [];
    for (const route of list) failures.push(...(await probeRoute({ agent: owner.agent, name: 'signed in' }, route, real)));
    expect(failures).toEqual([]);
  }, 180_000);

  it('never a 500 for a visitor on the routes open to anyone', async () => {
    const visitor = { agent: anon(), name: 'visitor' };
    const open = routes.filter((r) => !SKIP(r) && !r.guards.includes('validateAuthentication'));
    expect(open.length).toBeGreaterThan(40);
    const failures = [];
    for (const route of open) failures.push(...(await probeRoute(visitor, route, real)));
    expect(failures).toEqual([]);
  }, 180_000);

  it('leaves nothing on Object.prototype, and the owner still only an admin', async () => {
    expect(Object.keys(Object.prototype)).toEqual([]);
    expect({}.polluted).toBeUndefined();
    expect({}.isAdmin).toBeUndefined();
    expect((await prisma.user.findUniqueOrThrow({ where: { id: owner.user.id } })).role).toBe('ADMIN');
  });
});
