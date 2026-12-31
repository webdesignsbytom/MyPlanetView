// Two-step sign-in (better-auth's twoFactor plugin; 31 Dec 2026, the user's yes to the audit's
// SEC-3), its rules, pure. Adapted from TheBoredUser's twoFactorSignIn.js.
//
// Codes come from an authenticator app, never by email or text. Staff (admins and developers)
// need it: the admin pages answer only an account that has it on, in a session a code opened
// (`passedSecondStep`, middleware/auth.js). Members may turn it on, and off again with their
// password; staff can't turn it off. A lost app is reset from the admin users page, a member's by
// an admin, a staff member's by a developer only (services/system/twoFactor.js).
//
// The admin pages check the session, not only the account: `Session.twoFactorVerified`, stamped
// when the session is made (`markSecondStep`) and never changed after. The plugin stops only a
// password sign-in at the code, so a session made before the account turned it on would
// otherwise reach the admin pages on a password alone. No browser is remembered: every sign-in
// asks for a code.
import { ROLES } from './constants/userConstants.js';
import { normalizeRole } from './userPermissions.js';

/** How many one-time backup codes an account gets, each time. */
export const TWO_FACTOR_BACKUP_CODE_COUNT = 10;

/** Whether `role` is staff (an admin or a developer), who can't do without it. */
export const isStaffRole = (role) => [ROLES.ADMIN, ROLES.DEVELOPER].includes(normalizeRole(role));

/** The routes that open a session by a code. */
export const SECOND_STEP_PATHS = new Set(['/two-factor/verify-totp', '/two-factor/verify-backup-code']);

// Looking after an app already set up: from a session a code opened only
const MANAGEMENT_PATHS = new Set(['/two-factor/get-totp-uri', '/two-factor/generate-backup-codes']);

// Codes by email or text: never, to anybody
const CODES_BY_MAIL_PATHS = new Set(['/two-factor/send-otp', '/two-factor/verify-otp']);

/** The column on Session the admin pages read (auth.js `session.additionalFields`). Nobody can send it in. */
export const TWO_FACTOR_SESSION_FIELDS = {
  twoFactorVerified: { type: 'boolean', required: false, defaultValue: false, input: false },
};

// Each refusal's words, by its code (the client shows them as they are)
export const TWO_FACTOR_MESSAGES = {
  TWO_FACTOR_CODES_BY_MAIL: 'Codes by email or text aren’t offered. Use your authenticator app.',
  TWO_FACTOR_STAYS_ON: 'Two-step sign-in stays on for staff accounts. If you’ve lost your app, a developer can reset it.',
  TWO_FACTOR_NO_TRUSTED_BROWSERS: 'Browsers aren’t remembered: every sign-in asks for a code.',
  TWO_FACTOR_ALREADY_SIGNED_IN: 'You’re already signed in. To use a code, sign out and sign in again.',
  TWO_FACTOR_ALREADY_ON: 'Two-step sign-in is already on. To use another app, turn it off first.',
  TWO_FACTOR_SIGN_IN_WITH_CODE: 'This sign-in didn’t use your code. Sign out, then sign in again with your code first.',
};

/**
 * Whether a new session passed the second step: made by a code, or replacing a session of the same
 * account that was (changing the password or turning the app on hands the browser a fresh
 * session; without this, staff would be sent back through the code for it).
 */
export function openedByCode(session, ctx) {
  if (SECOND_STEP_PATHS.has(ctx?.path ?? '')) return true;
  const current = ctx?.context?.session;
  return current?.session?.twoFactorVerified === true && current.user?.id === session?.userId;
}

/** The session about to be written, stamped with whether a code opened it. */
export const markSecondStep = (session, ctx) => ({ ...session, twoFactorVerified: openedByCode(session, ctx) });

/** Whether `user` (its `twoFactorEnabled`) is past two-step sign-in in `session` (its `twoFactorVerified`). */
export const passedSecondStep = (user, session) => user?.twoFactorEnabled === true && session?.twoFactorVerified === true;

/**
 * Why a request to a `/two-factor/` route is refused, or null to let it through:
 * `{ status, code }`, its words in TWO_FACTOR_MESSAGES. `account` is the signed-in account as the
 * database has it now (`{ role, twoFactorEnabled, session: { twoFactorVerified } }`), or null.
 *
 *  - codes by email or text: never.
 *  - turning it off: refused to staff (the plugin wants the password from anyone else).
 *  - "trust this device" on a code: refused, so no browser is remembered.
 *  - a code from a session already signed in: the plugin counts wrong codes towards its lockout
 *    only on a sign-in, so a session opened by a password alone could guess codes, or burn backup
 *    codes. The one allowed is the first, which confirms the app while it's set up.
 *  - turning it on: only while it's off, by the app (a second time would replace its secret).
 *  - the app's link again, and new backup codes: from a session a code opened.
 */
export function twoFactorRefusal({ path, body, account }) {
  if (!path?.startsWith('/two-factor/')) return null;
  if (CODES_BY_MAIL_PATHS.has(path)) return { status: 'FORBIDDEN', code: 'TWO_FACTOR_CODES_BY_MAIL' };

  if (path === '/two-factor/disable') {
    return account && isStaffRole(account.role) ? { status: 'FORBIDDEN', code: 'TWO_FACTOR_STAYS_ON' } : null;
  }

  if (SECOND_STEP_PATHS.has(path)) {
    if (body?.trustDevice) return { status: 'BAD_REQUEST', code: 'TWO_FACTOR_NO_TRUSTED_BROWSERS' };
    // Signed out: the second step of a sign-in, which the plugin limits and locks itself
    if (!account) return null;
    if (path === '/two-factor/verify-backup-code' || account.twoFactorEnabled) {
      return { status: 'BAD_REQUEST', code: 'TWO_FACTOR_ALREADY_SIGNED_IN' };
    }
    return null;
  }

  // Signed out, the plugin answers these 401 itself
  if (!account) return null;
  if (path === '/two-factor/enable') {
    if (account.twoFactorEnabled) return { status: 'BAD_REQUEST', code: 'TWO_FACTOR_ALREADY_ON' };
    if (body?.method === 'otp') return { status: 'FORBIDDEN', code: 'TWO_FACTOR_CODES_BY_MAIL' };
    return null;
  }
  if (MANAGEMENT_PATHS.has(path) && !passedSecondStep(account, account.session)) {
    return { status: 'FORBIDDEN', code: 'TWO_FACTOR_SIGN_IN_WITH_CODE' };
  }
  return null;
}
