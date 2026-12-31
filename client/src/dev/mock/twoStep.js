// Mock mode's copy of two-step sign-in (31 Dec 2026, the audit's SEC-3; the server's rules are in
// server/src/utils/twoFactor.js and middleware/auth.js, docs/API.md "Two-step sign-in"). Mock
// mode can't read a phone, so the app's code is always MOCK_TWO_STEP_CODE. A staff test user
// (mpvMockRole ADMIN or DEVELOPER) has it set up by default, with MOCK_BACKUP_CODES, so the
// admin pages open; members have it off. What an account turns on or off is kept on its row
// (`twoStep`); whether this visit's sign-in used a code is `session.twoStepVerified`.
import { session } from './store';
import { CompanyName } from '@/utils/constants/constants';
import { BACKUP_CODE_COUNT, isStaff } from '@/utils/account/twoStep';

export const MOCK_TWO_STEP_CODE = '123456';
export const MOCK_TWO_STEP_SECRET = 'JBSWY3DPEHPK3PXPJBSWY3DPEHPK3PXP';
export const MOCK_BACKUP_CODES = Object.freeze(
  Array.from({ length: BACKUP_CODE_COUNT }, (_, index) => `mock${index}-codes`),
);

// The server's words (utils/twoFactor.js TWO_FACTOR_MESSAGES, responses.js EVENT_MESSAGES)
export const TWO_STEP_MESSAGES = Object.freeze({
  TWO_FACTOR_CODES_BY_MAIL: 'Codes by email or text aren’t offered. Use your authenticator app.',
  TWO_FACTOR_STAYS_ON: 'Two-step sign-in stays on for staff accounts. If you’ve lost your app, a developer can reset it.',
  TWO_FACTOR_NO_TRUSTED_BROWSERS: 'Browsers aren’t remembered: every sign-in asks for a code.',
  TWO_FACTOR_ALREADY_SIGNED_IN: 'You’re already signed in. To use a code, sign out and sign in again.',
  TWO_FACTOR_ALREADY_ON: 'Two-step sign-in is already on. To use another app, turn it off first.',
  TWO_FACTOR_SIGN_IN_WITH_CODE: 'This sign-in didn’t use your code. Sign out, then sign in again with your code first.',
  staffTwoStepNeeded: 'The admin pages need two-step sign-in. Turn it on from your account page, under Two-step sign-in.',
  staffTwoStepThisSignIn: 'This sign-in didn’t use your two-step code. Sign out, then sign in again with your code to open the admin pages.',
  twoStepAlreadyOff: 'Two-step sign-in is already off on that account.',
});

const OFF = Object.freeze({ on: false, backupCodes: [], pending: null });

/**
 * An account's two-step state: `{ on, backupCodes, pending }`, `pending` a set-up waiting for the
 * app's first code (`{ backupCodes }`). Never set: on for staff, off for members.
 */
export function twoStepOf(user) {
  if (user?.twoStep) return user.twoStep;
  return isStaff(user) ? { on: true, backupCodes: [...MOCK_BACKUP_CODES], pending: null } : OFF;
}

/** Keeps `state` on the account's row (the store is saved after every write). */
export function setTwoStep(user, state) {
  user.twoStep = { ...OFF, ...state };
  return user.twoStep;
}

/** Turned off, as an admin's reset or a member's own choice leaves it. */
export const clearTwoStep = (user) => setTwoStep(user, OFF);

/** This visit's sign-in finished: by a code (`byCode`) or by the password alone. */
export function finishSignIn({ byCode }) {
  session.signedIn = true;
  session.twoStepPending = false;
  session.twoStepVerified = byCode;
}

/** The app's link, as the plugin makes it (its issuer the site's name). */
export const totpUriFor = (user) => {
  const label = encodeURIComponent(`${CompanyName}:${user.email}`);
  return `otpauth://totp/${label}?secret=${MOCK_TWO_STEP_SECRET}&issuer=${encodeURIComponent(CompanyName)}&digits=6&period=30`;
};

const CODE_LETTERS = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';

/** Ten new backup codes, `xxxxx-xxxxx` as the plugin makes them. */
export function makeBackupCodes() {
  const bytes = new Uint8Array(BACKUP_CODE_COUNT * 10);
  crypto.getRandomValues(bytes);
  return Array.from({ length: BACKUP_CODE_COUNT }, (_, index) => {
    const letters = Array.from(bytes.slice(index * 10, index * 10 + 10), (byte) => CODE_LETTERS[byte % CODE_LETTERS.length]).join('');
    return `${letters.slice(0, 5)}-${letters.slice(5)}`;
  });
}

/**
 * Why staff can't use the admin routes in this visit (the server's staffTwoStepRefusal), or null:
 * not set up, or set up but this sign-in didn't use a code. Members get null (their role refuses them).
 */
export function staffTwoStepRefusal(user) {
  if (!isStaff(user)) return null;
  if (!twoStepOf(user).on) return TWO_STEP_MESSAGES.staffTwoStepNeeded;
  if (session.twoStepVerified === false) return TWO_STEP_MESSAGES.staffTwoStepThisSignIn;
  return null;
}
