import React, { useEffect, useState } from 'react';
// Api
import client from '@/api/client';
// Auth
import { useAuth } from '@/auth/AuthContext';
import { DEACTIVATED_DAYS } from '@/utils/user/deactivation';
import { hasRole, ROLES } from '@/utils/user/permissions';
// Constants
import {
  ADMIN_GET_ALL_USERS_API,
  ADMIN_CHANGE_USER_ROLE_API,
  ADMIN_DEACTIVATE_USER_API,
  ADMIN_REACTIVATE_USER_API,
  ADMIN_DELETE_USER_API,
  ADMIN_RESET_TWO_STEP_API,
} from '@/utils/constants/apiRoutes';
// Icons
import { FaUsers } from 'react-icons/fa';
// Components
import ConfirmModal from '@/components/modals/ConfirmModal';
import PaperCard from '@/components/common/PaperCard';
import PanelEmptyState from '@/components/map/PanelEmptyState';
import AdminPagination from './AdminPagination';
import UserAdminItem from './UserAdminItem';
import UserFilters from './UserFilters';
import UserPlanDialog from './UserPlanDialog';

const PAGE_SIZE = 20;
const SEARCH_DELAY_MS = 350;

const ROLE_FILTER_OPTIONS = [
  { value: '', label: 'All roles' },
  { value: ROLES.USER, label: 'User' },
  { value: ROLES.ADMIN, label: 'Admin' },
  { value: ROLES.DEVELOPER, label: 'Developer' },
];

const STATUS_FILTER_OPTIONS = [
  { value: '', label: 'All statuses' },
  { value: 'active', label: 'Active' },
  { value: 'inactive', label: 'Deactivated' },
];

const ROLE_LABELS = { [ROLES.USER]: 'User', [ROLES.ADMIN]: 'Admin', [ROLES.DEVELOPER]: 'Developer' };

const normalizeRole = (role) => String(role || '').toUpperCase();

