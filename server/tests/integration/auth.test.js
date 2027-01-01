// better-auth 1.7 against Postgres: the password rules, role and isActive read with
// the session on every request, change-email not telling whether an address is
// taken, and the database keeping each user to one default map.
import { afterAll, describe, expect, it, vi } from 'vitest';
import { PASSWORD, anon, cleanUp, data, defaultMapOf, prisma, sentEmails, signUp, testEmail, trackUser } from './helpers.js';
import { passwordProblem } from '../../src/utils/passwordRules.js';
import { ensureDefaultMap } from '../../src/services/travel/maps.js';
import { createMapInDB } from '../../src/domain/maps.js';
import { generateShareCode } from '../../src/utils/shareCodes.js';

afterAll(cleanUp);

// The message names the rule each breaks, in the rules' words (2 Jan 2027, the browser test
// run's finding 2)
describe('passwords', () => {
  it('are refused at sign-up when they break the rules, saying which', async () => {
    const email = testEmail('weak');
    const res = await anon().post('/api/auth/sign-up/email').send({ agreedToTerms: true, email, password: 'aaaaaaaa', name: 'Weak' });
    expect(res.status).toBe(400);
    expect(res.body.message).toBe('Your password needs an uppercase letter, a number and a special character.');
    expect(res.body.message).toBe(passwordProblem('aaaaaaaa'));
    expect(await prisma.user.findUnique({ where: { email } })).toBeNull();
  });

  it('are refused on change-password when they break the rules, saying which', async () => {
    const { agent } = await signUp('Changer');
    const res = await agent
      .post('/api/auth/change-password')
      .send({ currentPassword: 'Integration-Test-Password-1', newPassword: 'nouppercase-1' });
    expect(res.status).toBe(400);
    expect(res.body.message).toBe('Your password needs an uppercase letter.');
  });

  it('are refused on reset-password the same way, leaving the link usable', async () => {
    const { email } = await signUp('Resetter');
    const resetEmail = () => sentEmails().find((e) => e.kind === 'reset' && e.to === email);
    expect((await anon().post('/api/auth/request-password-reset').send({ email })).status).toBe(200);
    await vi.waitFor(() => expect(resetEmail()).toBeTruthy());
    const token = new URL(resetEmail().context.resetUrl).pathname.split('/').pop();
    const weak = await anon().post('/api/auth/reset-password').send({ token, newPassword: 'Short-1' });
    expect(weak.status).toBe(400);
    expect(weak.body.message).toBe('Your password is too short: use 8 to 128 characters.');
    expect((await anon().post('/api/auth/reset-password').send({ token, newPassword: 'Another-Password-2' })).status).toBe(200);
  });
});

describe('the session user', () => {
  it('carries the role, re-read on every request: a promotion applies at once', async () => {
    const { agent, user } = await signUp('Promoted');
    expect((await agent.get('/api/users/admin/get-all-users')).status).toBe(403);

    await prisma.user.update({ where: { id: user.id }, data: { role: 'ADMIN' } });
    expect((await agent.get('/api/users/admin/get-all-users')).status).toBe(200);

    await prisma.user.update({ where: { id: user.id }, data: { role: 'USER' } });
    expect((await agent.get('/api/users/admin/get-all-users')).status).toBe(403);
  });

  it('carries isActive: a deactivation applies at once, even with the session left in place', async () => {
    const { agent, user } = await signUp('Deactivated');
    expect((await agent.get('/api/maps')).status).toBe(200);

    await prisma.user.update({ where: { id: user.id }, data: { isActive: false } });
    expect(await prisma.session.count({ where: { userId: user.id } })).toBe(1);
    const res = await agent.get('/api/maps');
    expect(res.status).toBe(403);
    expect(res.body.message).toMatch(/deactivated/i);
  });

  it('cannot be promoted through better-auth', async () => {
    const email = testEmail('climber');
    const res = await anon()
      .post('/api/auth/sign-up/email')
      .send({ agreedToTerms: true, email, password: 'Integration-Test-Password-1', name: 'Climber', role: 'DEVELOPER', isActive: false });
    expect(res.status).toBe(200);
    const user = await prisma.user.findUniqueOrThrow({ where: { email } });
    trackUser(user.id);
    expect(user).toMatchObject({ role: 'USER', isActive: true });
  });
});

