// Mock mode's copy of the server's staff rule (server/src/utils/userPermissions.js,
// staffAccountKey): an admin's or a developer's account is a developer's to manage from the
// admin pages, never an admin's (admins manage members only, 31 Dec 2026). Used for roles,
// status, deleting, memberships and moving maps.
import { me, session } from './store';
import { staffTwoStepRefusal } from './twoStep';
export const STAFF_MESSAGES = {
  cannotActOnDeveloper: 'Only a developer can manage developer accounts.',
  cannotActOnAdmin: 'Only a developer can manage admin accounts.',
  adminRoleRestricted: 'Only a developer can make someone an admin.',
};

const roleOf = (person) => String(person?.role ?? '').trim().toUpperCase();

/** The refusal's message when `actor` may not act on `target`'s account, else null. */
export function staffRefusal(target, actor) {
  if (roleOf(actor) === 'DEVELOPER') return null;
  if (roleOf(target) === 'DEVELOPER') return STAFF_MESSAGES.cannotActOnDeveloper;
  if (roleOf(target) === 'ADMIN') return STAFF_MESSAGES.cannotActOnAdmin;
  return null;
}

// The admin routes' gate (the server's validateAdminRole and validateDeveloperRole): staff, past
// two-step sign-in in this visit (twoStep.js; 31 Dec 2026, SEC-3)
const STAFF_ROLES = ['ADMIN', 'DEVELOPER'];

/** Whether the signed-in test user may use the admin routes. */
export const isAdminSession = () => session.signedIn && STAFF_ROLES.includes(roleOf(me())) && !staffTwoStepRefusal(me());

/** Whether they may use the developer-only ones. */
export const isDeveloperSession = () => isAdminSession() && roleOf(me()) === 'DEVELOPER';

/** An admin route's 403 words: two-step's for staff without it in this visit, else `message`. */
export const adminRefusalMessage = (message = 'Admins only.') =>
  (STAFF_ROLES.includes(roleOf(me())) && staffTwoStepRefusal(me())) || message;
