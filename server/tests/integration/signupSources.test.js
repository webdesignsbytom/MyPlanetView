// Where sign-ups come from (docs/API.md "Where sign-ups come from"; 10 Dec 2026, job 3): the
// sign-up's `signupSource` kept on the profile, the admin's counts by source and step, and the
// owner's free month that a share link carries for anyone signed out.
import request from 'supertest';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import app from '../../src/server.js';
import { ORIGIN, PASSWORD, anon, cleanUp, data, defaultMapOf, givePlan, prisma, signUp, testEmail, trackUser } from './helpers.js';

afterAll(cleanUp);

// A campaign tag of this run's own, so other tests' accounts never count in it
const TAG = `it-${Date.now().toString(36)}${Math.random().toString(36).slice(2, 6)}`;

/** A sign-up as the sign-up page sends it, with `signupSource`. */
async function signUpFrom(label, signupSource, { verified = true } = {}) {
  const email = testEmail(label);
  const agent = request.agent(app).set('Origin', ORIGIN);
  const res = await agent.post('/api/auth/sign-up/email').send({ agreedToTerms: true, email, password: PASSWORD, name: label, signupSource });
  expect(res.status).toBe(200);
  const user = await prisma.user.update({ where: { email }, data: { emailVerified: verified } });
  trackUser(user.id);
  return { agent, user, email };
}

const sourceOf = async (userId) => (await prisma.profile.findUnique({ where: { userId }, select: { signupSource: true } }))?.signupSource ?? null;

describe('the sign-up’s source', () => {
  it('is kept on the new account, cleaned', async () => {
    const fromMap = await signUpFrom('Source Map', 'shared-map');
    expect(await sourceOf(fromMap.user.id)).toBe('shared-map');
    const tagged = await signUpFrom('Source Tag', '  Creator ');
    expect(await sourceOf(tagged.user.id)).toBe('creator');
  });

  it('is left off for anything else, and never refuses the sign-up', async () => {
    const odd = await signUpFrom('Source Odd', 'https://example.com/?x=1');
    expect(await sourceOf(odd.user.id)).toBeNull();
    const none = await signUpFrom('Source None', undefined);
    expect(await sourceOf(none.user.id)).toBeNull();
  });

  it('can’t be changed afterwards through the account', async () => {
    const someone = await signUpFrom('Source Fixed', 'google');
    await someone.agent.post('/api/auth/update-user').send({ signupSource: 'creator' });
    expect(await sourceOf(someone.user.id)).toBe('google');
  });
});

