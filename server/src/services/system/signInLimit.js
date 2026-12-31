// The per-account sign-in limit (31 Dec 2026, the user's yes to the audit's SEC-1). better-auth's
// own limiter counts per IP, so a guesser spread over many addresses could keep trying one
// account. This counts every email sign-in for one address, from any IP, in the shared RateLimit
// table: past SIGN_IN_ACCOUNT_LIMIT.max in its 15-minute window, that address's sign-in is
// refused (429) until the window ends, right password or not. A sign-in that opens a session
// clears the count, so only tries since the last good one add up. Each try is counted before the
// password is checked, in one statement (rateLimitShared), so a burst of parallel tries can't
// slip past. The key is the address's emailRef (keyed with the auth secret), never the address.
import { clearSharedLimit, rateLimitShared } from '../../middleware/dbRateLimit.js';
import { rateLimitsOff } from '../../middleware/rateLimit.js';
import { SIGN_IN_ACCOUNT_LIMIT } from '../../utils/constants/rateLimitConstants.js';
import { emailRef } from '../../utils/emailRef.js';

/** The count's key for an address, any case or spacing; null without one. */
export const signInLimitKey = (email) => {
  const ref = emailRef(email);
  return ref ? `${SIGN_IN_ACCOUNT_LIMIT.name}:${ref}` : null;
};

/**
 * Count one sign-in for `email`: `{ ok, retryAfterMs }`. Always ok without an address (better-auth
 * answers that 400), with limits off (tests), or when the database can't count (fails open).
 */
export async function countSignIn(email) {
  const key = signInLimitKey(email);
  if (!key || rateLimitsOff()) return { ok: true, retryAfterMs: 0 };
  const { ok, retryAfterMs } = await rateLimitShared({
    key,
    windowMs: SIGN_IN_ACCOUNT_LIMIT.windowMs,
    max: SIGN_IN_ACCOUNT_LIMIT.max,
  });
  return { ok, retryAfterMs };
}

/** A sign-in opened a session: forget its address's count. */
export async function clearSignIns(email) {
  const key = signInLimitKey(email);
  if (key) await clearSharedLimit(key);
}
