import { describe, it, expect } from 'vitest';
import {
  ADMIN_ACTIONS,
  checkAdminAction,
  isValidRole,
  normalizeRole,
  staffAccountKey,
} from '../src/utils/userPermissions.js';

const admin = { id: 'admin-1', role: 'ADMIN' };
const developer = { id: 'dev-1', role: 'DEVELOPER' };
const user = { id: 'user-1', role: 'USER' };
const otherAdmin = { id: 'admin-2', role: 'ADMIN' };
const otherDeveloper = { id: 'dev-2', role: 'DEVELOPER' };

const keyOf = (args) => checkAdminAction(args)?.key ?? null;

describe('normalizeRole / isValidRole', () => {
  it('uppercases and trims', () => {
    expect(normalizeRole(' admin ')).toBe('ADMIN');
    expect(normalizeRole(null)).toBe('');
  });

  it('accepts only known roles', () => {
    expect(isValidRole('user')).toBe(true);
    expect(isValidRole('Developer')).toBe(true);
    expect(isValidRole('OWNER')).toBe(false);
    expect(isValidRole('')).toBe(false);
  });
});

// 31 Dec 2026, the user's answer to the audit's SEC-2: admins manage members only
describe('staffAccountKey', () => {
  it('keeps every staff account to developers', () => {
    expect(staffAccountKey({ actor: admin, target: otherAdmin })).toBe('cannotActOnAdmin');
    expect(staffAccountKey({ actor: admin, target: otherDeveloper })).toBe('cannotActOnDeveloper');
    expect(staffAccountKey({ actor: { role: 'admin' }, target: { role: ' Admin ' } })).toBe('cannotActOnAdmin');
  });

  it('lets an admin act on a member, and a developer on anyone', () => {
    expect(staffAccountKey({ actor: admin, target: user })).toBeNull();
    expect(staffAccountKey({ actor: developer, target: otherAdmin })).toBeNull();
    expect(staffAccountKey({ actor: developer, target: otherDeveloper })).toBeNull();
    expect(staffAccountKey({ actor: developer, target: null })).toBeNull();
  });
});

describe('checkAdminAction — role changes', () => {
  it('lets a developer make a user an admin (any casing)', () => {
    expect(checkAdminAction({ actor: developer, target: user, action: ADMIN_ACTIONS.changeRole, newRole: 'admin' })).toBeNull();
  });

  it('blocks an admin from making anyone an admin', () => {
    const denied = checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.changeRole, newRole: 'admin' });
    expect(denied).toMatchObject({ code: 403, key: 'adminRoleRestricted', message: 'Only a developer can make someone an admin.' });
  });

  it('lets an admin leave a member a member', () => {
    expect(checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.changeRole, newRole: 'USER' })).toBeNull();
  });

  it('rejects unknown roles with 400', () => {
    const denied = checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.changeRole, newRole: 'OWNER' });
    expect(denied).toMatchObject({ code: 400, key: 'invalidRole' });
    expect(typeof denied.message).toBe('string');
  });

  it('blocks changing your own role', () => {
    expect(keyOf({ actor: admin, target: admin, action: ADMIN_ACTIONS.changeRole, newRole: 'USER' })).toBe('cannotActOnSelf');
    expect(keyOf({ actor: developer, target: developer, action: ADMIN_ACTIONS.changeRole, newRole: 'ADMIN' })).toBe('cannotActOnSelf');
  });

  it('blocks an admin from granting developer', () => {
    const denied = checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.changeRole, newRole: 'developer' });
    expect(denied).toMatchObject({ code: 403, key: 'developerRoleRestricted' });
  });

  it('blocks an admin from changing a developer', () => {
    expect(keyOf({ actor: admin, target: otherDeveloper, action: ADMIN_ACTIONS.changeRole, newRole: 'USER' })).toBe('cannotActOnDeveloper');
  });

  it('lets a developer grant and remove developer', () => {
    expect(checkAdminAction({ actor: developer, target: user, action: ADMIN_ACTIONS.changeRole, newRole: 'DEVELOPER' })).toBeNull();
    expect(checkAdminAction({ actor: developer, target: otherDeveloper, action: ADMIN_ACTIONS.changeRole, newRole: 'USER' })).toBeNull();
  });

  it('blocks an admin from demoting another admin, and lets a developer', () => {
    const denied = checkAdminAction({ actor: admin, target: otherAdmin, action: ADMIN_ACTIONS.changeRole, newRole: 'USER' });
    expect(denied).toMatchObject({ code: 403, key: 'cannotActOnAdmin', message: 'Only a developer can manage admin accounts.' });
    expect(checkAdminAction({ actor: developer, target: otherAdmin, action: ADMIN_ACTIONS.changeRole, newRole: 'USER' })).toBeNull();
  });
});