describe('the admin’s sign-ups by source', () => {
  let admin;
  const sourcesFor = async () => data(await admin.agent.get('/api/users/admin/sign-up-sources')).signupSources;
  const entryOf = (view) => view.sources.find((s) => s.source === TAG);

  beforeAll(async () => {
    admin = await signUp('Sources Admin');
    await prisma.user.update({ where: { id: admin.user.id }, data: { role: 'ADMIN' } });
  });

  it('is for admins only', async () => {
    const someone = await signUp('Sources Nobody');
    expect((await someone.agent.get('/api/users/admin/sign-up-sources')).status).toBe(403);
    expect((await anon().get('/api/users/admin/sign-up-sources')).status).toBe(401);
  });

  it('counts each source’s accounts at every step', async () => {
    const [first, second, third] = await Promise.all([
      signUpFrom('Funnel One', TAG),
      signUpFrom('Funnel Two', TAG),
      signUpFrom('Funnel Three', TAG, { verified: false }),
    ]);
    expect(entryOf(await sourcesFor())).toMatchObject({
      recent: { signedUp: 3, verified: 2, markedCountry: 0, addedPhoto: 0, shared: 0, trial: 0, paying: 0 },
      allTime: { signedUp: 3, verified: 2 },
    });

    // A birthplace marks a visit by itself: it isn't a country marked
    const firstMap = await defaultMapOf(first.agent);
    const me = data(await first.agent.get(`/api/maps/${firstMap.id}`)).map.travellers[0];
    expect((await first.agent.patch(`/api/maps/${firstMap.id}/travellers/${me.id}`).send({ birthCountryCode: 'IE' })).status).toBe(200);
    expect(entryOf(await sourcesFor()).recent.markedCountry).toBe(0);
    expect((await first.agent.put(`/api/maps/${firstMap.id}/visits/FR`).send({ status: 'VISITED' })).status).toBe(200);

    // Sharing: a link on
    expect((await first.agent.patch(`/api/maps/${firstMap.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);

    // A trial tried, and paying
    await prisma.planTrial.create({ data: { userId: second.user.id, plan: 'REGULAR', startedAt: new Date(), endsAt: new Date(Date.now() + 30 * 86_400_000) } });
    await givePlan(second.user.id, { plan: 'REGULAR', status: 'active' });
    await givePlan(third.user.id, { plan: 'REGULAR', status: 'canceled' });

    const view = await sourcesFor();
    expect(entryOf(view).recent).toEqual({ signedUp: 3, verified: 2, markedCountry: 1, addedPhoto: 0, shared: 1, trial: 1, paying: 1 });
    expect(view.totals.allTime.signedUp).toBeGreaterThanOrEqual(3);
  });

  it('leaves an account made before the last 30 days out of the recent counts', async () => {
    const old = await signUpFrom('Funnel Old', TAG);
    await prisma.user.update({ where: { id: old.user.id }, data: { createdAt: new Date(Date.now() - 40 * 86_400_000) } });
    const entry = entryOf(await sourcesFor());
    expect(entry.recent.signedUp).toBe(3);
    expect(entry.allTime.signedUp).toBe(4);
  });
});

describe('a share link’s free month', () => {
  let owner;
  let map;
  let mapCode;
  let tripCode;
  const openMap = (who = anon()) => who.get(`/api/shared/${mapCode}`);

  beforeAll(async () => {
    owner = await signUp('Robin Sharer');
    map = await defaultMapOf(owner.agent);
    expect((await owner.agent.patch(`/api/maps/${map.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    ({ shareCode: mapCode } = await prisma.travelMap.findUnique({ where: { id: map.id }, select: { shareCode: true } }));
    const trip = data(await owner.agent.post(`/api/maps/${map.id}/trips`).send({ title: 'Lisbon', startDate: '2025-03-01', endDate: '2025-03-08' })).trip;
    expect((await owner.agent.patch(`/api/trips/${trip.id}/sharing`).send({ linkAccess: 'ANYONE_WITH_LINK' })).status).toBe(200);
    tripCode = data(await owner.agent.get(`/api/trips/${trip.id}/sharing`)).shareCode;
  });

  it('gives someone signed out the owner’s own invite code, made once', async () => {
    const res = await openMap();
    expect(res.status).toBe(200);
    const { invite } = data(res);
    expect(invite).toEqual({ from: 'Robin', code: expect.stringMatching(/^ROBIN[2-9A-Z]{4}$/) });
    const own = await prisma.promoCode.findUnique({ where: { code: invite.code } });
    expect(own.ownerId).toBe(owner.user.id);
    expect(data(await openMap()).invite.code).toBe(invite.code);
    // The trip's link carries the same code
    expect(data(await anon().get(`/api/shared/${tripCode}`))).toMatchObject({ resource: 'trip', invite: { code: invite.code, from: 'Robin' } });
    // It's the member's own: "Invite a friend" shows it
    expect(data(await owner.agent.get('/api/users/referral')).referral.code).toBe(invite.code);
  });

  it('is never for someone signed in', async () => {
    const viewer = await signUp('Signed In Viewer');
    const res = await openMap(viewer.agent);
    expect(res.status).toBe(200);
    expect(data(res).invite).toBeNull();
  });

  it('goes when the owner turns it off, and comes back when they turn it on', async () => {
    expect((await owner.agent.put('/api/users/map-settings').send({ mapSettings: { offerFreeMonth: false } })).status).toBe(200);
    // The card still names them, without the free month
    expect(data(await openMap()).invite).toEqual({ from: 'Robin', code: null });
    expect(data(await anon().get(`/api/shared/${tripCode}`)).invite).toEqual({ from: 'Robin', code: null });
    expect((await owner.agent.put('/api/users/map-settings').send({ mapSettings: { offerFreeMonth: true } })).status).toBe(200);
    expect(data(await openMap()).invite.code).toMatch(/^ROBIN/);
  });

  it('is nothing from an owner whose code is off, unverified or deactivated', async () => {
    const { code } = data(await openMap()).invite;
    await prisma.promoCode.update({ where: { code }, data: { active: false } });
    expect(data(await openMap()).invite).toEqual({ from: 'Robin', code: null });
    await prisma.promoCode.update({ where: { code }, data: { active: true } });

    await prisma.user.update({ where: { id: owner.user.id }, data: { emailVerified: false } });
    expect(data(await openMap()).invite.code).toBeNull();
    await prisma.user.update({ where: { id: owner.user.id }, data: { emailVerified: true, isActive: false } });
    // A deactivated owner's link opens nothing at all (docs/API.md "Access", 1 Jan 2027), so no
    // free month either; back as it was once the account is
    expect((await openMap()).status).toBe(404);
    await prisma.user.update({ where: { id: owner.user.id }, data: { isActive: true } });
    expect(data(await openMap()).invite).toEqual({ from: 'Robin', code });
  });

  it('never makes a code for an owner who has never been verified', async () => {
    const fresh = await signUp('Unverified Sharer', { verified: false });
    const freshMap = await defaultMapOf(fresh.agent);
    await prisma.travelMap.update({ where: { id: freshMap.id }, data: { linkAccess: 'ANYONE_WITH_LINK' } });
    const { shareCode } = await prisma.travelMap.findUnique({ where: { id: freshMap.id }, select: { shareCode: true } });
    expect(data(await anon().get(`/api/shared/${shareCode}`)).invite).toEqual({ from: 'Unverified', code: null });
    expect(await prisma.promoCode.findFirst({ where: { ownerId: fresh.user.id } })).toBeNull();
  });
});