describe('changing the email to an address that has an account', () => {
  it('answers like any other change, and sends nothing', async () => {
    const taken = await signUp('Taken', { verified: true });
    const mover = await signUp('Mover', { verified: true });
    const before = sentEmails().length;

    const res = await mover.agent.post('/api/auth/change-email').send({ newEmail: taken.email });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ status: true });
    await new Promise((resolve) => setTimeout(resolve, 100));
    expect(sentEmails().slice(before)).toEqual([]);
    expect((await prisma.user.findUniqueOrThrow({ where: { id: mover.user.id } })).email).toBe(mover.email);
  });
});

describe('one default map per user', () => {
  it('holds when several requests make it at once', async () => {
    const { agent, user } = await signUp('Racer');
    // As if the sign-up hook had failed
    await prisma.travelMap.deleteMany({ where: { ownerId: user.id } });

    const made = await Promise.all(Array.from({ length: 5 }, () => ensureDefaultMap(user)));
    const defaults = await prisma.travelMap.findMany({ where: { ownerId: user.id, isDefault: true } });
    expect(defaults).toHaveLength(1);
    expect(new Set(made.map((m) => m.id))).toEqual(new Set([defaults[0].id]));
    expect(defaults[0].defaultForOwnerId).toBe(user.id);

    // The same through the API
    await prisma.travelMap.deleteMany({ where: { ownerId: user.id } });
    const lists = await Promise.all([agent.get('/api/maps'), agent.get('/api/maps'), agent.get('/api/maps')]);
    for (const res of lists) expect(res.status).toBe(200);
    expect(await prisma.travelMap.count({ where: { ownerId: user.id, isDefault: true } })).toBe(1);
    expect((await defaultMapOf(agent)).id).toBe(
      (await prisma.travelMap.findFirstOrThrow({ where: { ownerId: user.id, isDefault: true } })).id
    );
  });

  it('is enforced by the database', async () => {
    const { user } = await signUp('Doubled');
    const second = createMapInDB({
      ownerId: user.id,
      name: 'Second default',
      groupType: 'SOLO',
      isDefault: true,
      shareCode: generateShareCode(),
      travellers: [{ name: 'Me' }],
    });
    await expect(second).rejects.toMatchObject({ code: 'P2002' });

    // The flag and the column can't disagree (CHECK travel_map_default_owner)
    const map = await prisma.travelMap.findFirstOrThrow({ where: { ownerId: user.id, isDefault: true } });
    await expect(prisma.travelMap.update({ where: { id: map.id }, data: { isDefault: false } })).rejects.toThrow();
    await expect(
      prisma.travelMap.update({ where: { id: map.id }, data: { defaultForOwnerId: null } })
    ).rejects.toThrow();
    expect(await prisma.travelMap.findUniqueOrThrow({ where: { id: map.id } })).toMatchObject({
      isDefault: true,
      defaultForOwnerId: user.id,
    });
  });

  it('lets a map handed to an editor stop being a default (account deletion)', async () => {
    const owner = await signUp('Handing', { verified: true });
    const heir = await signUp('Heir', { verified: true });
    const map = await defaultMapOf(owner.agent);
    const add = await owner.agent.post(`/api/maps/${map.id}/members`).send({ email: heir.email, role: 'EDITOR' });
    expect(add.status).toBeLessThan(300);

    const res = await owner.agent.post('/api/auth/delete-user').send({ password: 'Integration-Test-Password-1' });
    expect(res.status).toBe(200);
    expect(await prisma.travelMap.findUniqueOrThrow({ where: { id: map.id } })).toMatchObject({
      ownerId: heir.user.id,
      isDefault: false,
      defaultForOwnerId: null,
    });
    const heirMaps = data(await heir.agent.get('/api/maps')).maps;
    expect(heirMaps.filter((m) => m.isDefault)).toHaveLength(1);
  });
});