describe('checkAdminAction — status and delete', () => {
  it('blocks deactivating or deleting yourself', () => {
    expect(keyOf({ actor: admin, target: admin, action: ADMIN_ACTIONS.deactivate })).toBe('cannotActOnSelf');
    expect(keyOf({ actor: developer, target: developer, action: ADMIN_ACTIONS.delete })).toBe('cannotActOnSelf');
  });

  it('blocks an admin from deactivating or deleting a developer', () => {
    expect(keyOf({ actor: admin, target: otherDeveloper, action: ADMIN_ACTIONS.deactivate })).toBe('cannotActOnDeveloper');
    expect(keyOf({ actor: admin, target: otherDeveloper, action: ADMIN_ACTIONS.reactivate })).toBe('cannotActOnDeveloper');
    expect(keyOf({ actor: admin, target: otherDeveloper, action: ADMIN_ACTIONS.delete })).toBe('cannotActOnDeveloper');
  });

  it('blocks an admin from deactivating, reactivating or deleting another admin, and lets a developer', () => {
    for (const action of [ADMIN_ACTIONS.deactivate, ADMIN_ACTIONS.reactivate, ADMIN_ACTIONS.delete]) {
      expect(keyOf({ actor: admin, target: otherAdmin, action })).toBe('cannotActOnAdmin');
      expect(checkAdminAction({ actor: developer, target: otherAdmin, action })).toBeNull();
    }
  });

  // 31 Dec 2026, the audit's SEC-3: a lost two-step app is reset under the same rules
  it('resets two-step sign-in under the same rules: a member’s by an admin, staff by a developer, never your own', () => {
    expect(checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.resetTwoStep })).toBeNull();
    expect(keyOf({ actor: admin, target: otherAdmin, action: ADMIN_ACTIONS.resetTwoStep })).toBe('cannotActOnAdmin');
    expect(keyOf({ actor: admin, target: otherDeveloper, action: ADMIN_ACTIONS.resetTwoStep })).toBe('cannotActOnDeveloper');
    expect(checkAdminAction({ actor: developer, target: otherAdmin, action: ADMIN_ACTIONS.resetTwoStep })).toBeNull();
    expect(keyOf({ actor: developer, target: developer, action: ADMIN_ACTIONS.resetTwoStep })).toBe('cannotActOnSelf');
    expect(keyOf({ actor: user, target: otherAdmin, action: ADMIN_ACTIONS.resetTwoStep })).toBe('adminRoleRequired');
  });

  it('lets admins and developers manage users', () => {
    expect(checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.deactivate })).toBeNull();
    expect(checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.reactivate })).toBeNull();
    expect(checkAdminAction({ actor: admin, target: user, action: ADMIN_ACTIONS.delete })).toBeNull();
    expect(checkAdminAction({ actor: developer, target: otherDeveloper, action: ADMIN_ACTIONS.delete })).toBeNull();
  });

  it('treats lowercase stored roles the same', () => {
    expect(keyOf({ actor: { id: 'a', role: 'admin' }, target: { id: 'd', role: 'developer' }, action: ADMIN_ACTIONS.delete })).toBe('cannotActOnDeveloper');
  });
});

describe('checkAdminAction — guards', () => {
  it('rejects non-admin actors and unknown actions', () => {
    expect(keyOf({ actor: user, target: otherAdmin, action: ADMIN_ACTIONS.delete })).toBe('adminRoleRequired');
    expect(keyOf({ actor: admin, target: user, action: 'promoteToGod' })).toBe('badRequest');
  });
});
