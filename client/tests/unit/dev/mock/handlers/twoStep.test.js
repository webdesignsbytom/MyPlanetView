import { beforeAll, beforeEach, describe, expect, it } from 'vitest';
import { session } from '@/dev/mock/store';
import { MOCK_BACKUP_CODES, MOCK_TWO_STEP_CODE, TWO_STEP_MESSAGES, twoStepOf } from '@/dev/mock/twoStep';
import { MOCK_PASSWORD } from '@/dev/mock/seed';
import { ALEX, db, freshStore, get, patch, post, registerAllRoutes, signOut, testUser } from '../mockApi';

// Mock mode's two-step sign-in, as the server (31 Dec 2026, the audit's SEC-3; docs/API.md
// "Two-step sign-in", server/tests/integration/twoFactor.test.js)
beforeAll(() => registerAllRoutes());
beforeEach(() => freshStore());

const EMAIL = () => testUser().email;
const signInWithPassword = () => post('/api/auth/sign-in/email', { email: EMAIL(), password: MOCK_PASSWORD });
const me = async () => (await get('/api/users/user/get-logged-in-user')).body.data.user;
const as = (role) => {
  testUser().role = role;
};

// A member turns it on: the password, then the app's first code
async function turnOn() {
  const started = await post('/api/auth/two-factor/enable', { password: MOCK_PASSWORD });
  expect(started.status).toBe(200);
  const confirmed = await post('/api/auth/two-factor/verify-totp', { code: MOCK_TWO_STEP_CODE });
  expect(confirmed.status).toBe(200);
  return started.body;
}

describe('setting it up', () => {
  it('gives the app’s link and ten backup codes for the password, and is on only after the first code', async () => {
    expect(await me()).toMatchObject({ twoFactorEnabled: false });
    expect((await post('/api/auth/two-factor/enable', { password: 'wrong-password' })).body).toEqual({ code: 'INVALID_PASSWORD', message: 'Invalid password' });
    const started = await post('/api/auth/two-factor/enable', { password: MOCK_PASSWORD });
    expect(started.body.totpURI).toMatch(/^otpauth:\/\/totp\/My%20Planet%20View%3A.+\?secret=[A-Z2-7]+&issuer=My%20Planet%20View/);
    expect(started.body.backupCodes).toHaveLength(10);
    for (const code of started.body.backupCodes) expect(code).toMatch(/^[A-Za-z0-9]{5}-[A-Za-z0-9]{5}$/);
    // Not on until the app's first code
    expect(await me()).toMatchObject({ twoFactorEnabled: false });
    expect((await post('/api/auth/two-factor/verify-totp', { code: '000000' })).status).toBe(401);
    expect((await post('/api/auth/two-factor/verify-totp', { code: MOCK_TWO_STEP_CODE })).status).toBe(200);
    expect(await me()).toMatchObject({ twoFactorEnabled: true, twoFactorVerified: true });
    // Saved with the account
    expect(testUser().twoStep).toMatchObject({ on: true, backupCodes: started.body.backupCodes, pending: null });
  });

  it('refuses a second set-up while it’s on, and codes by email', async () => {
    await turnOn();
    expect((await post('/api/auth/two-factor/enable', { password: MOCK_PASSWORD })).body.message).toBe(TWO_STEP_MESSAGES.TWO_FACTOR_ALREADY_ON);
    expect((await post('/api/auth/two-factor/send-otp', {})).status).toBe(403);
  });

  it('needs a session', async () => {
    signOut();
    expect((await post('/api/auth/two-factor/enable', { password: MOCK_PASSWORD })).status).toBe(401);
  });
});

