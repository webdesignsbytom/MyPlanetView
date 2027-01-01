// Two-step sign-in (31 Dec 2026, the user's yes to the audit's SEC-3) on the real app and database,
// with real authenticator codes made from the app's link: setting it up, signing in with a code or
// a backup code, the guard's refusals, what the admin pages need of staff, and the admin users
// page's reset. The rules on their own are in tests/twoFactor.test.js.
import { afterAll, describe, expect, it, vi } from 'vitest';
import request from 'supertest';
import { base32 } from '@better-auth/utils/base32';
import { createOTP } from '@better-auth/utils/otp';

// Staff need two-step sign-in for the admin pages in this file only (middleware/auth.js)
process.env.STAFF_TWO_STEP_IN_TESTS = 'true';

const { ORIGIN, PASSWORD, cleanUp, data, prisma, sentEmails, signUp } = await import('./helpers.js');
const { default: app } = await import('../../src/server.js');
const { BusinessName } = await import('../../src/utils/constants/siteConstants.js');

afterAll(async () => {
  delete process.env.STAFF_TWO_STEP_IN_TESTS;
  await cleanUp();
});

const agentFor = () => request.agent(app).set('Origin', ORIGIN);
const me = (agent) => agent.get('/api/users/user/get-logged-in-user');
const adminList = (agent) => agent.get('/api/users/admin/get-all-users');
// An email's link carries its token as its last part (the site's /verify-email-address/<token>)
const tokenOf = (link) => new URL(link).pathname.split('/').pop();

/** The app's current code, made from its link as an authenticator app would. */
async function codeFor(totpURI) {
  const secret = new TextDecoder().decode(base32.decode(new URL(totpURI).searchParams.get('secret')));
  return createOTP(secret).totp();
}

/** A wrong code: the right one with its last digit moved on. */
const wrongCode = (code) => `${code.slice(0, 5)}${(Number(code[5]) + 1) % 10}`;

/** Turn the app on from a signed-in agent: its link and backup codes. */
async function turnOn(agent) {
  const enabled = await agent.post('/api/auth/two-factor/enable').send({ password: PASSWORD });
  expect(enabled.status).toBe(200);
  const { totpURI, backupCodes } = enabled.body;
  expect((await agent.post('/api/auth/two-factor/verify-totp').send({ code: await codeFor(totpURI) })).status).toBe(200);
  return { totpURI, backupCodes };
}

/** A password sign-in on a fresh agent: the agent and the answer. */
async function signIn(email) {
  const agent = agentFor();
  const res = await agent.post('/api/auth/sign-in/email').send({ email, password: PASSWORD });
  return { agent, res };
}

/** Sign in with the password, then the app's code: the agent, signed in. */
async function signInWithCode(email, totpURI) {
  const { agent, res } = await signIn(email);
  expect(res.body).toMatchObject({ twoFactorRedirect: true });
  expect((await agent.post('/api/auth/two-factor/verify-totp').send({ code: await codeFor(totpURI) })).status).toBe(200);
  return agent;
}

