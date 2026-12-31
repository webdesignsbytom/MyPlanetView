// Mock mode only: two-step sign-in's routes, as better-auth's twoFactor plugin answers them with
// the server's own refusals first (server/src/utils/twoFactor.js twoFactorRefusal; docs/API.md
// "Two-step sign-in"). The app's code is always MOCK_TWO_STEP_CODE (../twoStep.js).
import { raw, route } from '../mockAdapter';
import { me, session } from '../store';
import { passwordOf, publicUser } from './account';
import {
  MOCK_TWO_STEP_CODE,
  TWO_STEP_MESSAGES,
  finishSignIn,
  makeBackupCodes,
  setTwoStep,
  clearTwoStep,
  totpUriFor,
  twoStepOf,
} from '../twoStep';
import { isStaff } from '@/utils/account/twoStep';

// better-auth's own answers (`{ code, message }`), and the server's refusals in its words
const authError = (status, code, message) => raw({ code, message }, status);
const refuse = (code, status) => raw({ code, message: TWO_STEP_MESSAGES[code] }, status);
const signedOut = () => authError(401, 'UNAUTHORIZED', 'Unauthorized');
const noSignInWaiting = () => authError(401, 'INVALID_TWO_FACTOR_COOKIE', 'Invalid two factor cookie');
const wrongPassword = () => authError(400, 'INVALID_PASSWORD', 'Invalid password');
const signedIn = () => raw({ token: 'mock-session', user: publicUser() });
const typedCode = (body) => String(body?.code ?? '').replace(/\s/g, '');

export function registerTwoStepRoutes() {
  // A sign-in's second step by the app's code; or, signed in while it's being set up, the app's
  // first code, which turns it on (the only code a signed-in session may send)
  route('POST', '/api/auth/two-factor/verify-totp', ({ body }) => {
    if (body?.trustDevice) return refuse('TWO_FACTOR_NO_TRUSTED_BROWSERS', 400);
    const user = me();
    const state = twoStepOf(user);
    if (session.signedIn) {
      if (state.on) return refuse('TWO_FACTOR_ALREADY_SIGNED_IN', 400);
      if (!state.pending) return authError(400, 'TOTP_NOT_ENABLED', 'TOTP isn’t enabled');
      if (typedCode(body) !== MOCK_TWO_STEP_CODE) return authError(401, 'INVALID_CODE', 'Invalid code');
      setTwoStep(user, { on: true, backupCodes: state.pending.backupCodes });
      finishSignIn({ byCode: true });
      return signedIn();
    }
    if (!session.twoStepPending) return noSignInWaiting();
    if (typedCode(body) !== MOCK_TWO_STEP_CODE) return authError(401, 'INVALID_CODE', 'Invalid code');
    finishSignIn({ byCode: true });
    return signedIn();
  });

  // A sign-in's second step by a backup code, each good once
  route('POST', '/api/auth/two-factor/verify-backup-code', ({ body }) => {
    if (body?.trustDevice) return refuse('TWO_FACTOR_NO_TRUSTED_BROWSERS', 400);
    if (session.signedIn) return refuse('TWO_FACTOR_ALREADY_SIGNED_IN', 400);
    if (!session.twoStepPending) return noSignInWaiting();
    const user = me();
    const state = twoStepOf(user);
    const code = String(body?.code ?? '').trim();
    if (!state.on || !state.backupCodes.includes(code)) return authError(401, 'INVALID_BACKUP_CODE', 'Invalid backup code');
    setTwoStep(user, { ...state, backupCodes: state.backupCodes.filter((kept) => kept !== code) });
    finishSignIn({ byCode: true });
    return signedIn();
  });

  // Setting it up: the password, then the app's link and the backup codes; on once the app's
  // first code comes (above)
  route('POST', '/api/auth/two-factor/enable', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const user = me();
    const state = twoStepOf(user);
    if (state.on) return refuse('TWO_FACTOR_ALREADY_ON', 400);
    if (body?.method === 'otp') return refuse('TWO_FACTOR_CODES_BY_MAIL', 403);
    if (body?.password !== passwordOf(user)) return wrongPassword();
    const backupCodes = makeBackupCodes();
    setTwoStep(user, { ...state, pending: { backupCodes } });
    return raw({ totpURI: totpUriFor(user), backupCodes });
  });

  // New backup codes, from a sign-in a code opened; the old ones stop working
  route('POST', '/api/auth/two-factor/generate-backup-codes', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const user = me();
    const state = twoStepOf(user);
    if (!state.on || session.twoStepVerified !== true) return refuse('TWO_FACTOR_SIGN_IN_WITH_CODE', 403);
    if (body?.password !== passwordOf(user)) return wrongPassword();
    const backupCodes = makeBackupCodes();
    setTwoStep(user, { ...state, backupCodes });
    return raw({ status: true, backupCodes });
  });

  // Turning it off: a member's choice, by their password; staff keep it on
  route('POST', '/api/auth/two-factor/disable', ({ body }) => {
    if (!session.signedIn) return signedOut();
    const user = me();
    if (isStaff(user)) return refuse('TWO_FACTOR_STAYS_ON', 403);
    if (body?.password !== passwordOf(user)) return wrongPassword();
    clearTwoStep(user);
    return raw({ status: true });
  });

  // Codes by email or text: never offered
  for (const path of ['send-otp', 'verify-otp']) {
    route('POST', `/api/auth/two-factor/${path}`, () => refuse('TWO_FACTOR_CODES_BY_MAIL', 403));
  }
}
