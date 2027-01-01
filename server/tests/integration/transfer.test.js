// Transferring a map (docs/API.md, "Transferring a map"): the owner's transfer to
// someone on the map, the admin's to any active account, and the 60-day grace for a
// new owner with no free map slot.
import { afterAll, describe, expect, it, vi } from 'vitest';
import { cleanUp, data, defaultMapOf, givePlan, prisma, signUp, uploadPhoto } from './helpers.js';

afterAll(cleanUp);

const DAY = 24 * 60 * 60 * 1000;
const NEW_MAP = { name: 'Family map', groupType: 'FAMILY', travellers: [{ name: 'Dad' }, { name: 'Mum' }] };

describe('the owner transfers a map', () => {
  it('hands a map to someone on it, staying as an editor; with no free slot it gets 60 days', async () => {
    const dad = await signUp('Dad');
    const mum = await signUp('Mum');
    await givePlan(dad.user.id, { plan: 'REGULAR', extraMaps: 1 });
    const family = data(await dad.agent.post('/api/maps').send(NEW_MAP)).map;
    await dad.agent.post(`/api/maps/${family.id}/members`).send({ email: mum.email, role: 'EDITOR' });
    await dad.agent.put(`/api/maps/${family.id}/visits/FR`).send({ status: 'VISITED' });
    // Mum already has her 3 free maps, so there's no room for it
    for (let i = 0; i < 2; i++) await mum.agent.post('/api/maps').send(NEW_MAP);

    const before = Date.now();
    const res = await dad.agent.post(`/api/maps/${family.id}/transfer`).send({ userId: mum.user.id });
    expect(res.status).toBe(200);
    // Dad stays as an editor (the default), and sees the map as one
    expect(data(res).map).toMatchObject({ id: family.id, role: 'EDITOR' });

    const row = await prisma.travelMap.findUnique({ where: { id: family.id }, include: { members: true } });
    expect(row).toMatchObject({ ownerId: mum.user.id, isDefault: false, defaultForOwnerId: null });
    expect(row.members.map((m) => [m.userId, m.role])).toEqual([[dad.user.id, 'EDITOR']]);
    // Mum (Economy, her three free maps in use) gets 60 days before it needs paying for
    expect(row.graceUntil.getTime()).toBeGreaterThanOrEqual(before + 60 * DAY - 1000);
    expect(row.graceUntil.getTime()).toBeLessThanOrEqual(Date.now() + 60 * DAY);

    // It now has Mum's plan, and is active through its grace
    const view = data(await mum.agent.get(`/api/maps/${family.id}`)).map;
    expect(view).toMatchObject({ role: 'OWNER', locked: false, plan: { id: 'FREE' }, uploadRules: { keepsOriginals: false } });
    expect(view.graceUntil).toBeTruthy();
    expect((await uploadPhoto(mum.agent, family.id, { countryCode: 'FR' })).status).toBe(201);
    const mumsList = data(await mum.agent.get('/api/maps')).maps;
    expect(mumsList.find((m) => m.id === family.id)).toMatchObject({ role: 'OWNER', isDefault: false, locked: false });
    expect(mumsList.filter((m) => m.isDefault)).toHaveLength(1);

    // Once the grace ends, it's locked until paid for; nothing is lost
    await prisma.travelMap.update({ where: { id: family.id }, data: { graceUntil: new Date(Date.now() - DAY) } });
    expect(data(await mum.agent.get(`/api/maps/${family.id}`)).map.locked).toBe(true);
    expect((await mum.agent.post(`/api/maps/${family.id}/photos/presign`).send({ files: [] })).status).toBe(403);
    await givePlan(mum.user.id, { extraMaps: 1 });
    expect(data(await mum.agent.get(`/api/maps/${family.id}`)).map.locked).toBe(false);

    // Dad is an editor now: he can't transfer or manage it
    expect((await dad.agent.post(`/api/maps/${family.id}/transfer`).send({ userId: dad.user.id })).status).toBe(403);
  });

  // The bug hunt (1 Jan 2027): the old owner's choice stayed with the map, so once its grace was
  // over it took a place on the new owner's plan and one of their own maps locked instead
  it('drops the old owner’s choice to keep it on their plan: after the grace it waits behind the new owner’s own maps', async () => {
    const sam = await signUp('Sam');
    const alex = await signUp('Alex');
    await givePlan(sam.user.id, { plan: 'REGULAR', extraMaps: 1 });
    const family = data(await sam.agent.post('/api/maps').send(NEW_MAP)).map;
    expect(data(await sam.agent.post(`/api/maps/${family.id}/upgrade`)).map.upgraded).toBe(true);
    await sam.agent.post(`/api/maps/${family.id}/members`).send({ email: alex.email, role: 'EDITOR' });
    // Alex's three free maps are all in use
    for (let i = 0; i < 2; i++) expect((await alex.agent.post('/api/maps').send(NEW_MAP)).status).toBe(201);

    expect((await sam.agent.post(`/api/maps/${family.id}/transfer`).send({ userId: alex.user.id })).status).toBe(200);
    expect(await prisma.travelMap.findUnique({ where: { id: family.id }, select: { upgradedAt: true } })).toEqual({ upgradedAt: null });
    expect(data(await alex.agent.get(`/api/maps/${family.id}`)).map).toMatchObject({ upgraded: false, locked: false });

    // The grace over, the map handed over is the one that locks, never one of Alex's own
    await prisma.travelMap.update({ where: { id: family.id }, data: { graceUntil: new Date(Date.now() - DAY) } });
    const alexsMaps = data(await alex.agent.get('/api/maps')).maps.filter((m) => m.role === 'OWNER');
    expect(alexsMaps.find((m) => m.id === family.id).locked).toBe(true);
    expect(alexsMaps.filter((m) => m.id !== family.id).map((m) => m.locked)).toEqual([false, false, false]);
  });

  it('no grace when the new owner has a free slot; leaving the map, or the default map, works too', async () => {
    const owner = await signUp('Giver');
    const taker = await signUp('Taker');
    await givePlan(taker.user.id, { extraMaps: 1 });
    const home = await defaultMapOf(owner.agent);
    await owner.agent.post(`/api/maps/${home.id}/members`).send({ email: taker.email, role: 'VIEWER' });

    const res = await owner.agent.post(`/api/maps/${home.id}/transfer`).send({ userId: taker.user.id, stayAsEditor: false });
    expect(res.status).toBe(200);
    expect(data(res).map).toEqual({ id: home.id, name: home.name, role: null });
    const row = await prisma.travelMap.findUnique({ where: { id: home.id }, include: { members: true } });
    expect(row).toMatchObject({ ownerId: taker.user.id, isDefault: false, graceUntil: null, members: [] });
    expect((await owner.agent.get(`/api/maps/${home.id}`)).status).toBe(404);

    // The giver handed over their default map: they have a new one at once
    const giversMaps = await prisma.travelMap.findMany({ where: { ownerId: owner.user.id } });
    expect(giversMaps).toEqual([expect.objectContaining({ isDefault: true, name: 'My map' })]);
  });

  it('only to someone on the map, with an active account and a verified address', async () => {
    const owner = await signUp('Picky');
    const outsider = await signUp('Outsider');
    const unverified = await signUp('Unverified', { verified: false });
    const map = await defaultMapOf(owner.agent);
    // Added while verified, then unverified (an email change)
    await prisma.user.update({ where: { id: unverified.user.id }, data: { emailVerified: true } });
    await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: unverified.email, role: 'EDITOR' });
    await prisma.user.update({ where: { id: unverified.user.id }, data: { emailVerified: false } });

    const to = (body) => owner.agent.post(`/api/maps/${map.id}/transfer`).send(body);
    expect((await to({ userId: outsider.user.id })).body.message).toBe('Only someone already on this map can become its owner. Add them first.');
    expect((await to({ userId: unverified.user.id })).body.message).toBe('The new owner needs an active account with a verified email address.');
    expect((await to({ userId: owner.user.id })).status).toBe(400);
    expect((await to({})).status).toBe(400);
    expect((await to({ userId: unverified.user.id, stayAsEditor: 'yes' })).status).toBe(400);
    expect((await prisma.travelMap.findUnique({ where: { id: map.id } })).ownerId).toBe(owner.user.id);
    // Someone with no role on the map can't even see it
    expect((await outsider.agent.post(`/api/maps/${map.id}/transfer`).send({ userId: outsider.user.id })).status).toBe(404);
    // And an unverified owner can't transfer
    const unverifiedMap = await defaultMapOf(unverified.agent);
    expect((await unverified.agent.post(`/api/maps/${unverifiedMap.id}/transfer`).send({ userId: owner.user.id })).status).toBe(403);
  });
});

