// Junk sent to every route the app serves (26 Dec 2026, the test audit): what a careless user
// or someone probing the API might send, in the address, the body and the query. Each route
// tests its own bad input; this checks the rest: whatever arrives, the answer is a 4xx (or a
// 503 for a service turned off in tests, like Stripe), never a 500, and nothing leaks onto
// Object.prototype. The routes come off the app itself (tests/routeList.js), so a new route is
// covered the day it's added.
import crypto from 'node:crypto';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

const { default: app } = await import('../../src/server.js');
const { routesOf } = await import('../routeList.js');

afterAll(cleanUp);

const { routes } = routesOf(app);
// better-auth's own routes are its library's to test; the "delete all" admin tools would wipe
// tables other test files read
const SKIP = (route) => route.path.startsWith('/api/auth/') || route.path.includes('delete-all');

// The fields the controllers read most, each sent with the wrong kind of value
const FIELDS = [
  'countryCode', 'countryCodes', 'title', 'name', 'notes', 'description', 'caption', 'message', 'details', 'label',
  'landmarkId', 'kind', 'plan', 'target', 'tripId', 'mapId', 'photoId', 'photoIds', 'travellerId', 'travellerIds',
  'itemId', 'itemIds', 'ids', 'groupType', 'travellers', 'interval', 'hidden', 'position', 'positions', 'role', 'email',
  'password', 'code', 'key', 'region', 'stateCode', 'latitude', 'longitude', 'takenAt', 'takenOn', 'seconds', 'measure',
  'startsOn', 'endsOn', 'startDate', 'endDate', 'visitedOn', 'happenedOn', 'year', 'month', 'from', 'to', 'toMapId',
  'style', 'layout', 'items', 'files', 'variants', 'visit', 'stop', 'tags', 'tag', 'type', 'source', 'currency',
  'quantity', 'productKey', 'variantId', 'url', 'toName', 'maxUses', 'freePlan', 'active', 'count', 'bytes', 'amount',
  'durationS', 'width', 'height', 'seen', 'status', 'linkAccess', 'visitedColour', 'seasonStyle', 'homeCountryCode',
  'coverPhotoId', 'screenshotKey', 'pictureKey', 'printFileKey', 'signature', 'trial', 'cancelAtPeriodEnd', 'token',
];
const fill = (value) => JSON.stringify(Object.fromEntries(FIELDS.map((field) => [field, value])));
const deep = (depth) => `${'{"a":'.repeat(depth)}1${'}'.repeat(depth)}`;
const LONG = 'x'.repeat(10_000);

const JSON_TYPE = 'application/json';
const BODIES = [
  ['an array', '[]'],
  ['a bare string', '"junk"'],
  ['a bare number', '42'],
  ['null', 'null'],
  ['broken JSON', '{"title": '],
  ['prototype keys', '{"__proto__":{"role":"ADMIN","isAdmin":true,"polluted":true},"constructor":{"prototype":{"polluted":true}}}'],
  ['objects for fields', fill({ $gt: '' })],
  ['lists for fields', fill(['a', { b: 1 }, null])],
  ['nulls for fields', fill(null)],
  ['true for fields', fill(true)],
  ['minus one for fields', fill(-1)],
  ['too big a number for fields', `{${FIELDS.map((field) => `"${field}":1e309`).join(',')}}`],
  ['odd text for fields', fill("' OR 1=1--<script>alert(1)</script>\u0000\u202e😀")],
  ['long text for fields', fill('x'.repeat(600))],
  ['very long text', JSON.stringify(Object.fromEntries(['title', 'name', 'notes', 'description', 'caption', 'message', 'details', 'label'].map((f) => [f, LONG])))],
  ['deeply nested fields', `{"title":${deep(2000)},"photoIds":${deep(2000)},"visit":${deep(2000)}}`],
  ['thousands of keys', JSON.stringify(Object.fromEntries(Array.from({ length: 5000 }, (_, i) => [`k${i}`, i])))],
].map(([label, raw]) => ({ label, raw, type: JSON_TYPE }));
// Not JSON at all: the body parser leaves the body empty
BODIES.push({ label: 'a form, not JSON', raw: 'title=x&name=y', type: 'text/plain' });

