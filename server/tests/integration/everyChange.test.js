// Every change route (each PATCH and PUT the app serves) refuses a change that names nothing
// (26 Dec 2026, after the junk sweep): an empty object, a list or only unknown keys gets a 4xx,
// never a 2xx that changed nothing, or worse, took the junk as "clear it all". junkInput.test.js
// sends junk ids, which stop at the 404; this one uses real ids for everything, so the junk
// reaches each route's own reading of its body. The routes come off the app (tests/routeList.js):
// a new change route needs a real id for its address here, or this fails.
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { anon, cleanUp, data, defaultMapOf, prisma, signUp, uploadPhoto } from './helpers.js';

const { default: app } = await import('../../src/server.js');
const { routesOf } = await import('../routeList.js');

// The promo code and the offer are the admins', not the account's: they go by hand (other
// files count the live offers)
afterAll(async () => {
  await prisma.affiliateOffer.deleteMany({ where: { key: { startsWith: 'it-every-' } } });
  await prisma.promoCode.deleteMany({ where: { code: { startsWith: 'it-every-', mode: 'insensitive' } } });
  await cleanUp();
});

// Changes the address says all of, with nothing to read from the body: junk there is no change
// to refuse. Each with its reason; these aren't sent junk (some would end the account's grant).
const ACTIONS = {
  'PATCH /api/users/admin/deactivate-user/:userId': 'switches the account off',
  'PATCH /api/users/admin/reactivate-user/:userId': 'switches the account back on',
  'PATCH /api/users/admin/end-plan-grant/:grantId': 'ends the grant now',
  'PUT /api/maps/:mapId/landmarks/:landmarkId/been': 'ticks the landmark "been here"; reads no body',
  'PUT /api/maps/:mapId/capitals/:capitalKey/been': 'ticks the capital "been here"; reads no body',
  'PUT /api/maps/:mapId/one-shots/:itemKey': 'ticks the one-shot; its details are all optional, and those left out stay',
};

const JUNK = [{}, [], { nope: 1, alsoNope: 'x' }];

// The text each change takes (with what else it needs to be read at all): sent an object, a
// list or true/false, it is refused, never read as "no text" (sanitizeText's null), which on a
// change would wipe what was written. A route with new text goes on here too.
const TEXT_FIELDS = {
  'PATCH /api/maps/:mapId': { fields: ['name'] },
  'PATCH /api/maps/:mapId/travellers/:travellerId': { fields: ['name', 'lastName'] },
  'PATCH /api/maps/:mapId/pets/:petId': { fields: ['name', 'breed'] },
  'PUT /api/maps/:mapId/visits/:countryCode': { fields: ['notes'], base: { status: 'VISITED' } },
  'PATCH /api/trips/:tripId': { fields: ['title', 'description'] },
  'PATCH /api/trips/:tripId/stops/:stopId': { fields: ['placeName', 'notes'] },
  'PATCH /api/photos/:photoId': { fields: ['caption'] },
  'PATCH /api/maps/:mapId/bucket-list/:itemId': { fields: ['title', 'notes'] },
  'PUT /api/maps/:mapId/one-shots/:itemKey': { fields: ['notes'] },
  'PATCH /api/pins/:pinId': { fields: ['name', 'notes'] },
  'PATCH /api/pins/:pinId/visits/:visitId': { fields: ['notes'] },
  'PATCH /api/moments/:momentId': { fields: ['title', 'text', 'placeName'] },
  'PATCH /api/goals/:goalId': { fields: ['title'] },
  'PATCH /api/challenges/:challengeId': { fields: ['title'] },
  'PATCH /api/vs/:groupId': { fields: ['title'] },
  'PATCH /api/photo-shows/:showId': { fields: ['title'] },
  'PATCH /api/guess/:code/plays/:playId': { fields: ['name'] },
  'PATCH /api/users/admin/promo-codes/:promoCodeId': { fields: ['label'] },
  'PATCH /api/users/admin/offers/:offerId': { fields: ['partner', 'title', 'blurb'] },
};
const changeRoutes = routesOf(app).routes.filter((r) => r.method === 'PATCH' || r.method === 'PUT');