// "Keep me logged in" (14 Dec 2026, the user's report: "i seem to get logged out a lot"): the
// site reads the session through its own route (middleware/auth.js), where better-auth renews a
// session a day old or more; its new cookie went nowhere, so the browser's ran out a week after
// signing in however often the site was used. It's on the reply now.
describe('keep me logged in', () => {
  const DAY = 24 * 60 * 60 * 1000;
  const WEEK_SECONDS = 7 * 24 * 60 * 60;
  const sessionCookie = (res) => (res.headers['set-cookie'] || []).find((c) => c.startsWith('better-auth.session_token='));
  // A session signed into two days ago: five days left of its week
  const ageSession = (userId) =>
    prisma.session.updateMany({ where: { userId }, data: { expiresAt: new Date(Date.now() + 5 * DAY), updatedAt: new Date(Date.now() - 2 * DAY) } });

  it('renews a session a day old or more, with a new week-long cookie on the reply', async () => {
    const { agent, user } = await signUp('Kept signed in');
    await ageSession(user.id);
    const res = await agent.get('/api/users/user/get-logged-in-user');
    expect(res.status).toBe(200);
    const cookie = sessionCookie(res);
    expect(cookie).toBeTruthy();
    expect(cookie).toContain(`Max-Age=${WEEK_SECONDS}`);
    const [session] = await prisma.session.findMany({ where: { userId: user.id } });
    expect(session.expiresAt.getTime()).toBeGreaterThan(Date.now() + 6.9 * DAY);
    // The renewed cookie still signs in
    expect((await agent.get('/api/users/user/get-logged-in-user')).status).toBe(200);
  });

  it('renews it on any signed-in route, and on the routes open to everyone', async () => {
    const { agent, user } = await signUp('Kept on maps');
    await ageSession(user.id);
    expect(sessionCookie(await agent.get('/api/maps'))).toContain(`Max-Age=${WEEK_SECONDS}`);
    await ageSession(user.id);
    // A route that only notes who's asking (attachUserIfPresent)
    const open = await agent.get('/api/shared/AAAA-AAAA-AAAA');
    expect(sessionCookie(open)).toContain(`Max-Age=${WEEK_SECONDS}`);
  });

  it('sends no new cookie while the session is under a day old', async () => {
    const { agent } = await signUp('Fresh session');
    const res = await agent.get('/api/users/user/get-logged-in-user');
    expect(res.status).toBe(200);
    expect(sessionCookie(res)).toBeUndefined();
  });

  it('never renews a session that ends when the browser closes (the box unticked)', async () => {
    const { email, user } = await signUp('Not kept');
    const agent = anon();
    const signIn = await agent.post('/api/auth/sign-in/email').send({ email, password: PASSWORD, rememberMe: false });
    expect(signIn.status).toBe(200);
    // A cookie for the visit only: no Max-Age
    expect(sessionCookie(signIn)).not.toContain('Max-Age');
    await ageSession(user.id);
    const res = await agent.get('/api/users/user/get-logged-in-user');
    expect(res.status).toBe(200);
    expect(sessionCookie(res)).toBeUndefined();
  });
});

// 26 Dec 2026, the test audit: revokeSessionsOnPasswordReset (src/auth.js). Someone who stole
// a session keeps it after the real owner resets the password, unless the reset ends it.
describe('resetting the password', () => {
  const signedIn = async (agent) => (await agent.get('/api/users/user/get-logged-in-user')).status;

  it('signs out every session, works once, and leaves only the new password', async () => {
    const { agent: phone, email } = await signUp('ResetEveryone');
    const laptop = anon();
    expect((await laptop.post('/api/auth/sign-in/email').send({ email, password: PASSWORD })).status).toBe(200);
    expect([await signedIn(phone), await signedIn(laptop)]).toEqual([200, 200]);

    const before = sentEmails().length;
    expect((await anon().post('/api/auth/request-password-reset').send({ email, redirectTo: '/reset-password' })).status).toBe(200);
    const sent = await vi.waitFor(() => {
      const found = sentEmails().slice(before).find((e) => e.to === email && e.template === 'userPasswordResetEmail');
      if (!found) throw new Error('no reset email yet');
      return found;
    });
    const token = sent.context.resetUrl.split('/').pop();

    const newPassword = 'Integration-Reset-Password-2';
    expect((await anon().post('/api/auth/reset-password').send({ token, newPassword })).status).toBe(200);
    expect([await signedIn(phone), await signedIn(laptop)]).toEqual([401, 401]);
    // The link is spent
    expect((await anon().post('/api/auth/reset-password').send({ token, newPassword: 'Integration-Reset-Password-3' })).status).toBe(400);

    expect((await anon().post('/api/auth/sign-in/email').send({ email, password: PASSWORD })).status).toBe(401);
    expect((await anon().post('/api/auth/sign-in/email').send({ email, password: newPassword })).status).toBe(200);
  });
});