// The browser test run's findings 41 and 42 (2 Jan 2027): handing the main map over made a blank
// "My map" beside the owner's other maps, which took one of the 3 free slots, so the map handed
// back was a 4th with a grace period; and a map on its owner's plan (the main one, one with room)
// was still said to need paying for. A map's grace date is its record, once per map, whoever
// holds it: it's only shown while the grace is what keeps the map on the plan
describe('the main map handed over and back', () => {
  const ownMaps = (userId) =>
    prisma.travelMap.findMany({ where: { ownerId: userId }, select: { id: true, name: true, isDefault: true, graceUntil: true }, orderBy: { createdAt: 'asc' } });

  // Set by hand, so a fresh 60 days would show
  const setGrace = (mapId, daysLeft) => prisma.travelMap.update({ where: { id: mapId }, data: { graceUntil: new Date(Date.now() + daysLeft * DAY) } });
  const graceOf = async (mapId) => (await prisma.travelMap.findUnique({ where: { id: mapId }, select: { graceUntil: true } })).graceUntil;
  const shownGrace = async (agent, mapId) => data(await agent.get(`/api/maps/${mapId}`)).map.graceUntil;
  const fill = async (agent, n = 2) => {
    for (let i = 0; i < n; i++) expect((await agent.post('/api/maps').send(NEW_MAP)).status).toBe(201);
  };
  const handOver = async (from, mapId, to) => {
    await from.agent.post(`/api/maps/${mapId}/members`).send({ email: to.email, role: 'EDITOR' });
    expect((await from.agent.post(`/api/maps/${mapId}/transfer`).send({ userId: to.user.id })).status).toBe(200);
  };

  it('makes the oldest of the owner’s other maps the main one, and the map comes back with no grace', async () => {
    const riley = await signUp('Riley');
    const sam = await signUp('Sam');
    const home = await defaultMapOf(riley.agent);
    const work = data(await riley.agent.post('/api/maps').send({ ...NEW_MAP, name: 'Work trips' })).map;
    const dream = data(await riley.agent.post('/api/maps').send({ ...NEW_MAP, name: 'Dream trips' })).map;
    await riley.agent.post(`/api/maps/${home.id}/members`).send({ email: sam.email, role: 'EDITOR' });
    // Sam has no free slot, so the map gets a grace period while it's Sam's
    await fill(sam.agent);

    expect((await riley.agent.post(`/api/maps/${home.id}/transfer`).send({ userId: sam.user.id })).status).toBe(200);
    // No blank map: "Work trips" is Riley's main map now, with room for one more
    expect(await ownMaps(riley.user.id)).toEqual([
      { id: work.id, name: 'Work trips', isDefault: true, graceUntil: null },
      { id: dream.id, name: 'Dream trips', isDefault: false, graceUntil: null },
    ]);
    expect(await prisma.travelMap.findUnique({ where: { id: home.id }, select: { ownerId: true, isDefault: true } })).toEqual({ ownerId: sam.user.id, isDefault: false });
    const samsGrace = await graceOf(home.id);
    expect(samsGrace).toBeTruthy();
    expect(await shownGrace(sam.agent, home.id)).toBe(samsGrace.toISOString());
    const rileysList = data(await riley.agent.get('/api/maps')).maps.filter((m) => m.role === 'OWNER');
    expect(rileysList.map((m) => [m.id, m.isDefault])).toEqual([[work.id, true], [dream.id, false]]);

    // Sam hands it back: it fits in Riley's 3 free maps, so no grace is shown or told of; the
    // date stays on the map as its record
    const res = await sam.agent.post(`/api/maps/${home.id}/transfer`).send({ userId: riley.user.id });
    expect(res.status).toBe(200);
    expect(await prisma.travelMap.findUnique({ where: { id: home.id } })).toMatchObject({ ownerId: riley.user.id, isDefault: false, graceUntil: samsGrace });
    const view = data(await riley.agent.get(`/api/maps/${home.id}`)).map;
    expect(view).toMatchObject({ role: 'OWNER', locked: false, tier: 'PLAN', graceUntil: null });
    const after = data(await riley.agent.get('/api/maps')).maps.filter((m) => m.role === 'OWNER');
    expect(after).toHaveLength(3);
    expect(after.filter((m) => m.isDefault).map((m) => m.id)).toEqual([work.id]);
    expect(after.map((m) => [m.locked, m.graceUntil])).toEqual([[false, null], [false, null], [false, null]]);
    // Logged with no grace
    await vi.waitFor(async () => {
      const event = await prisma.appEvent.findFirst({ where: { action: 'Transfer Success', targetId: riley.user.id }, orderBy: { createdAt: 'desc' } });
      expect(event.message).toMatch(/grace=false/);
    });

    // Making it the main map again is the owner's choice, and shows no grace
    expect(data(await riley.agent.post(`/api/maps/${home.id}/main`)).map).toMatchObject({ id: home.id, isDefault: true, graceUntil: null });
  });

  // Once per map (17 Nov 2026, the audit), through an owner with room too
  it('passed through an owner with room and back, a map gets no fresh 60 days', async () => {
    const origin = await signUp('BounceOrigin');
    const full = await signUp('BounceFull');
    const roomy = await signUp('BounceRoomy');
    const bounced = data(await origin.agent.post('/api/maps').send(NEW_MAP)).map;
    await fill(full.agent);
    await handOver(origin, bounced.id, full);
    // Its grace with the full account, set to 5 days left
    await setGrace(bounced.id, 5);
    const date = await graceOf(bounced.id);

    // To an account with room: no grace shown there, the date kept
    await handOver(full, bounced.id, roomy);
    expect(await graceOf(bounced.id)).toEqual(date);
    expect(await shownGrace(roomy.agent, bounced.id)).toBeNull();
    // And back to the full one: the same 5 days, not 60 new ones
    await handOver(roomy, bounced.id, full);
    expect(await graceOf(bounced.id)).toEqual(date);
    expect(await shownGrace(full.agent, bounced.id)).toBe(date.toISOString());

    // Once the date has passed, the bounce gives nothing: locked at once at the full account
    await setGrace(bounced.id, -1);
    await handOver(full, bounced.id, roomy);
    expect(data(await roomy.agent.get(`/api/maps/${bounced.id}`)).map).toMatchObject({ locked: false, graceUntil: null });
    await handOver(roomy, bounced.id, full);
    expect(data(await full.agent.get(`/api/maps/${bounced.id}`)).map).toMatchObject({ locked: true, graceUntil: null });
  });

  it('a map in grace whose slot frees up is no longer said to need paying for', async () => {
    const giver = await signUp('FreeGiver');
    const taker = await signUp('FreeTaker');
    const family = data(await giver.agent.post('/api/maps').send(NEW_MAP)).map;
    const spare = data(await taker.agent.post('/api/maps').send(NEW_MAP)).map;
    await fill(taker.agent, 1);
    await handOver(giver, family.id, taker);
    const date = await graceOf(family.id);
    expect(await shownGrace(taker.agent, family.id)).toBe(date.toISOString());

    // One of the taker's maps goes in the bin: the map has a slot now
    expect((await taker.agent.delete(`/api/maps/${spare.id}`)).status).toBe(200);
    expect(data(await taker.agent.get(`/api/maps/${family.id}`)).map).toMatchObject({ locked: false, tier: 'PLAN', graceUntil: null });
    expect(data(await taker.agent.get('/api/maps')).maps.find((m) => m.id === family.id)).toMatchObject({ locked: false, graceUntil: null });
    // Its date stays on it
    expect(await graceOf(family.id)).toEqual(date);
  });

  it('makes a new "My map" only when the owner has no other live map (one in the bin doesn’t count)', async () => {
    const giver = await signUp('BinGiver');
    const taker = await signUp('BinTaker');
    const home = await defaultMapOf(giver.agent);
    const binned = data(await giver.agent.post('/api/maps').send(NEW_MAP)).map;
    expect((await giver.agent.delete(`/api/maps/${binned.id}`)).status).toBe(200);
    await giver.agent.post(`/api/maps/${home.id}/members`).send({ email: taker.email, role: 'EDITOR' });

    expect((await giver.agent.post(`/api/maps/${home.id}/transfer`).send({ userId: taker.user.id })).status).toBe(200);
    const maps = await prisma.travelMap.findMany({ where: { ownerId: giver.user.id }, select: { id: true, name: true, isDefault: true, deletedAt: true } });
    expect(maps.find((m) => m.id === binned.id)).toMatchObject({ isDefault: false, deletedAt: expect.any(Date) });
    expect(maps.filter((m) => m.isDefault)).toEqual([expect.objectContaining({ name: 'My map', deletedAt: null })]);
  });

  it('picks one map between requests at once', async () => {
    const racer = await signUp('MainRacer');
    const home = await defaultMapOf(racer.agent);
    const first = data(await racer.agent.post('/api/maps').send(NEW_MAP)).map;
    await racer.agent.post('/api/maps').send(NEW_MAP);
    // As if the main map had just gone
    await prisma.travelMap.delete({ where: { id: home.id } });

    const lists = await Promise.all([racer.agent.get('/api/maps'), racer.agent.get('/api/maps'), racer.agent.get('/api/maps')]);
    for (const res of lists) expect(res.status).toBe(200);
    const defaults = await prisma.travelMap.findMany({ where: { ownerId: racer.user.id, isDefault: true }, select: { id: true } });
    expect(defaults).toEqual([{ id: first.id }]);
    expect(await prisma.travelMap.count({ where: { ownerId: racer.user.id } })).toBe(2);
  });

  it('a map made the main one shows no grace, and keeps its date for a later hand-over', async () => {
    const giver = await signUp('GraceGiver');
    const taker = await signUp('GraceTaker');
    const next = await signUp('GraceNext');
    const family = data(await giver.agent.post('/api/maps').send(NEW_MAP)).map;
    // The taker's 3 free maps are in use: 60 days' grace
    await fill(taker.agent);
    await handOver(giver, family.id, taker);
    expect(await shownGrace(taker.agent, family.id)).toBeTruthy();
    await setGrace(family.id, 5);
    const date = await graceOf(family.id);

    const main = await taker.agent.post(`/api/maps/${family.id}/main`);
    expect(main.status).toBe(200);
    expect(data(main).map).toMatchObject({ id: family.id, isDefault: true, locked: false, graceUntil: null });
    const listed = data(await taker.agent.get('/api/maps')).maps.find((m) => m.id === family.id);
    expect(listed).toMatchObject({ isDefault: true, graceUntil: null });
    expect(await prisma.travelMap.findUnique({ where: { id: family.id }, select: { isDefault: true, graceUntil: true } })).toEqual({ isDefault: true, graceUntil: date });

    // Handed on to someone with no free slot: the 5 days it had, not 60 new ones
    await fill(next.agent);
    await handOver(taker, family.id, next);
    expect(await prisma.travelMap.findUnique({ where: { id: family.id }, select: { ownerId: true, isDefault: true, graceUntil: true } })).toEqual({
      ownerId: next.user.id,
      isDefault: false,
      graceUntil: date,
    });
    expect(await shownGrace(next.agent, family.id)).toBe(date.toISOString());
    // The taker's oldest other map became their main map
    expect(await prisma.travelMap.count({ where: { ownerId: taker.user.id, isDefault: true } })).toBe(1);
    expect(await prisma.travelMap.count({ where: { ownerId: taker.user.id } })).toBe(3);
  });
});