describe('signing in with it on', () => {
  beforeEach(async () => {
    await turnOn();
    await post('/api/auth/sign-out');
  });

  it('opens no session for the password alone: the app’s code comes next', async () => {
    const res = await signInWithPassword();
    expect(res.body).toEqual({ twoFactorRedirect: true, twoFactorMethods: ['totp'] });
    expect(session.signedIn).toBe(false);
    expect((await get('/api/users/user/get-logged-in-user')).status).toBe(401);
    expect((await post('/api/auth/two-factor/verify-totp', { code: '111111' })).body).toEqual({ code: 'INVALID_CODE', message: 'Invalid code' });
    const done = await post('/api/auth/two-factor/verify-totp', { code: MOCK_TWO_STEP_CODE });
    expect(done.status).toBe(200);
    expect(await me()).toMatchObject({ twoFactorEnabled: true, twoFactorVerified: true });
  });

  it('takes each backup code once', async () => {
    const [first] = twoStepOf(testUser()).backupCodes;
    await signInWithPassword();
    expect((await post('/api/auth/two-factor/verify-backup-code', { code: first })).status).toBe(200);
    await post('/api/auth/sign-out');
    await signInWithPassword();
    expect((await post('/api/auth/two-factor/verify-backup-code', { code: first })).body.code).toBe('INVALID_BACKUP_CODE');
    expect(twoStepOf(testUser()).backupCodes).toHaveLength(9);
  });

  it('wants a sign-in waiting for a code, never remembers a browser, and takes no code once signed in', async () => {
    expect((await post('/api/auth/two-factor/verify-totp', { code: MOCK_TWO_STEP_CODE })).body.code).toBe('INVALID_TWO_FACTOR_COOKIE');
    await signInWithPassword();
    expect((await post('/api/auth/two-factor/verify-totp', { code: MOCK_TWO_STEP_CODE, trustDevice: true })).body.message).toBe(
      TWO_STEP_MESSAGES.TWO_FACTOR_NO_TRUSTED_BROWSERS,
    );
    await post('/api/auth/two-factor/verify-totp', { code: MOCK_TWO_STEP_CODE });
    expect((await post('/api/auth/two-factor/verify-totp', { code: MOCK_TWO_STEP_CODE })).body.message).toBe(TWO_STEP_MESSAGES.TWO_FACTOR_ALREADY_SIGNED_IN);
    expect((await post('/api/auth/two-factor/verify-backup-code', { code: 'x' })).body.message).toBe(TWO_STEP_MESSAGES.TWO_FACTOR_ALREADY_SIGNED_IN);
  });
});

describe('with it on', () => {
  it('makes new backup codes for the password, the old ones gone', async () => {
    const { backupCodes: old } = await turnOn();
    const res = await post('/api/auth/two-factor/generate-backup-codes', { password: MOCK_PASSWORD });
    expect(res.body.backupCodes).toHaveLength(10);
    expect(twoStepOf(testUser()).backupCodes).toEqual(res.body.backupCodes);
    expect(res.body.backupCodes).not.toContain(old[0]);
  });

  it('makes them only from a sign-in a code opened', async () => {
    await turnOn();
    session.twoStepVerified = false;
    expect((await post('/api/auth/two-factor/generate-backup-codes', { password: MOCK_PASSWORD })).body.message).toBe(
      TWO_STEP_MESSAGES.TWO_FACTOR_SIGN_IN_WITH_CODE,
    );
  });

  it('lets a member turn it off by the password; password sign-in alone again after', async () => {
    await turnOn();
    expect((await post('/api/auth/two-factor/disable', { password: 'wrong-password' })).status).toBe(400);
    expect((await post('/api/auth/two-factor/disable', { password: MOCK_PASSWORD })).status).toBe(200);
    expect(await me()).toMatchObject({ twoFactorEnabled: false });
    await post('/api/auth/sign-out');
    expect((await signInWithPassword()).body.twoFactorRedirect).toBeUndefined();
    expect(session.signedIn).toBe(true);
  });

  it('keeps it on for staff', async () => {
    as('ADMIN');
    expect((await post('/api/auth/two-factor/disable', { password: MOCK_PASSWORD })).body.message).toBe(TWO_STEP_MESSAGES.TWO_FACTOR_STAYS_ON);
    expect(twoStepOf(testUser()).on).toBe(true);
  });
});