describe('a member’s two-step sign-in', () => {
  it('is off at first, and goes on with the password and a code from the app, with 10 backup codes', async () => {
    const member = await signUp('TwoStepMember');
    expect(data(await me(member.agent)).user).toMatchObject({ twoFactorEnabled: false, twoFactorVerified: false });

    expect((await member.agent.post('/api/auth/two-factor/enable').send({ password: 'Not-The-Password-1' })).status).toBe(400);
    const enabled = await member.agent.post('/api/auth/two-factor/enable').send({ password: PASSWORD });
    expect(enabled.status).toBe(200);
    const { totpURI, backupCodes } = enabled.body;
    const link = new URL(totpURI);
    expect(link.protocol).toBe('otpauth:');
    expect(link.searchParams.get('issuer')).toBe(BusinessName);
    expect(decodeURIComponent(link.pathname)).toContain(member.email);
    expect(backupCodes).toHaveLength(10);

    // Not on until the app's first code is in
    const code = await codeFor(totpURI);
    expect((await prisma.user.findUniqueOrThrow({ where: { id: member.user.id } })).twoFactorEnabled).toBe(false);
    expect((await member.agent.post('/api/auth/two-factor/verify-totp').send({ code: wrongCode(code) })).status).toBe(401);
    expect((await prisma.user.findUniqueOrThrow({ where: { id: member.user.id } })).twoFactorEnabled).toBe(false);
    expect((await member.agent.post('/api/auth/two-factor/verify-totp').send({ code })).status).toBe(200);
    expect((await prisma.user.findUniqueOrThrow({ where: { id: member.user.id } })).twoFactorEnabled).toBe(true);
    // The browser that set it up goes on in a session the code opened
    expect(data(await me(member.agent)).user).toMatchObject({ twoFactorEnabled: true, twoFactorVerified: true });

    // Neither the secret nor a backup code is stored as it is
    const row = await prisma.twoFactor.findFirstOrThrow({ where: { userId: member.user.id } });
    expect(row.secret).not.toBe(new TextDecoder().decode(base32.decode(link.searchParams.get('secret'))));
    for (const backup of backupCodes) expect(row.backupCodes).not.toContain(backup);
  });

  it('asks for a code at every sign-in, opens the session only with one, and takes a backup code once', async () => {
    const member = await signUp('TwoStepSignIn');
    const { totpURI, backupCodes } = await turnOn(member.agent);

    const { agent, res } = await signIn(member.email);
    expect(res.status).toBe(200);
    expect(res.body).toMatchObject({ twoFactorRedirect: true });
    expect((await me(agent)).status).toBe(401);
    const code = await codeFor(totpURI);
    expect((await agent.post('/api/auth/two-factor/verify-totp').send({ code: wrongCode(code) })).status).toBe(401);
    expect((await agent.post('/api/auth/two-factor/verify-totp').send({ code })).status).toBe(200);
    expect(data(await me(agent)).user).toMatchObject({ id: member.user.id, twoFactorVerified: true });

    const first = await signIn(member.email);
    expect((await first.agent.post('/api/auth/two-factor/verify-backup-code').send({ code: backupCodes[0] })).status).toBe(200);
    expect(data(await me(first.agent)).user.twoFactorVerified).toBe(true);
    const again = await signIn(member.email);
    expect((await again.agent.post('/api/auth/two-factor/verify-backup-code').send({ code: backupCodes[0] })).status).toBe(401);
    expect((await me(again.agent)).status).toBe(401);
  });

  it('signs out the sessions no code opened once one is used', async () => {
    const member = await signUp('TwoStepOtherDevice');
    const otherDevice = (await signIn(member.email)).agent;
    expect((await me(otherDevice)).status).toBe(200);
    await turnOn(member.agent);
    expect((await me(otherDevice)).status).toBe(401);
    expect((await me(member.agent)).status).toBe(200);
    expect(await prisma.session.count({ where: { userId: member.user.id, twoFactorVerified: false } })).toBe(0);
  });

  it('refuses codes by email, remembered browsers, a code from a signed-in session and a second set-up', async () => {
    const member = await signUp('TwoStepRefusals');
    const { totpURI, backupCodes } = await turnOn(member.agent);

    const byMail = await member.agent.post('/api/auth/two-factor/send-otp').send({});
    expect(byMail.status).toBe(403);
    expect(byMail.body.code).toBe('TWO_FACTOR_CODES_BY_MAIL');

    const { agent } = await signIn(member.email);
    const trusted = await agent.post('/api/auth/two-factor/verify-totp').send({ code: await codeFor(totpURI), trustDevice: true });
    expect(trusted.status).toBe(400);
    expect(trusted.body.message).toBe('Browsers aren’t remembered: every sign-in asks for a code.');
    expect((await me(agent)).status).toBe(401);

    // Signed in already: no codes to guess or backup codes to burn
    const guess = await member.agent.post('/api/auth/two-factor/verify-totp').send({ code: '000000' });
    expect(guess.body.code).toBe('TWO_FACTOR_ALREADY_SIGNED_IN');
    const burn = await member.agent.post('/api/auth/two-factor/verify-backup-code').send({ code: backupCodes[1] });
    expect(burn.status).toBe(400);
    expect(burn.body.code).toBe('TWO_FACTOR_ALREADY_SIGNED_IN');

    const twice = await member.agent.post('/api/auth/two-factor/enable').send({ password: PASSWORD });
    expect(twice.status).toBe(400);
    expect(twice.body.code).toBe('TWO_FACTOR_ALREADY_ON');
  });

  it('gives new backup codes only in a session a code opened', async () => {
    const member = await signUp('TwoStepNewCodes');
    const { backupCodes } = await turnOn(member.agent);
    await prisma.session.updateMany({ where: { userId: member.user.id }, data: { twoFactorVerified: false } });
    const refused = await member.agent.post('/api/auth/two-factor/generate-backup-codes').send({ password: PASSWORD });
    expect(refused.status).toBe(403);
    expect(refused.body.code).toBe('TWO_FACTOR_SIGN_IN_WITH_CODE');

    await prisma.session.updateMany({ where: { userId: member.user.id }, data: { twoFactorVerified: true } });
    const fresh = await member.agent.post('/api/auth/two-factor/generate-backup-codes').send({ password: PASSWORD });
    expect(fresh.status).toBe(200);
    expect(fresh.body.backupCodes).toHaveLength(10);
    expect(fresh.body.backupCodes).not.toContain(backupCodes[0]);
  });

  it('lets a member turn it off with the password, after which a password signs in alone', async () => {
    const member = await signUp('TwoStepOff');
    await turnOn(member.agent);
    expect((await member.agent.post('/api/auth/two-factor/disable').send({ password: 'Not-The-Password-1' })).status).toBe(400);
    expect((await member.agent.post('/api/auth/two-factor/disable').send({ password: PASSWORD })).status).toBe(200);
    expect((await prisma.user.findUniqueOrThrow({ where: { id: member.user.id } })).twoFactorEnabled).toBe(false);
    expect(await prisma.twoFactor.count({ where: { userId: member.user.id } })).toBe(0);
    const { agent, res } = await signIn(member.email);
    expect(res.body.twoFactorRedirect).toBeUndefined();
    expect((await me(agent)).status).toBe(200);
  });

  it('confirms an address from its email link, but signs in an account with the app on only with a code', async () => {
    const member = await signUp('TwoStepEmailLink', { verified: false });
    await turnOn(member.agent);
    await vi.waitFor(() => expect(sentEmails().some((e) => e.to === member.email && e.template === 'userVerificationEmail')).toBe(true));
    const verify = sentEmails().find((e) => e.to === member.email && e.template === 'userVerificationEmail');

    const elsewhere = agentFor();
    expect((await elsewhere.get(`/api/auth/verify-email?token=${tokenOf(verify.context.confirmationUrl)}`)).status).toBe(200);
    expect((await prisma.user.findUniqueOrThrow({ where: { id: member.user.id } })).emailVerified).toBe(true);
    expect((await me(elsewhere)).status).toBe(401);
    expect(await prisma.session.count({ where: { userId: member.user.id, twoFactorVerified: false } })).toBe(0);
  });

  // Deactivated (docs/API.md "Deactivated accounts"; 1 Jan 2027): signing in within its 30 days
  // brings an account back, one with the app on only once its code is in
  it('brings a deactivated account back only with its code, not the password alone', async () => {
    const member = await signUp('TwoStepDeactivated');
    const { totpURI } = await turnOn(member.agent);
    await prisma.user.update({ where: { id: member.user.id }, data: { isActive: false, deactivatedAt: new Date() } });
    const status = () => prisma.user.findUniqueOrThrow({ where: { id: member.user.id }, select: { isActive: true, deactivatedAt: true } });

    const { agent, res } = await signIn(member.email);
    expect(res.body).toMatchObject({ twoFactorRedirect: true });
    expect((await status()).isActive).toBe(false);
    expect((await me(agent)).status).toBe(401);

    expect((await agent.post('/api/auth/two-factor/verify-totp').send({ code: await codeFor(totpURI) })).status).toBe(200);
    expect(await status()).toEqual({ isActive: true, deactivatedAt: null });
    expect((await me(agent)).status).toBe(200);
  });
});

