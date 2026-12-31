// Constants
import { ROLES } from './constants/userConstants.js';
import { EVENT_MESSAGES } from './responses/responses.js';

export const ADMIN_ACTIONS = {
  changeRole: 'changeRole',
  deactivate: 'deactivate',
  reactivate: 'reactivate',
  delete: 'delete',
  // Turning off a lost two-step app (services/system/twoFactor.js resetTwoFactorFor)
  resetTwoStep: 'resetTwoStep',
};

export const normalizeRole = (role) => String(role || '').trim().toUpperCase();

export const isValidRole = (role) => Object.values(ROLES).includes(normalizeRole(role));

const deny = (code, key) => ({ code, key, message: EVENT_MESSAGES[key] });

// A staff account (an admin's or a developer's) is a developer's to manage, never an admin's: the
// message's key when `actor` may not act on `target` from the admin pages, else null. Admins manage
// members only (31 Dec 2026, the user's answer to the audit's SEC-2: one stolen admin account can't
// make more admins or lock the real ones out). Used for roles, status and deleting, and for
// memberships and moving maps too (controllers/planAdmin.js).
export const staffAccountKey = ({ actor, target }) => {
  if (normalizeRole(actor?.role) === ROLES.DEVELOPER) return null;
  const targetRole = normalizeRole(target?.role);
  if (targetRole === ROLES.DEVELOPER) return 'cannotActOnDeveloper';
  if (targetRole === ROLES.ADMIN) return 'cannotActOnAdmin';
  return null;
};

// Admin panel rules: null when allowed, else { code, key, message }
export const checkAdminAction = ({ actor, target, action, newRole }) => {
  const actorRole = normalizeRole(actor?.role);
  const nextRole = normalizeRole(newRole);
  const isDeveloper = actorRole === ROLES.DEVELOPER;
  const changesRole = action === ADMIN_ACTIONS.changeRole;

  if (!Object.values(ADMIN_ACTIONS).includes(action)) return deny(400, 'badRequest');
  if (changesRole && !isValidRole(nextRole)) return deny(400, 'invalidRole');
  if (actorRole !== ROLES.ADMIN && !isDeveloper) return deny(403, 'adminRoleRequired');
  if (actor?.id && actor.id === target?.id) return deny(403, 'cannotActOnSelf');
  const staffKey = staffAccountKey({ actor, target });
  if (staffKey) return deny(403, staffKey);
  if (!isDeveloper && changesRole && nextRole === ROLES.DEVELOPER) return deny(403, 'developerRoleRestricted');
  if (!isDeveloper && changesRole && nextRole === ROLES.ADMIN) return deny(403, 'adminRoleRestricted');

  return null;
};