function AdminUsersMainContainer() {
  const { user: viewer } = useAuth();
  const viewerIsDeveloper = hasRole(viewer, ROLES.DEVELOPER);

  const [searchInput, setSearchInput] = useState('');
  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [page, setPage] = useState(1);
  const [reloadKey, setReloadKey] = useState(0);

  const [users, setUsers] = useState([]);
  const [total, setTotal] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [loadError, setLoadError] = useState('');
  const [busyId, setBusyId] = useState(null);
  const [result, setResult] = useState({ type: 'success', text: '' });

  const [modalOpen, setModalOpen] = useState(false);
  const [pendingAction, setPendingAction] = useState(null);
  const [modalContent, setModalContent] = useState({ header: '', message: '' });
  // The user whose memberships are open
  const [planUser, setPlanUser] = useState(null);

  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  // Debounce search typing
  useEffect(() => {
    const id = setTimeout(() => {
      setSearch(searchInput.trim());
      setPage(1);
    }, SEARCH_DELAY_MS);
    return () => clearTimeout(id);
  }, [searchInput]);

  // Fetch the current page (stale responses ignored)
  useEffect(() => {
    let cancelled = false;
    const params = new URLSearchParams({ page: String(page), pageSize: String(PAGE_SIZE) });
    if (search) params.set('search', search);
    if (roleFilter) params.set('role', roleFilter);
    if (statusFilter) params.set('status', statusFilter);

    setIsLoading(true);
    setLoadError('');
    client
      .get(`${ADMIN_GET_ALL_USERS_API}?${params.toString()}`, true)
      .then((res) => {
        if (cancelled) return;
        const data = res?.data?.data || {};
        setUsers(data.users || []);
        setTotal(data.total || 0);
      })
      .catch((err) => {
        if (!cancelled) setLoadError(err?.friendlyMessage || 'Unable to load users.');
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [page, search, roleFilter, statusFilter, reloadKey]);

  // Mirrors the server rules (server still enforces them): staff accounts, an admin's or a
  // developer's, are a developer's to manage (admins manage members only since 31 Dec 2026)
  const lockedReasonFor = (target) => {
    if (target.id === viewer?.id) return 'This is your account — manage it from your account page.';
    if (viewerIsDeveloper) return null;
    const targetRole = normalizeRole(target.role);
    if (targetRole === ROLES.DEVELOPER) return 'Only a developer can manage developer accounts.';
    if (targetRole === ROLES.ADMIN) return 'Only a developer can manage admin accounts.';
    return null;
  };

  // The roles the select offers: a developer any; an admin only "User" for a member (their
  // own role shows as it is, in a locked row)
  const roleOptionsFor = (target) => {
    const targetRole = normalizeRole(target.role);
    const roles = [ROLES.USER];
    if (viewerIsDeveloper || targetRole === ROLES.ADMIN || targetRole === ROLES.DEVELOPER) roles.push(ROLES.ADMIN);
    if (viewerIsDeveloper || targetRole === ROLES.DEVELOPER) roles.push(ROLES.DEVELOPER);
    return roles.map((role) => ({ value: role, label: ROLE_LABELS[role] }));
  };

  const replaceUser = (updated) => {
    if (!updated) return;
    setUsers((prev) => prev.map((u) => (u.id === updated.id ? updated : u)));
  };

  // Shared request wrapper: busy row + aria-live result
  const runAction = async (target, request, successText) => {
    setBusyId(target.id);
    setResult({ type: 'success', text: '' });
    try {
      const res = await request();
      setResult({ type: 'success', text: successText });
      return res;
    } catch (err) {
      setResult({ type: 'error', text: err?.friendlyMessage || 'That action failed. Please try again.' });
      return null;
    } finally {
      setBusyId(null);
    }
  };

  const confirmAction = ({ action, header, message }) => {
    setPendingAction(() => action);
    setModalContent({ header, message });
    setModalOpen(true);
  };

  const handleModalConfirm = () => {
    if (pendingAction) pendingAction();
    setModalOpen(false);
  };

  const handleSaveRole = async (target, newRole) => {
    const label = ROLE_LABELS[newRole] || newRole;
    const res = await runAction(
      target,
      () => client.patch(ADMIN_CHANGE_USER_ROLE_API, { userId: target.id, newRole }, true),
      `${target.name || target.email} is now ${label}.`,
    );
    replaceUser(res?.data?.data?.user);
  };

  const handleDeactivate = (target) => {
    confirmAction({
      header: 'Deactivate User',
      message: `Deactivate ${target.name || target.email}? They will be signed out everywhere, their share links stop working and a paid plan stops renewing. Signing in within ${DEACTIVATED_DAYS} days brings the account back, renewal too; after that it is deleted, as Delete my account does.`,
      action: async () => {
        const res = await runAction(
          target,
          () => client.patch(`${ADMIN_DEACTIVATE_USER_API}/${target.id}`, {}, true),
          `${target.name || target.email} has been deactivated.`,
        );
        replaceUser(res?.data?.data?.user);
      },
    });
  };

  // Two-step sign-in taken off an account whose app and backup codes are lost: they're signed out
  // everywhere and sign in with their password alone, then set it up again (staff must, for the
  // admin pages)
  const handleResetTwoStep = (target) => {
    confirmAction({
      header: 'Reset Two-Step Sign-In',
      message: `Reset two-step sign-in for ${target.name || target.email}? Their app and backup codes stop working, they're signed out everywhere, and they sign in with their password alone until they set it up again.`,
      action: async () => {
        const res = await runAction(
          target,
          () => client.patch(`${ADMIN_RESET_TWO_STEP_API}/${target.id}`, {}, true),
          `Two-step sign-in is off for ${target.name || target.email}.`,
        );
        replaceUser(res?.data?.data?.user);
      },
    });
  };

  const handleReactivate = async (target) => {
    const res = await runAction(
      target,
      () => client.patch(`${ADMIN_REACTIVATE_USER_API}/${target.id}`, {}, true),
      `${target.name || target.email} has been reactivated.`,
    );
    replaceUser(res?.data?.data?.user);
  };

  const handleDelete = (target) => {
    confirmAction({
      header: 'Delete User',
      message: `Permanently delete ${target.name || target.email} and their avatar? This cannot be undone.`,
      action: async () => {
        const res = await runAction(
          target,
          () => client.delete(`${ADMIN_DELETE_USER_API}/${target.id}`, true),
          `${target.name || target.email} has been deleted.`,
        );
        if (!res) return;
        // Step back if this emptied the page
        if (users.length === 1 && page > 1) setPage(page - 1);
        else setReloadKey((key) => key + 1);
      },
    });
  };

  const handleRoleFilterChange = (value) => {
    setRoleFilter(value);
    setPage(1);
  };

  const handleStatusFilterChange = (value) => {
    setStatusFilter(value);
    setPage(1);
  };

  // A paper card (inside AppPageShell's <main>, under the page's title), its inputs and
  // dropdowns the site's usual fields
  return (
    <PaperCard title='Users' titleId='admin-users-list-heading'>
      <div className='grid w-full gap-y-4'>
        <UserFilters
          search={searchInput}
          role={roleFilter}
          status={statusFilter}
          roleOptions={ROLE_FILTER_OPTIONS}
          statusOptions={STATUS_FILTER_OPTIONS}
          onSearchChange={setSearchInput}
          onRoleChange={handleRoleFilterChange}
          onStatusChange={handleStatusFilterChange}
        />

        {/* Action result */}
        <p
          className={`text-center text-sm min-h-5 ${result.type === 'error' ? 'text-status-critical' : 'text-status-good'}`}
          role='status'
          aria-live='polite'
        >
          {result.text}
        </p>

        <section className='grid w-full h-fit gap-y-4' aria-label='List of users' aria-busy={isLoading ? 'true' : 'false'}>
          {isLoading ? (
            <PanelEmptyState busy shape='card' icon={<FaUsers />} title='Loading the users…' />
          ) : loadError ? (
            <div className='grid items-center justify-center' role='alert'>
              <p className='text-status-critical'>{loadError}</p>
            </div>
          ) : users.length === 0 ? (
            <div className='grid items-center justify-center' role='status' aria-live='polite'>
              <p>No users match these filters.</p>
            </div>
          ) : (
            <ul className='grid gap-3 lg:grid-cols-2'>
              {users.map((u) => (
                <li key={`${u.id}-${u.role}`} className='grid'>
                  <UserAdminItem
                    user={u}
                    roleOptions={roleOptionsFor(u)}
                    lockedReason={lockedReasonFor(u)}
                    busy={busyId === u.id}
                    onSaveRole={handleSaveRole}
                    onDeactivate={handleDeactivate}
                    onReactivate={handleReactivate}
                    onDelete={handleDelete}
                    onPlans={setPlanUser}
                    onResetTwoStep={handleResetTwoStep}
                  />
                </li>
              ))}
            </ul>
          )}

          <AdminPagination
            page={page}
            totalPages={totalPages}
            total={total}
            onPageChange={setPage}
            label='Users pages'
            disabled={isLoading}
          />
        </section>
      </div>

      {/* Complimentary memberships for one user */}
      {planUser ? <UserPlanDialog user={planUser} onClose={() => setPlanUser(null)} /> : null}

      {/* Confirm Modal */}
      {modalOpen && (
        <ConfirmModal
          onClose={() => setModalOpen(false)}
          onConfirm={handleModalConfirm}
          header={modalContent.header}
          message={modalContent.message}
        />
      )}
    </PaperCard>
  );
}

export default AdminUsersMainContainer;
