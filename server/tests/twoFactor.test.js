// Two-step sign-in's rules (31 Dec 2026, the user's yes to the audit's SEC-3): who may do what on
// the plugin's routes, how a session is stamped, and what the admin pages need of staff. The
// real flow, with real codes, is in tests/integration/twoFactor.test.js.
import { afterEach, describe, expect, it } from 'vitest';
import {
  TWO_FACTOR_BACKUP_CODE_COUNT,
  TWO_FACTOR_MESSAGES,
  TWO_FACTOR_SESSION_FIELDS,
  isStaffRole,
  markSecondStep,
  openedByCode,
  passedSecondStep,
  twoFactorRefusal,
} from '../src/utils/twoFactor.js';
import { staffTwoStepOff, staffTwoStepRefusal } from '../src/middleware/auth.js';

const member = { role: 'USER', twoFactorEnabled: false, session: { twoFactorVerified: false } };
const memberOn = { ...member, twoFactorEnabled: true };
const staffOn = { role: 'ADMIN', twoFactorEnabled: true, session: { twoFactorVerified: true } };
const codeOf = (args) => twoFactorRefusal(args)?.code ?? null;

describe('who is staff', () => {
  it('is an admin or a developer, in any case', () => {
    expect(isStaffRole('ADMIN')).toBe(true);
    expect(isStaffRole(' developer ')).toBe(true);
    expect(isStaffRole('USER')).toBe(false);
    expect(isStaffRole(undefined)).toBe(false);
  });

  it('gives 10 backup codes, and a session stamp nobody can send in', () => {
    expect(TWO_FACTOR_BACKUP_CODE_COUNT).toBe(10);
    expect(TWO_FACTOR_SESSION_FIELDS.twoFactorVerified).toMatchObject({ type: 'boolean', defaultValue: false, input: false });
  });
});

describe('the plugin’s routes', () => {
  it('never sends codes by email or text, to anybody', () => {
    for (const path of ['/two-factor/send-otp', '/two-factor/verify-otp']) {
      expect(twoFactorRefusal({ path, account: null })).toEqual({ status: 'FORBIDDEN', code: 'TWO_FACTOR_CODES_BY_MAIL' });
      expect(codeOf({ path, account: staffOn })).toBe('TWO_FACTOR_CODES_BY_MAIL');
    }
    expect(codeOf({ path: '/two-factor/enable', body: { method: 'otp' }, account: member })).toBe('TWO_FACTOR_CODES_BY_MAIL');
  });

  it('keeps it on for staff, and lets a member turn it off (the plugin wants the password)', () => {
    expect(codeOf({ path: '/two-factor/disable', account: staffOn })).toBe('TWO_FACTOR_STAYS_ON');
    expect(codeOf({ path: '/two-factor/disable', account: { ...staffOn, role: 'developer' } })).toBe('TWO_FACTOR_STAYS_ON');
    expect(codeOf({ path: '/two-factor/disable', account: memberOn })).toBeNull();
    expect(codeOf({ path: '/two-factor/disable', account: null })).toBeNull();
  });

  it('lets a signed-out code through, the second step of a sign-in, but never “trust this device”', () => {
    for (const path of ['/two-factor/verify-totp', '/two-factor/verify-backup-code']) {
      expect(codeOf({ path, body: { code: '123456' }, account: null })).toBeNull();
      expect(codeOf({ path, body: { code: '123456', trustDevice: true }, account: null })).toBe('TWO_FACTOR_NO_TRUSTED_BROWSERS');
    }
  });

  it('takes one code from a signed-in session: the first, which confirms the app as it’s set up', () => {
    expect(codeOf({ path: '/two-factor/verify-totp', body: { code: '1' }, account: member })).toBeNull();
    expect(codeOf({ path: '/two-factor/verify-totp', body: { code: '1' }, account: memberOn })).toBe('TWO_FACTOR_ALREADY_SIGNED_IN');
    expect(codeOf({ path: '/two-factor/verify-backup-code', body: { code: '1' }, account: member })).toBe('TWO_FACTOR_ALREADY_SIGNED_IN');
  });

  it('turns it on only while it’s off, for members and staff alike', () => {
    expect(codeOf({ path: '/two-factor/enable', body: { password: 'x' }, account: member })).toBeNull();
    expect(codeOf({ path: '/two-factor/enable', body: { password: 'x' }, account: { ...member, role: 'ADMIN' } })).toBeNull();
    expect(codeOf({ path: '/two-factor/enable', body: { password: 'x' }, account: memberOn })).toBe('TWO_FACTOR_ALREADY_ON');
  });

  it('gives the app’s link again and new backup codes only in a session a code opened', () => {
    for (const path of ['/two-factor/get-totp-uri', '/two-factor/generate-backup-codes']) {
      expect(codeOf({ path, account: { ...memberOn, session: { twoFactorVerified: false } } })).toBe('TWO_FACTOR_SIGN_IN_WITH_CODE');
      expect(codeOf({ path, account: { ...memberOn, session: null } })).toBe('TWO_FACTOR_SIGN_IN_WITH_CODE');
      expect(codeOf({ path, account: { ...memberOn, session: { twoFactorVerified: true } } })).toBeNull();
    }
  });

  it('leaves signed-out requests to the plugin’s own 401, and any other path alone', () => {
    expect(codeOf({ path: '/two-factor/enable', account: null })).toBeNull();
    expect(codeOf({ path: '/two-factor/get-totp-uri', account: null })).toBeNull();
    expect(codeOf({ path: '/sign-in/email', account: null })).toBeNull();
    expect(codeOf({ path: undefined, account: null })).toBeNull();
  });

  it('has words for every refusal', () => {
    const codes = new Set();
    const paths = ['/two-factor/send-otp', '/two-factor/disable', '/two-factor/verify-totp', '/two-factor/enable', '/two-factor/get-totp-uri'];
    for (const path of paths) {
      for (const account of [member, memberOn, staffOn, { ...memberOn, session: null }]) {
        for (const body of [{}, { trustDevice: true }]) {
          const code = codeOf({ path, body, account });
          if (code) codes.add(code);
        }
      }
    }
    expect([...codes].sort()).toEqual(Object.keys(TWO_FACTOR_MESSAGES).sort());
    for (const words of Object.values(TWO_FACTOR_MESSAGES)) expect(words).toMatch(/\.$/);
  });
});