const QUERIES = [
  ['odd numbers', '?limit=-1&limit=abc&page=1e309&offset=NaN&cursor=%00&year=99999&month=13&take=0'],
  ['odd values', '?q=%27%20OR%201%3D1--&sort=__proto__&traveller=__proto__&countryCode=FR&countryCode=JP&kind[]=x'],
  ['very long', `?q=${'x'.repeat(3000)}&search=${'y'.repeat(3000)}`],
  ['bad encoding', '?q=%E0%A4%A&%E0%A4%A=1'],
];

// Already percent-encoded where they need to be; the bad encoding is meant
const JUNK_PARAMS = [
  ['a SQL-ish string', encodeURIComponent("' OR 1=1--")],
  ['an overlong string', 'x'.repeat(300)],
  ['bad encoding', '%E0%A4%A'],
  ['__proto__', '__proto__'],
  ['minus one', '-1'],
  ['a path out', encodeURIComponent('../../etc/passwd')],
];

const isWrite = (method) => method !== 'GET';
const allowed = (status) => status < 500 || status === 503;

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

  /** The route's address with each parameter `valueFor(name)`. */
  const address = (route, valueFor) => route.path.replace(/:([A-Za-z]+)/g, (_, name) => valueFor(name));
  // Real ids where there's one, a made-up one elsewhere; never a real one to a delete, which
  // would take the fixtures away from the routes after it
  const realAddress = (route) => address(route, (name) => (route.method !== 'DELETE' && real[name]) || crypto.randomUUID());

  async function probe(who, route) {
    const failures = [];
    const send = async (label, url, body) => {
      let req = who.agent[route.method === 'ALL' ? 'post' : route.method.toLowerCase()](url);
      if (body) req = req.set('Content-Type', body.type).send(body.raw);
      try {
        const res = await req;
        if (!allowed(res.status)) failures.push(`${route.key} (${who.name}, ${label}): ${res.status} ${JSON.stringify(res.body).slice(0, 160)}`);
      } catch (err) {
        failures.push(`${route.key} (${who.name}, ${label}): no answer, ${err.message}`);
      }
    };
    const withBody = isWrite(route.method) ? { raw: '{}', type: JSON_TYPE } : undefined;
    if (/:[A-Za-z]/.test(route.path)) {
      for (const [label, value] of JUNK_PARAMS) await send(`address: ${label}`, address(route, () => value), withBody);
    }
    if (isWrite(route.method)) {
      for (const body of BODIES) await send(`body: ${body.label}`, realAddress(route), body);
    } else {
      for (const [label, query] of QUERIES) await send(`query: ${label}`, realAddress(route) + query);
    }
    return failures;
  }

  const groups = Object.entries(Object.groupBy(routes.filter((r) => !SKIP(r)), (r) => r.path.split('/').slice(0, 3).join('/') || '/'));

  it('reaches every group of routes', () => {
    expect(groups.length).toBeGreaterThan(25);
  });

  it.each(groups)('%s: never a 500, signed in', async (_, list) => {
    const failures = [];
    for (const route of list) failures.push(...(await probe({ agent: owner.agent, name: 'signed in' }, route)));
    expect(failures).toEqual([]);
  }, 180_000);

  it('never a 500 for a visitor on the routes open to anyone', async () => {
    const visitor = { agent: anon(), name: 'visitor' };
    const open = routes.filter((r) => !SKIP(r) && !r.guards.includes('validateAuthentication'));
    expect(open.length).toBeGreaterThan(40);
    const failures = [];
    for (const route of open) failures.push(...(await probe(visitor, route)));
    expect(failures).toEqual([]);
  }, 180_000);

  it('leaves nothing on Object.prototype, and the owner still only an admin', async () => {
    expect(Object.keys(Object.prototype)).toEqual([]);
    expect({}.polluted).toBeUndefined();
    expect({}.isAdmin).toBeUndefined();
    expect((await prisma.user.findUniqueOrThrow({ where: { id: owner.user.id } })).role).toBe('ADMIN');
  });
});
