// Deactivated accounts (docs/API.md "Deactivated accounts"; 1 Jan 2027, the user's choice): an
// admin's deactivation signs the person out everywhere and closes their links. Signing in within
// DEACTIVATED_DAYS brings the account back; after that the daily clean-up deletes it the way
// "Delete my account" does (the user: a deactivated account isn't paying, and its photos can't be
// kept for free). One deactivated before the dates were kept (no deactivatedAt) can't sign in and
// is never deleted.
import { DAY_MS } from './time.js';

export const DEACTIVATED_DAYS = 30;

/** When a deactivated account is deleted: DEACTIVATED_DAYS after `deactivatedAt`, or null with none. */
export function deletionDueAt(deactivatedAt) {
  const at = deactivatedAt ? new Date(deactivatedAt).getTime() : NaN;
  return Number.isFinite(at) ? new Date(at + DEACTIVATED_DAYS * DAY_MS) : null;
}

/** The daily clean-up deletes the accounts deactivated at or before this. */
export const deactivatedCutoff = (now = new Date()) => new Date(now.getTime() - DEACTIVATED_DAYS * DAY_MS);

/**
 * What a new session means for its account (`{ isActive, deactivatedAt, twoFactorEnabled }`):
 *  - 'open': an active account (or none found), as before;
 *  - 'refuse': deactivated past its days, or with no date;
 *  - 'wait': deactivated, with two-step sign-in on and no code yet. The plugin swaps the
 *    password's session for the code's, and an email link's is ended (services/system/twoFactor.js),
 *    so only the code brings it back;
 *  - 'reactivate': this sign-in brings it back.
 */
export function signInOutcome(user, { openedByCode = false, now = new Date() } = {}) {
  if (!user || user.isActive !== false) return 'open';
  const due = deletionDueAt(user.deactivatedAt);
  if (!due || now.getTime() >= due.getTime()) return 'refuse';
  if (user.twoFactorEnabled === true && !openedByCode) return 'wait';
  return 'reactivate';
}