describe('an admin transfers a map', () => {
  it('moves a map to any active account by address, with the same effects', async () => {
    const admin = await signUp('MapAdmin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
    const gone = await signUp('LostEmail');
    const heir = await signUp('Heir');
    // The heir already has their 3 free maps
    for (let i = 0; i < 2; i++) await heir.agent.post('/api/maps').send(NEW_MAP);
    const unverified = await signUp('Unverified', { verified: false });
    const map = await defaultMapOf(gone.agent);
    await gone.agent.put(`/api/maps/${map.id}/visits/IT`).send({ status: 'LIVED' });

    const move = (body) => admin.agent.post('/api/users/admin/transfer-map').send(body);
    // Not for ordinary users
    expect((await gone.agent.post('/api/users/admin/transfer-map').send({ mapId: map.id, toEmail: heir.email })).status).toBe(403);
    expect((await move({ mapId: map.id, toEmail: 'nobody@example.test' })).status).toBe(400);
    expect((await move({ mapId: map.id, toEmail: gone.email })).status).toBe(400);
    expect((await move({ mapId: '00000000-0000-4000-8000-000000000000', toEmail: heir.email })).status).toBe(404);
    // The admin rules (19 Nov 2026, the audit): never to an unverified account or the admin's
    // own, and a staff member's map (a developer's, and since 31 Dec 2026 another admin's) only
    // by a developer
    expect((await move({ mapId: map.id, toEmail: unverified.email })).status).toBe(400);
    expect((await move({ mapId: map.id, toEmail: admin.email })).status).toBe(403);
    await prisma.user.update({ where: { id: gone.user.id }, data: { role: 'DEVELOPER' } });
    expect((await move({ mapId: map.id, toEmail: heir.email })).status).toBe(403);
    await prisma.user.update({ where: { id: gone.user.id }, data: { role: 'ADMIN' } });
    const adminsMap = await move({ mapId: map.id, toEmail: heir.email });
    expect(adminsMap.status).toBe(403);
    expect(adminsMap.body.message).toBe('Only a developer can manage admin accounts.');
    await prisma.user.update({ where: { id: gone.user.id }, data: { role: 'USER' } });
    expect((await prisma.travelMap.findUniqueOrThrow({ where: { id: map.id } })).ownerId).toBe(gone.user.id);

    const res = await move({ mapId: map.id, toEmail: heir.email.toUpperCase(), keepOldOwnerAsEditor: true });
    expect(res.status).toBe(200);
    expect(data(res).map).toMatchObject({ id: map.id, ownerId: heir.user.id, previousOwnerId: gone.user.id });
    // The heir had no free slot: 60 days' grace
    expect(data(res).map.graceUntil).toBeTruthy();
    const row = await prisma.travelMap.findUnique({ where: { id: map.id }, include: { members: true, visits: true } });
    expect(row).toMatchObject({ ownerId: heir.user.id, isDefault: false });
    expect(row.members.map((m) => [m.userId, m.role])).toEqual([[gone.user.id, 'EDITOR']]);
    expect(row.visits.map((v) => v.countryCode)).toEqual(['IT']);
    // The old owner has a new default map
    expect(await prisma.travelMap.count({ where: { ownerId: gone.user.id, isDefault: true } })).toBe(1);

    // Logged without any address
    const event = await vi.waitFor(async () => {
      const row = await prisma.appEvent.findFirst({ where: { action: 'Admin Transfer Success', targetId: heir.user.id } });
      expect(row).toMatchObject({ actorId: admin.user.id });
      return row;
    });
    expect(event.message).not.toMatch(/@/);

    // A deactivated account can't receive one
    await prisma.user.update({ where: { id: heir.user.id }, data: { isActive: false } });
    expect((await move({ mapId: map.id, toEmail: gone.email })).status).toBe(200);
    expect((await move({ mapId: map.id, toEmail: heir.email })).status).toBe(400);
  });
});
