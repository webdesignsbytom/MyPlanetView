// Deactivated accounts, as the server's utils/deactivation.js (docs/API.md "Deactivated accounts";
// 1 Jan 2027, the user's choice): signing in within DEACTIVATED_DAYS brings one back, and after that
// the daily clean-up deletes it as "Delete my account" does. A test keeps the two in step.
export const DEACTIVATED_DAYS = 30;

const DAY_MS = 24 * 60 * 60 * 1000;

/** When a deactivated account is deleted unless they sign in: DEACTIVATED_DAYS after `deactivatedAt`, or null with none. */
export function deletionDueOn(deactivatedAt) {
  const at = deactivatedAt ? new Date(deactivatedAt).getTime() : NaN;
  return Number.isFinite(at) ? new Date(at + DEACTIVATED_DAYS * DAY_MS) : null;
}