describe('staff and the admin routes', () => {
  it('has it set up for a staff test user, so the admin pages open', async () => {
    as('DEVELOPER');
    expect(await me()).toMatchObject({ twoFactorEnabled: true, twoFactorVerified: true });
    expect(twoStepOf(testUser()).backupCodes).toEqual([...MOCK_BACKUP_CODES]);
    expect((await get('/api/users/admin/get-all-users')).status).toBe(200);
  });

  it('refuses staff without it, saying how to set it up', async () => {
    as('ADMIN');
    testUser().twoStep = { on: false, backupCodes: [], pending: null };
    const res = await get('/api/users/admin/get-all-users');
    expect(res.status).toBe(403);
    expect(res.body.message).toBe(TWO_STEP_MESSAGES.staffTwoStepNeeded);
  });

  it('refuses staff whose sign-in used no code, saying to sign in again', async () => {
    as('ADMIN');
    session.twoStepVerified = false;
    const res = await get('/api/users/admin/get-all-users');
    expect(res.status).toBe(403);
    expect(res.body.message).toBe(TWO_STEP_MESSAGES.staffTwoStepThisSignIn);
  });

  it('asks staff signing in for their code', async () => {
    as('ADMIN');
    await post('/api/auth/sign-out');
    expect((await signInWithPassword()).body.twoFactorRedirect).toBe(true);
    await post('/api/auth/two-factor/verify-backup-code', { code: MOCK_BACKUP_CODES[0] });
    expect((await get('/api/users/admin/get-all-users')).status).toBe(200);
  });

  it('lists whether each account has it on', async () => {
    as('DEVELOPER');
    const { users } = (await get('/api/users/admin/get-all-users', { pageSize: 50 })).body.data;
    for (const user of users) expect(typeof user.twoFactorEnabled).toBe('boolean');
    const staff = users.filter((user) => ['ADMIN', 'DEVELOPER'].includes(user.role));
    for (const user of staff) expect(user.twoFactorEnabled).toBe(true);
  });
});

describe('the admin pages’ reset', () => {
  const reset = (id) => patch(`/api/users/admin/reset-two-step/${id}`, {});
  const alex = () => db().users.find((user) => user.id === ALEX);

  it('takes it off a member’s account, once', async () => {
    as('ADMIN');
    alex().twoStep = { on: true, backupCodes: ['aaaaa-bbbbb'], pending: null };
    const res = await reset(ALEX);
    expect(res.status).toBe(200);
    expect(res.body.data.user).toMatchObject({ id: ALEX, twoFactorEnabled: false });
    expect(twoStepOf(alex())).toMatchObject({ on: false, backupCodes: [] });
    const again = await reset(ALEX);
    expect(again.status).toBe(400);
    expect(again.body.message).toBe(TWO_STEP_MESSAGES.twoStepAlreadyOff);
  });

  it('leaves staff accounts to a developer, and never your own', async () => {
    as('ADMIN');
    alex().role = 'ADMIN';
    expect((await reset(ALEX)).body.message).toBe('Only a developer can manage admin accounts.');
    as('DEVELOPER');
    expect((await reset(ALEX)).status).toBe(200);
    expect((await reset(testUser().id)).status).toBe(403);
    expect((await reset('nobody')).status).toBe(404);
  });

  it('is for staff only', async () => {
    expect((await reset(ALEX)).status).toBe(403);
    signOut();
    expect((await reset(ALEX)).status).toBe(401);
  });
});

describe('a new account', () => {
  it('starts with it off, even after the test user had it on', async () => {
    await turnOn();
    await post('/api/auth/sign-out');
    const res = await post('/api/auth/sign-up/email', { name: 'New Person', email: 'new.person@example.com', password: 'Travel#2026' });
    expect(res.status).toBe(200);
    expect(await me()).toMatchObject({ twoFactorEnabled: false });
  });
});