describe('the session’s stamp', () => {
  const session = { userId: 'u1', token: 't' };

  it('is set for a session a code opened', () => {
    expect(openedByCode(session, { path: '/two-factor/verify-totp' })).toBe(true);
    expect(openedByCode(session, { path: '/two-factor/verify-backup-code' })).toBe(true);
    expect(markSecondStep(session, { path: '/two-factor/verify-totp' })).toEqual({ userId: 'u1', token: 't', twoFactorVerified: true });
  });

  it('carries over to a session replacing one of the same account that had it, never another’s', () => {
    const replacing = { path: '/change-password', context: { session: { user: { id: 'u1' }, session: { twoFactorVerified: true } } } };
    expect(openedByCode(session, replacing)).toBe(true);
    const someoneElse = { path: '/change-password', context: { session: { user: { id: 'u2' }, session: { twoFactorVerified: true } } } };
    expect(openedByCode(session, someoneElse)).toBe(false);
    const passwordOnly = { path: '/change-password', context: { session: { user: { id: 'u1' }, session: { twoFactorVerified: false } } } };
    expect(openedByCode(session, passwordOnly)).toBe(false);
  });

  it('is unset for a password sign-in, or with nothing to go on', () => {
    expect(markSecondStep(session, { path: '/sign-in/email' }).twoFactorVerified).toBe(false);
    expect(openedByCode(session, undefined)).toBe(false);
  });

  it('passes the admin pages’ check only with the app on and a code-opened session', () => {
    expect(passedSecondStep({ twoFactorEnabled: true }, { twoFactorVerified: true })).toBe(true);
    expect(passedSecondStep({ twoFactorEnabled: true }, { twoFactorVerified: false })).toBe(false);
    expect(passedSecondStep({ twoFactorEnabled: false }, { twoFactorVerified: true })).toBe(false);
    expect(passedSecondStep(null, null)).toBe(false);
  });
});

describe('what the admin pages need of staff', () => {
  afterEach(() => {
    delete process.env.STAFF_TWO_STEP_IN_TESTS;
  });

  it('is off under test unless a test turns it on', () => {
    expect(staffTwoStepOff()).toBe(true);
    expect(staffTwoStepRefusal({ twoFactorEnabled: false }, null)).toBeNull();
    process.env.STAFF_TWO_STEP_IN_TESTS = 'true';
    expect(staffTwoStepOff()).toBe(false);
  });

  it('asks staff without the app to set it up, and staff whose sign-in skipped the code to sign in again', () => {
    process.env.STAFF_TWO_STEP_IN_TESTS = 'true';
    expect(staffTwoStepRefusal({ twoFactorEnabled: false }, { twoFactorVerified: false })).toBe(
      'The admin pages need two-step sign-in. Turn it on from your account page, under Two-step sign-in.',
    );
    expect(staffTwoStepRefusal({ twoFactorEnabled: true }, { twoFactorVerified: false })).toBe(
      "This sign-in didn't use your two-step code. Sign out, then sign in again with your code to open the admin pages.",
    );
    expect(staffTwoStepRefusal({ twoFactorEnabled: true }, { twoFactorVerified: true })).toBeNull();
  });
});