describe('staff and the admin pages', () => {
  async function staff(label, role) {
    const person = await signUp(label);
    await prisma.user.update({ where: { id: person.user.id }, data: { role } });
    return person;
  }

  it('asks staff without the app to set it up, then opens the admin pages in a session a code opened', async () => {
    const admin = await staff('TwoStepAdmin', 'ADMIN');
    const before = await adminList(admin.agent);
    expect(before.status).toBe(403);
    expect(before.body.message).toBe('The admin pages need two-step sign-in. Turn it on from your account page, under Two-step sign-in.');

    const { totpURI } = await turnOn(admin.agent);
    expect((await adminList(admin.agent)).status).toBe(200);
    expect((await adminList(await signInWithCode(admin.email, totpURI))).status).toBe(200);

    // A session no code opened, however it came about, is sent to sign in again
    await prisma.session.updateMany({ where: { userId: admin.user.id }, data: { twoFactorVerified: false } });
    const codeless = await adminList(admin.agent);
    expect(codeless.status).toBe(403);
    expect(codeless.body.message).toBe("This sign-in didn't use your two-step code. Sign out, then sign in again with your code to open the admin pages.");
    expect(data(await me(admin.agent)).user).toMatchObject({ twoFactorEnabled: true, twoFactorVerified: false });
  });

  it('keeps it on for staff, and the developer routes need it too', async () => {
    const developer = await staff('TwoStepDeveloper', 'DEVELOPER');
    expect((await developer.agent.get('/api/events/get-paginated-events')).status).toBe(403);
    await turnOn(developer.agent);
    expect((await developer.agent.get('/api/events/get-paginated-events')).status).toBe(200);
    const off = await developer.agent.post('/api/auth/two-factor/disable').send({ password: PASSWORD });
    expect(off.status).toBe(403);
    expect(off.body.code).toBe('TWO_FACTOR_STAYS_ON');
    expect((await prisma.user.findUniqueOrThrow({ where: { id: developer.user.id } })).twoFactorEnabled).toBe(true);
  });

  it('resets a lost app under the admin rules: a member’s by an admin, a staff member’s by a developer', async () => {
    const admin = await staff('TwoStepResetAdmin', 'ADMIN');
    await turnOn(admin.agent);
    const otherAdmin = await staff('TwoStepResetOtherAdmin', 'ADMIN');
    await turnOn(otherAdmin.agent);
    const developer = await staff('TwoStepResetDeveloper', 'DEVELOPER');
    await turnOn(developer.agent);
    const member = await signUp('TwoStepResetMember');
    await turnOn(member.agent);
    const reset = (agent, id) => agent.patch(`/api/users/admin/reset-two-step/${id}`);

    // The list shows who has it on
    const listed = data(await adminList(admin.agent)).users.find((u) => u.id === member.user.id);
    expect(listed).toMatchObject({ twoFactorEnabled: true });

    const done = await reset(admin.agent, member.user.id);
    expect(done.status).toBe(200);
    expect(data(done).user).toMatchObject({ id: member.user.id, twoFactorEnabled: false });
    expect(await prisma.twoFactor.count({ where: { userId: member.user.id } })).toBe(0);
    expect(await prisma.session.count({ where: { userId: member.user.id } })).toBe(0);
    expect((await me(member.agent)).status).toBe(401);
    const twice = await reset(admin.agent, member.user.id);
    expect(twice.status).toBe(400);
    expect(twice.body.message).toBe('Two-step sign-in is already off on that account.');

    const staffRefused = await reset(admin.agent, otherAdmin.user.id);
    expect(staffRefused.status).toBe(403);
    expect(staffRefused.body.message).toBe('Only a developer can manage admin accounts.');
    expect((await reset(admin.agent, admin.user.id)).status).toBe(403);
    expect((await reset(admin.agent, '00000000-0000-4000-8000-000000000000')).status).toBe(404);
    expect((await reset(developer.agent, otherAdmin.user.id)).status).toBe(200);
    // Signed out everywhere, so it sets the app up again before the admin pages open
    expect((await me(otherAdmin.agent)).status).toBe(401);
    expect((await adminList((await signIn(otherAdmin.email)).agent)).status).toBe(403);
  });
});