// The first object in a reply's data that has an id: { trip }, { item }, { pin }…
const idOf = (res) => Object.values(data(res) ?? {}).find((value) => value && typeof value === 'object' && value.id)?.id;

describe('every change route', () => {
  let owner;
  let other;
  const real = {};

  beforeAll(async () => {
    owner = await signUp('EveryChange');
    other = await signUp('EveryChangeOther');
    // An admin, so the admin routes read their bodies too
    await prisma.user.update({ where: { id: owner.user.id }, data: { role: 'ADMIN' } });
    const agent = owner.agent;
    const map = await defaultMapOf(agent);
    real.mapId = map.id;
    real.tripId = idOf(await agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Lisbon' }));
    const photos = [];
    for (const countryCode of ['PT', 'FR', 'JP']) {
      photos.push(data(await uploadPhoto(agent, map.id, { countryCode, tripId: real.tripId })).photo.id);
    }
    real.photoId = photos[0];
    // A solo map has its one traveller already
    real.travellerId = (await prisma.traveller.findFirst({ where: { mapId: map.id } }))?.id;
    real.petId = idOf(await agent.post(`/api/maps/${map.id}/pets`).send({ name: 'Rex', animal: 'DOG' }));
    real.itemId = idOf(await agent.post(`/api/maps/${map.id}/bucket-list`).send({ title: 'See the pyramids' }));
    await agent.post(`/api/trips/${real.tripId}/stops`).send({ countryCode: 'PT' });
    real.stopId = (await prisma.tripStop.findFirst({ where: { tripId: real.tripId } }))?.id;
    real.pinId = idOf(
      await agent
        .post(`/api/maps/${map.id}/pins`)
        .send({ name: 'Our spot', countryCode: 'GR', latitude: 35.37, longitude: 24.47, visit: { visitedOn: '2023-08' } }),
    );
    real.visitId = (await prisma.mapPinVisit.findFirst({ where: { pinId: real.pinId } }))?.id;
    real.momentId = idOf(await agent.post(`/api/maps/${map.id}/moments`).send({ kind: 'SAW_OR_DID', title: 'Fado night', countryCode: 'PT' }));
    real.goalId = idOf(await agent.post(`/api/maps/${map.id}/goals`).send({ kind: 'COUNTRY_COUNT', target: 3, title: 'Three' }));
    real.challengeId = idOf(await agent.post('/api/challenges').send({ title: 'Most landmarks', measure: 'LANDMARKS', allTime: true, mapId: map.id }));
    real.groupId = idOf(await agent.post('/api/vs').send({ title: 'The Gang', mapId: map.id }));
    real.showId = idOf(await agent.post(`/api/maps/${map.id}/photo-shows`).send({ title: 'Lisbon', photoIds: [real.photoId] }));
    const game = data(await agent.post(`/api/maps/${map.id}/guess-games`).send({ title: 'Where?', photoIds: photos })).game;
    real.guessCode = game?.code;
    real.playId = data(await anon().post(`/api/guess/${game?.code}/plays`))?.playId;
    real.landmarkId = data(await agent.get('/api/landmarks?country=MT')).landmarks[0]?.id;
    // Someone on the map and the trip, for the member routes
    await prisma.mapMember.create({ data: { mapId: map.id, userId: other.user.id, role: 'VIEWER' } });
    await prisma.tripMember.create({ data: { tripId: real.tripId, userId: other.user.id, role: 'VIEWER' } });
    real.memberId = other.user.id;
    real.feedbackId = idOf(await agent.post('/api/feedback').send({ kind: 'IDEA', details: 'Hello there' }));
    real.promoCodeId = idOf(
      await agent.post('/api/users/admin/promo-codes').send({ code: `it-every-${Date.now() % 100000}`, label: 'Every change', maxUses: 2 }),
    );
    real.offerId = idOf(
      await agent.post('/api/users/admin/offers').send({
        key: `it-every-${Date.now() % 100000}`,
        partner: 'Example Tours',
        kind: 'TOUR',
        title: 'Tours in Peru',
        countryCode: 'PE',
        placements: ['TRAVEL_DESK'],
        url: 'https://www.example.com/peru',
        // Never live, so no list of live offers counts it
        active: false,
      }),
    );
    real.eventId = (await prisma.appEvent.findFirst({ select: { id: true } }))?.id;
  });

  // The real value for each part of an address
  const valueFor = (route, name) => {
    const resource = route.path.split('/')[2];
    if (name === 'id') return resource === 'trips' ? real.tripId : real.mapId;
    if (name === 'code') return resource === 'guess' ? real.guessCode : 'US-CA';
    if (name === 'userId') return real.memberId;
    return {
      mapId: real.mapId,
      tripId: real.tripId,
      photoId: real.photoId,
      travellerId: real.travellerId,
      petId: real.petId,
      itemId: real.itemId,
      stopId: real.stopId,
      pinId: real.pinId,
      visitId: real.visitId,
      momentId: real.momentId,
      goalId: real.goalId,
      challengeId: real.challengeId,
      groupId: real.groupId,
      showId: real.showId,
      playId: real.playId,
      landmarkId: real.landmarkId,
      capitalKey: 'Q90',
      itemKey: 'lion',
      countryCode: 'PT',
      feedbackId: real.feedbackId,
      promoCodeId: real.promoCodeId,
      offerId: real.offerId,
      eventId: real.eventId,
    }[name];
  };

  it('has a real id for every part of every change route’s address', () => {
    const missing = [];
    for (const route of changeRoutes) {
      if (ACTIONS[route.key]) continue;
      for (const [, name] of route.path.matchAll(/:(\w+)/g)) if (!valueFor(route, name)) missing.push(`${route.key} :${name}`);
    }
    expect(missing).toEqual([]);
  });

  it('refuses junk with a 4xx on every change route', async () => {
    const taken = [];
    for (const route of changeRoutes) {
      if (ACTIONS[route.key]) continue;
      const url = route.path.replace(/:(\w+)/g, (_, name) => encodeURIComponent(valueFor(route, name)));
      for (const body of JUNK) {
        // Some routes are for a visitor (a guess game's play), the rest for the signed-in owner
        const agent = route.path.startsWith('/api/guess/') ? anon() : owner.agent;
        const res = await agent[route.method.toLowerCase()](url).send(body);
        if (res.status < 400 || res.status >= 500) taken.push(`${route.key} ${JSON.stringify(body)} → ${res.status}`);
      }
    }
    expect(taken).toEqual([]);
  }, 180_000);

  it('refuses an object, a list or true as any text, so the words there are never wiped', async () => {
    const taken = [];
    for (const [key, { fields, base = {} }] of Object.entries(TEXT_FIELDS)) {
      const route = changeRoutes.find((r) => r.key === key);
      const url = route.path.replace(/:(\w+)/g, (_, name) => encodeURIComponent(valueFor(route, name)));
      const agent = route.path.startsWith('/api/guess/') ? anon() : owner.agent;
      for (const field of fields) {
        for (const value of [{ a: 1 }, ['x'], true]) {
          const res = await agent[route.method.toLowerCase()](url).send({ ...base, [field]: value });
          if (res.status < 400 || res.status >= 500) taken.push(`${key} ${field}=${JSON.stringify(value)} → ${res.status}`);
        }
      }
    }
    expect(taken).toEqual([]);
  }, 120_000);

  it('lists only actions and text fields of routes that exist', () => {
    const keys = new Set(changeRoutes.map((r) => r.key));
    expect([...Object.keys(ACTIONS), ...Object.keys(TEXT_FIELDS)].filter((key) => !keys.has(key))).toEqual([]);
  });
});
