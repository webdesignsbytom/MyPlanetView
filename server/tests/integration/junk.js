// The junk the sweeps send (junkInput.test.js, junkPaid.test.js; 26 Dec 2026, the test audit):
// what a careless user or someone probing the API might put in an address, a body or a query,
// and `probeRoute`, which sends a route all of it and lists every answer that's a crash.
import crypto from 'node:crypto';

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
  'flow', 'extraMaps', 'address', 'months',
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
// A 503 is a service turned off in tests (Stripe, in junkInput.test.js), never a crash
const allowed = (status) => status < 500 || status === 503;

/** The route's address with each parameter `valueFor(name)`. */
const address = (route, valueFor) => route.path.replace(/:([A-Za-z]+)/g, (_, name) => valueFor(name));

/**
 * Sends `route` junk as `who` (`{ agent, name }`): every junk parameter in its address, and
 * every junk body (a write) or query (a read) at its real address, `real[name]` for each
 * parameter that has one (never for a delete, which would take it from the routes after it).
 * -> the crashes, as lines to read ([] when there are none)
 */
export async function probeRoute(who, route, real = {}) {
  const failures = [];
  const realAddress = () => address(route, (name) => (route.method !== 'DELETE' && real[name]) || crypto.randomUUID());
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
  const emptyBody = isWrite(route.method) ? { raw: '{}', type: JSON_TYPE } : undefined;
  if (/:[A-Za-z]/.test(route.path)) {
    for (const [label, value] of JUNK_PARAMS) await send(`address: ${label}`, address(route, () => value), emptyBody);
  }
  if (isWrite(route.method)) {
    for (const body of BODIES) await send(`body: ${body.label}`, realAddress(), body);
  } else {
    for (const [label, query] of QUERIES) await send(`query: ${label}`, realAddress() + query);
  }
  return failures;
}
